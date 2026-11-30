"""Creates employees.db (SQLite) with sample data. Run once."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "employees.db"

EMPLOYEES = [
    ("Ravi Kumar",   "Engineering", "ravi.kumar@example.com",   "Senior Developer",  95000, "2021-03-15"),
    ("Alice Smith",  "HR",          "alice@example.com",        "HR Manager",        85000, "2019-07-01"),
    ("Bob Johnson",  "IT",          "bob@example.com",          "System Admin",      70000, "2020-11-20"),
    ("Charlie Brown","Finance",     "charlie@example.com",      "Accountant",        65000, "2022-01-10"),
    ("Priya Sharma", "Engineering", "priya.sharma@example.com", "Data Engineer",     90000, "2022-06-05"),
    ("Ravi Verma",   "Sales",       "ravi.verma@example.com",   "Sales Executive",   60000, "2023-02-18"),
]

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DROP TABLE IF EXISTS employees")
    conn.execute(
        """CREATE TABLE employees (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               name TEXT NOT NULL,
               department TEXT NOT NULL,
               email TEXT NOT NULL,
               role TEXT NOT NULL,
               salary INTEGER NOT NULL,
               joined TEXT NOT NULL
           )"""
    )
    conn.executemany(
        "INSERT INTO employees (name, department, email, role, salary, joined) VALUES (?,?,?,?,?,?)",
        EMPLOYEES,
    )
    conn.commit()
    conn.close()
    print(f"Created {DB_PATH} with {len(EMPLOYEES)} employees.")

if __name__ == "__main__":
    main()