"""HTTP API for the job feed. GET /jobs?city=Pune&q=analyst returns JSON, newest first."""
from flask import Flask, jsonify, request

from jobfeed.feed import load, search

app = Flask(__name__)
app.json.sort_keys = False  # keep each job's fields in data order
JOBS = load()  # 325 rows, read once at startup

@app.get("/")
def index():
    return {"try": "/jobs?city=Pune&q=analyst", "params": ["city", "q", "fresher_only=false"]}

@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher_only", "true").strip().lower() not in {"false", "0", "no"}
    results = search(JOBS, city=request.args.get("city"), role_contains=request.args.get("q"), fresher_only=fresher_only)
    return jsonify(results)

if __name__ == "__main__":
    app.run()
