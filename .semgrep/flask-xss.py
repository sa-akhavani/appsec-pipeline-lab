from flask import Flask, jsonify, render_template, request
from markupsafe import escape

app = Flask(__name__)


@app.get("/search")
def search():
    q = request.args.get("q", "")
    # ruleid: flask-reflected-xss
    return f"<h1>Results for {q}</h1>"


@app.route("/hello")
def hello():
    name = request.args["name"]
    body = "<p>Hi " + name + "</p>"
    # ruleid: flask-reflected-xss
    return body


@app.get("/greet")
def greet():
    # ok: flask-reflected-xss
    return f"<p>Hello {escape(request.args.get('name', ''))}</p>"


@app.get("/api")
def api():
    # ok: flask-reflected-xss
    return jsonify(q=request.args.get("q"))


@app.get("/page")
def page():
    # ok: flask-reflected-xss
    return render_template("page.html", q=request.args.get("q"))


def not_a_view():
    # ok: flask-reflected-xss
    return request.args.get("q")
