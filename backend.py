# 3rd party
import plotly.express as px
from flask import Flask, abort, render_template, request
from scipy.stats import ttest_ind
# built-in
from contextlib import closing
from math import isfinite
from pathlib import Path
from statistics import mean
# local
from load_data import DB_PATH
from utils import DB

# *----------------------------------------------------*
#                       GLOBALS
# *----------------------------------------------------*
APP = Flask(__name__, template_folder="frontend/templates", static_folder="frontend/static")
APP.config["DATABASE"] = DB_PATH
PAGE_SIZE = 50

# *----------------------------------------------------*
#                           DB
# *----------------------------------------------------*
def open_db() -> DB:
    path = Path(APP.config["DATABASE"])
    if not path.is_file():
        abort(503, "Run make pipeline to create the database.")
    return DB(path)

# *----------------------------------------------------*
#                   ROUTES AND ANALYSES
# *----------------------------------------------------*
@APP.get("/")
def dashboard() -> str:
    return render_template("dashboard.html", title="Dashboard")

@APP.get("/frequencies")
def frequencies() -> str:
    q = request.args.get("q", "").strip().lower()
    page = max(1, request.args.get("page", 1, type=int))
    with closing(open_db()) as db:
        rows = db.query(
            """
            SELECT * FROM cell_frequencies
            WHERE instr(sample, ?) > 0
            ORDER BY sample, population
            LIMIT ? OFFSET ?
            """,
            (q, PAGE_SIZE + 1, (page - 1) * PAGE_SIZE),
        )
    return render_template(
        "frequencies.html", title="Sample Frequencies", rows=rows[:PAGE_SIZE],
        q=q, page=page, has_next=len(rows) > PAGE_SIZE,
    )

def compare_responses(rows) -> list[dict]:
    results = []
    for population in sorted({row["population"] for row in rows}):
        group = [row for row in rows if row["population"] == population]
        yes = [row["percentage"] for row in group if row["response"] == "yes"]
        no = [row["percentage"] for row in group if row["response"] == "no"]
        if len(yes) < 2 or len(no) < 2:
            continue

        p_value = float(ttest_ind(yes, no, equal_var=False).pvalue)
        if not isfinite(p_value):
            continue
        mean_yes, mean_no = mean(yes), mean(no)
        results.append({
            "population": population,
            "n_yes": len(yes),
            "n_no": len(no),
            "mean_yes": mean_yes,
            "mean_no": mean_no,
            "difference": mean_yes - mean_no,
            "p_value": p_value,
        })

    # holm correction uses ranked p-values and keeps the adjusted values in order
    ranked = sorted(results, key=lambda row: row["p_value"])
    adjusted = 0.0
    for rank, row in enumerate(ranked):
        adjusted = max(adjusted, (len(ranked) - rank) * row["p_value"])
        row["adjusted_p"] = min(adjusted, 1.0)
        row["significant"] = adjusted < 0.05
    return results

@APP.get("/response")
def response() -> str:
    with closing(open_db()) as db:
        rows = db.query("""
            SELECT population, response, AVG(percentage) AS percentage
            FROM cell_frequencies
            JOIN samples USING (sample)
            JOIN subjects USING (subject)
            WHERE condition = 'melanoma' AND sample_type = 'PBMC'
              AND treatment = 'miraclib' AND response IN ('yes', 'no')
              AND time_from_treatment_start IN (0, 7, 14)
            GROUP BY subject, population, response
            HAVING COUNT(DISTINCT time_from_treatment_start) = 3
               AND COUNT(percentage) = COUNT(*)
        """)
    labels = {"yes": "Responder", "no": "Non-responder"}
    data = {
        "Population": [row["population"] for row in rows],
        "Response": [labels[row["response"]] for row in rows],
        "Frequency (%)": [row["percentage"] for row in rows],
    }
    figure = px.box(
        data, x="Response", y="Frequency (%)", color="Response",
        facet_col="Population", facet_col_wrap=3, height=570,
        category_orders={"Response": list(labels.values())},
    )
    return render_template(
        "response.html", title="Treatment Response",
        figure_html=figure.to_html(full_html=False), results=compare_responses(rows),
    )

@APP.get("/baseline")
def baseline() -> str:
    baseline_samples = """
        SELECT sample, subject, project, response, sex
        FROM samples JOIN subjects USING (subject)
        WHERE condition = 'melanoma' AND sample_type = 'PBMC'
          AND treatment = 'miraclib' AND time_from_treatment_start = 0
    """
    groups = {}
    with closing(open_db()) as db:
        samples = db.query(baseline_samples + " ORDER BY sample")
        for column in ("project", "response", "sex"):
            unit = "*" if column == "project" else "DISTINCT subject"
            groups[column] = db.query(f"""
                SELECT {column} AS label, COUNT({unit}) AS count
                FROM ({baseline_samples}) GROUP BY {column} ORDER BY {column}
            """)
        b_cell_mean, b_cell_n = db.query("""
            SELECT AVG(b_cell), COUNT(*)
            FROM samples JOIN subjects USING (subject)
            WHERE condition = 'melanoma' AND sex = 'M' AND response = 'yes'
              AND time_from_treatment_start = 0
        """)[0]

    return render_template(
        "baseline.html", title="Baseline Samples", samples=samples,
        by_project=groups["project"], by_response=groups["response"], by_sex=groups["sex"],
        b_cell_mean=b_cell_mean, b_cell_n=b_cell_n,
    )
# *----------------------------------------------------*
