"""
MCP SERVER - exposes 4 tools over stdio:
  1. find_employee                 -> SQLite DB
  2. list_employees_by_department  -> SQLite DB
  3. read_policy                   -> policies.txt (policy file)
  4. web_search                    -> DuckDuckGo (free, no API key)

IMPORTANT: with stdio transport never print() to stdout - it carries the
MCP protocol. Use stderr for logging.
"""
import sqlite3
import sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "employees.db"
POLICY_PATH = BASE_DIR / "policies.txt"

mcp = FastMCP("Employee Server")


def _log(msg: str) -> None:
    print(f"[server] {msg}", file=sys.stderr, flush=True)


def _query(sql: str, params: tuple = ()) -> list[sqlite3.Row]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def _format_employee(r: sqlite3.Row) -> str:
    return (
        f"Name: {r['name']}\n"
        f"Department: {r['department']}\n"
        f"Role: {r['role']}\n"
        f"Email: {r['email']}\n"
        f"Joined: {r['joined']}\n"
        f"Salary: {r['salary']}"
    )


@mcp.tool()
def find_employee(name: str) -> str:
    """Search the employee database by (partial) name, e.g. 'Ravi' or 'Alice Smith'.
    Returns department, role, email, joining date and salary."""
    _log(f"find_employee({name!r})")
    if not DB_PATH.exists():
        return "Database not found. Run `python setup_db.py` first."
    rows = _query("SELECT * FROM employees WHERE name LIKE ?", (f"%{name}%",))
    if not rows:
        return f"No employee found matching '{name}'."
    return "\n\n".join(_format_employee(r) for r in rows)


@mcp.tool()
def list_employees_by_department(department: str) -> str:
    """List all employees in a department, e.g. 'HR', 'IT', 'Engineering', 'Finance', 'Sales'."""
    _log(f"list_employees_by_department({department!r})")
    if not DB_PATH.exists():
        return "Database not found. Run `python setup_db.py` first."
    rows = _query("SELECT * FROM employees WHERE department LIKE ?", (f"%{department}%",))
    if not rows:
        return f"No employees found in department '{department}'."
    return "\n".join(f"- {r['name']} ({r['role']}, {r['email']})" for r in rows)


@mcp.tool()
def read_policy(topic: str = "") -> str:
    """Read the company policy file. Pass a topic such as 'leave', 'work from home',
    'reimbursement' or 'conduct'. Leave topic empty to list all policy titles."""
    _log(f"read_policy({topic!r})")
    if not POLICY_PATH.exists():
        return "Policy file not found."
    text = POLICY_PATH.read_text(encoding="utf-8")
    sections = [s.strip() for s in text.split("## ") if s.strip()]
    if not topic.strip():
        titles = [s.splitlines()[0] for s in sections]
        return "Available policies:\n" + "\n".join(f"- {t}" for t in titles)
    keywords = [w for w in topic.lower().split() if len(w) > 2] or [topic.lower()]
    matches = [s for s in sections if any(k in s.lower() for k in keywords)]
    if not matches:
        return f"No policy found for '{topic}'."
    return "\n\n".join(matches)


@mcp.tool()
def web_search(query: str, max_results: int = 5) -> str:
    """Search the web (DuckDuckGo) for current information that is NOT in the
    company database or policy file."""
    _log(f"web_search({query!r})")
    try:
        try:
            from ddgs import DDGS
        except ImportError:  # older package name
            from duckduckgo_search import DDGS
        results = list(DDGS().text(query, max_results=max_results))
    except Exception as e:  # network errors, rate limits, etc.
        return f"Web search failed: {e}"
    if not results:
        return "No web results found."
    return "\n\n".join(
        f"{i}. {r.get('title')}\n   {r.get('body')}\n   {r.get('href')}"
        for i, r in enumerate(results, 1)
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")