# built-in
import sqlite3
from pathlib import Path
import csv

# *----------------------------------------------------*
#                       GLOBALS
# *----------------------------------------------------*
ROOT = Path(__file__).resolve().parent

# *----------------------------------------------------*
#                      DATA IMPORT
# *----------------------------------------------------*
def load_csv(connection: sqlite3.Connection, csv_path: Path) -> None:
    subjects = {}
    samples = []

    with csv_path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            subject = row["subject"]
            subject_record = (
                subject, row["project"], row["condition"], int(row["age"]),
                row["sex"], row["treatment"], row["response"] or None,
            )
            if subjects.setdefault(subject, subject_record) != subject_record:
                raise ValueError(f"Conflicting metadata for subject {subject}")

            samples.append((
                row["sample"], subject, row["sample_type"],
                int(row["time_from_treatment_start"]),
                int(row["b_cell"]), int(row["cd8_t_cell"]), int(row["cd4_t_cell"]),
                int(row["nk_cell"]), int(row["monocyte"]),
            ))

    with connection:
        connection.executemany(
            """
            INSERT INTO subjects (subject, project, condition, age, sex, treatment, response)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (subject) DO UPDATE SET
                project = excluded.project,
                condition = excluded.condition,
                age = excluded.age,
                sex = excluded.sex,
                treatment = excluded.treatment,
                response = excluded.response
            """,
            subjects.values(),
        )
        connection.executemany(
            """
            INSERT INTO samples (
                sample, subject, sample_type, time_from_treatment_start,
                b_cell, cd8_t_cell, cd4_t_cell, nk_cell, monocyte
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (sample) DO UPDATE SET
                subject = excluded.subject,
                sample_type = excluded.sample_type,
                time_from_treatment_start = excluded.time_from_treatment_start,
                b_cell = excluded.b_cell,
                cd8_t_cell = excluded.cd8_t_cell,
                cd4_t_cell = excluded.cd4_t_cell,
                nk_cell = excluded.nk_cell,
                monocyte = excluded.monocyte
            """,
            samples,
        )

# *----------------------------------------------------*
#                          DB
# *----------------------------------------------------*
class DB:
    def __init__(self, path: str | Path):
        uri = Path(path).resolve().as_uri()
        self.connection = sqlite3.connect(f"{uri}?mode=ro", uri=True)
        self.connection.row_factory = sqlite3.Row

    def query(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        return self.connection.execute(sql, params).fetchall()

    def close(self) -> None:
        self.connection.close()

# *----------------------------------------------------*
