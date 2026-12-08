# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. All three pass now. See `ISSUE.md` for the task and `NOTES.md` for what changed.

## API
- Live: https://job-feed-aditya.vercel.app/jobs?city=Pune&q=analyst
- Local: `pip install -r requirements.txt`, then `python app.py` and open http://127.0.0.1:5000/jobs?city=Pune&q=analyst
- `GET /jobs` params: `city` (any case or alias, e.g. `bangalore`), `q` (text in the job title), `fresher_only=false` to include every post. Returns a JSON array, newest first.
