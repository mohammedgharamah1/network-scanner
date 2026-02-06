from flask import Flask, render_template, jsonify
from scanner import scan_network

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/scan")
def scan():
    try:
        results = scan_network()
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8080)
