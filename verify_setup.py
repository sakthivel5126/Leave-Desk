"""Read-only Leave Desk checks. Run with the same Python used for Streamlit."""
from collections import Counter
from contextlib import closing
import csv
from importlib import import_module
from importlib.metadata import version
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "Datasets"
SQL = ROOT / "SQL_Connection"
sys.path.insert(0, str(SQL))
sys.dont_write_bytecode = True
errors = []


def check(label, operation):
    try:
        print("PASS", label, operation())
    except Exception as exc:
        errors.append(label)
        print("FAIL", label, type(exc).__name__, str(exc)[:180])


def require(condition, message):
    if not condition:
        raise ValueError(message)


def packages():
    from packaging.requirements import Requirement
    installed = []
    for line in (ROOT / "requirements.txt").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        req = Requirement(line)
        current = version(req.name)
        require(current in req.specifier, "Install " + line)
        import_module(req.name.replace("-", "_"))
        installed.append(req.name + " " + current)
    return ", ".join(installed)


def connect(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def integrity(db):
    require(db.execute("PRAGMA integrity_check").fetchone()[0] == "ok", "Integrity failure")
    require(db.execute("PRAGMA foreign_key_check").fetchone() is None, "Invalid reference")


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sources():
    from lookup_database import read_source_csvs, TABLES
    # The app builds its working lookup in memory from all four source files.
    with read_source_csvs() as current, closing(connect(DATA / "leave_lookup.sqlite3")) as saved:
        integrity(current)
        integrity(saved)
        counts = []
        for table in (*TABLES, "annual_balances"):
            query = "SELECT * FROM " + table
            rows = Counter(map(tuple, current.execute(query)))
            require(rows, "Empty table " + table)
            counts.append(table + "=" + str(sum(rows.values())))
            if table != "annual_balances":
                require(rows == Counter(map(tuple, saved.execute(query))), table + " differs from packaged lookup")
        missing = current.execute("""SELECT count(*) FROM leave_requests r
            LEFT JOIN employee_leave_balances b ON b.employee_id=r.employee_id
            AND b.leave_type=r.leave_type AND b.location_id=r.location_id
            WHERE b.employee_id IS NULL""").fetchone()[0]
        require(not missing, "Unmatched employee, leave type or office")
        return ", ".join(counts)


def request_store(path):
    from request_export import history_rows, FIELDS
    snapshot = path.with_suffix(".history.csv")
    with closing(connect(path)) as db:
        integrity(db)
        rows = list(history_rows(db))
    if not rows and not snapshot.exists():
        return "empty database"
    exported = csv_rows(snapshot)
    by_id = {row["request_id"]: row for row in exported}
    require(len(rows) == len(exported) == len(by_id) == len({r["request_id"] for r in rows}),
            "Duplicate ID or different row counts")
    for row in rows:
        if "leave_date" in row:
            row.update(leave_type="Emergency Leave", start_date=row["leave_date"], end_date=row["leave_date"])
        row.setdefault("status_updated_at_utc", row["created_at_utc"])
        expected = {k: str(row[k]) if row.get(k) is not None else "" for k in FIELDS}
        require(by_id.get(row["request_id"]) == expected, "Request fields differ from CSV")
    return str(len(rows)) + " rows match CSV " + str(dict(Counter(r["status"] for r in rows)))


if __name__ == "__main__":
    print("Python", sys.version.split()[0])
    check("dependencies", packages)
    check("source CSVs and SQLite", sources)
    for name in ("mentor_demo_requests", "pending_leave_requests"):
        path = SQL / (name + ".sqlite3")
        if path.exists():
            check(name, lambda: request_store(path))
        elif path.with_suffix(".history.csv").exists():
            errors.append(name)
            print("FAIL", name, "CSV exists without its database")
        else:
            print("SKIP", name, "no local request history yet")
    print("Checks failed" if errors else "All available checks passed")
    sys.exit(int(bool(errors)))
