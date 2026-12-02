"""Leaderboard: a tiny, deliberately vulnerable Flask service. This is "our code" for the week.

Planted bugs (don't fix them until a day's README tells you to):
  /search            SQL injection (f-string into execute) + reflected XSS (f-string HTML)
  /api/player        SQL injection through the db.run_raw() wrapper
  /player/<id>       stored XSS: the bio is rendered with |safe
Safe look-alikes the scanners must NOT flag: /, /greet, /player/<id> (the query), db.top_players.
"""
import os

from flask import Flask, abort, jsonify, render_template, request
from markupsafe import escape

import db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-not-a-secret")


@app.get("/")
def index():
    return render_template("index.html", players=db.top_players(request.args.get("n", 10)))


@app.get("/search")
def search():
    q = request.args.get("q", "")
    with db.connect() as conn:
        # VULN (SQLi): request data concatenated into SQL.
        rows = conn.execute(f"SELECT name, score FROM players WHERE name LIKE '%{q}%'").fetchall()
    items = "".join(f"<li>{r['name']}: {r['score']}</li>" for r in rows)
    # VULN (reflected XSS): q goes into HTML unescaped.
    return f"<h1>Results for {q}</h1><ul>{items}</ul>"


@app.get("/api/player")
def api_player():
    name = request.args.get("name", "")
    # VULN (SQLi): same bug, but the sink is hidden inside a helper in another file.
    return jsonify(db.run_raw(f"SELECT id, name, score FROM players WHERE name = '{name}'"))


@app.get("/player/<int:player_id>")
def player(player_id: int):
    p = db.get_player(player_id)  # safe query
    if not p:
        abort(404)
    return render_template("player.html", p=p)  # VULN (stored XSS): template uses |safe on bio


@app.post("/player/<int:player_id>/bio")
def set_bio(player_id: int):
    db.update_bio(player_id, request.form.get("bio", ""))
    return "", 204


@app.get("/greet")
def greet():
    # SAFE: escaped before it reaches HTML.
    return f"<p>Hello {escape(request.args.get('name', 'player'))}</p>"


@app.get("/health")
def health():
    return {"ok": True}


if __name__ == "__main__":
    db.init()
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "8080")))
