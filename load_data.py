import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from utils import ROOT, load_csv

DB_PATH = ROOT / "cell-count.db"
SCHEMA_PATH = ROOT / "pre-made-sql-scripts" / "create_tables.sql"
CSV_PATH = ROOT / "data" / "cell-count.csv"


def main() -> None:
    with TemporaryDirectory(dir=ROOT) as directory:
        staged_db = Path(directory) / DB_PATH.name
        with closing(sqlite3.connect(staged_db)) as connection:
            connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
            load_csv(connection, CSV_PATH)
        staged_db.replace(DB_PATH)


if __name__ == "__main__":
    main()
