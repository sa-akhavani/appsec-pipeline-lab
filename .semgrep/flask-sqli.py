from flask import request
import db


def search(conn):
    q = request.args.get("q", "")
    # ruleid: flask-sqli
    conn.execute(f"SELECT * FROM players WHERE name LIKE '%{q}%'")


def via_concat(conn):
    name = request.form["name"]
    sql = "SELECT * FROM players WHERE name = '" + name + "'"
    # ruleid: flask-sqli
    conn.execute(sql)


def via_wrapper():
    name = request.args.get("name")
    # ruleid: flask-sqli
    db.run_raw(f"SELECT * FROM players WHERE name = '{name}'")


def parameterized(conn):
    q = request.args.get("q", "")
    # ok: flask-sqli
    conn.execute("SELECT * FROM players WHERE name = ?", (q,))


def cast_to_int(conn):
    n = int(request.args.get("n", 10))
    # ok: flask-sqli
    conn.execute(f"SELECT * FROM players LIMIT {n}")


def constant(conn):
    # ok: flask-sqli
    conn.execute("SELECT count(*) FROM players")
