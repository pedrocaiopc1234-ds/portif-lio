"""Import the Kaggle CSV into SQLite and run the project's SQL EDA queries."""

import csv
import math
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
DB = ROOT / "churn.db"
RESULTS = ROOT / "results" / "eda_results.md"
SQL_DIR = ROOT / "sql"


def statements(sql_text):
    pending = ""
    for line in sql_text.splitlines(keepends=True):
        pending += line
        if sqlite3.complete_statement(pending):
            if pending.strip():
                yield pending
            pending = ""
    meaningful = [line.strip() for line in pending.splitlines()
                  if line.strip() and not line.lstrip().startswith("--")]
    if meaningful:
        raise ValueError(f"SQL statement missing semicolon: {pending[-100:]}")


def import_csv(connection):
    with DATA.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = [column.strip() for column in reader.fieldnames or []]
        expected = [row[1] for row in connection.execute("PRAGMA table_info(raw_telco)")]
        if columns != expected:
            raise ValueError(f"CSV columns do not match schema. CSV: {columns}; schema: {expected}")
        placeholders = ",".join("?" for _ in columns)
        insert_sql = f"INSERT INTO raw_telco VALUES ({placeholders})"
        batch = ([row[column].strip() if row[column] is not None else None for column in columns]
                 for row in reader)
        connection.executemany(insert_sql, batch)


def main():
    if not DATA.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA}")
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    if DB.exists():
        DB.unlink()

    report = ["# Resultados da EDA em SQL", "", f"Arquivo analisado: `{DATA.name}`", ""]
    with sqlite3.connect(DB) as connection:
        connection.create_function("SQRT", 1, math.sqrt)
        connection.executescript((SQL_DIR / "00_schema.sql").read_text(encoding="utf-8"))
        import_csv(connection)

        for filename in sorted(SQL_DIR.glob("0[1-9]_*.sql")):
            report.extend([f"## {filename.name}", ""])
            sql_text = filename.read_text(encoding="utf-8")
            for statement in statements(sql_text):
                cursor = connection.execute(statement)
                if cursor.description:
                    headers = [item[0] for item in cursor.description]
                    rows = cursor.fetchall()
                    report.append("| " + " | ".join(headers) + " |")
                    report.append("| " + " | ".join("---" for _ in headers) + " |")
                    report.extend("| " + " | ".join("" if value is None else str(value) for value in row) + " |"
                                  for row in rows)
                    report.append("")
        connection.commit()

    RESULTS.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"EDA concluída. Banco: {DB}")
    print(f"Resultados: {RESULTS}")


if __name__ == "__main__":
    main()
