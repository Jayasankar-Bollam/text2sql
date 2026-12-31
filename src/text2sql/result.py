import re

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError


def read_schema(schema):
    """Turns 'Table users(id, name)' into {'users': {'id', 'name'}}."""
    found = re.findall(r"Table\s+(\w+)\s*\(([^)]*)\)", schema, re.I)
    return {
        table.lower(): {c.split()[0].lower() for c in cols.split(",") if c.strip()}
        for table, cols in found
    }


def check_sql(sql, schema):
    """Returns (problem or None, tables used)."""
    allowed = read_schema(schema)
    try:
        statements = sqlglot.parse(sql, read="postgres")
    except SqlglotError:
        return "the SQL could not be read", []
    if len(statements) != 1 or not isinstance(statements[0], exp.Query):
        return "only one SELECT query is allowed", []
    query = statements[0]
    if query.find(exp.Insert, exp.Update, exp.Delete):
        return "the query tries to change data", []
    temporary = {c.alias.lower() for c in query.find_all(exp.CTE)}
    tables = sorted({t.name.lower() for t in query.find_all(exp.Table)} - temporary)
    unknown = [t for t in tables if t not in allowed]
    if unknown:
        return "unknown table: " + ", ".join(unknown), []
    known = set().union(*(allowed[t] for t in tables))
    known |= {a.alias.lower() for a in query.find_all(exp.Alias)}
    used = {c.name.lower() for c in query.find_all(exp.Column) if c.name != "*"}
    if used - known:
        return "unknown column: " + ", ".join(sorted(used - known)), []
    return None, tables


def make_result(x):
    answer = x["answer"]
    sql, tables = answer["sql_query"].strip(), []
    explanation, conditions = answer["explanation"], answer["conditions_applied"]
    if sql:
        problem, tables = check_sql(sql, x["schema"])
        if problem:
            sql, explanation, conditions = "", "Query blocked: " + problem, ["MISSING: " + problem]
    elif not any(c.startswith(("REFUSED", "UNCLEAR", "MISSING")) for c in conditions):
        conditions = ["MISSING: see explanation"]
    return {
        "sql_query": sql,
        "explanation": explanation,
        "tables_used": tables,
        "conditions_applied": conditions,
    }