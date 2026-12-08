# job-feed-starter

A small Python job feed for freshers. It cleans 325 fictional job posts into a fresher-only feed and serves it as a search API. This repo is my answer to the backend track of a hiring task: the brief is in [`ISSUE.md`](ISSUE.md) and a short summary is in [`NOTES.md`](NOTES.md).

**Live API:** [job-feed-aditya.vercel.app/jobs?city=Pune&q=analyst](https://job-feed-aditya.vercel.app/jobs?city=Pune&q=analyst)

| | Before | After |
|---|---|---|
| Tests (`pytest -q`) | 0 of 3 pass | the 3 original tests pass untouched, plus 11 new ones for `search()` and the API |
| Fresher posts in the feed | 124 of 206 | 206 of 206 |
| Duplicate rows in the feed | 8 | 0 |
| Cities listed under two names | 3 (Gurgaon/Gurugram, Delhi/New Delhi, Navi Mumbai/Mumbai) | 0 |

Every change against the starter is in one diff: [`de6d672...main`](https://github.com/Aditya060806/job-feed-starter/compare/de6d672...main).

## Quick start

Needs Python 3.9 or newer (tested on 3.12).

```bash
pip install pytest
pytest -q                          # 11 passed, 3 skipped (the 3 API tests need Flask)

pip install -r requirements.txt    # Flask, for the API and its tests
pytest -q                          # 14 passed
python app.py                      # then open http://127.0.0.1:5000/jobs?city=Pune&q=analyst
```

## What was broken

1. **The wrong number of years.** `min_years` read the last number in the text, so "0-2 yrs" became 2 and "1-3 years" became 3. 59 fresher posts looked senior and dropped out of the feed. It now takes the lowest number.
2. **Case-sensitive city names.** Aliases only matched lower case, so "Gurgaon", "Delhi" and "Navi Mumbai" passed through unchanged and three cities appeared under two names each. The lookup now ignores case and extra spaces.
3. **Case-sensitive dedupe.** "DATA ANALYST" and "Data Analyst" counted as different posts, so 8 re-listed posts stayed in the feed. Dedupe now ignores case and spacing.

Two fixes outside the brief:

- `load()` opened `data/jobs.json` relative to the current folder, so it failed when run from any other folder. It now finds the file from the package location.
- Plain `pytest -q`, the command in the brief, stopped with `ModuleNotFoundError: No module named 'jobfeed'` in a fresh checkout, because pytest only puts `tests/` on the import path. `python -m pytest` worked because Python also adds the current folder. `pytest.ini` adds the repo root (`pythonpath = .`), so both commands work. The test file is unchanged.

## Why dedupe also checks the link

The obvious fix for bug 3 is to lower-case the old key, company + title + city. That passes the tests and quietly breaks the feed.

The key is not unique in this data. With 8 companies, 10 titles and 7 cities there are only 560 combinations for 300 posts, so different jobs share a combination all the time. Keyed on those three fields alone, dedupe removes 94 rows: the 25 real re-listings plus 69 different jobs, 42 of them for freshers. For example, J125 (Lotus Health, Associate Product Manager, Pune, Fresher) disappears because J058, a 2+ years post with the same three fields, comes first in the file.

The data shows what a real duplicate looks like. Each of J301-J325 repeats an earlier post: same company, title, city, experience and date, with `?utm_source=feed` added to the link. In 12 of them the title is also in capitals. So the key also includes the link, with tracking parameters (`utm_*`, `gclid`, `fbclid`, `msclkid`), the `#fragment` and any trailing `/` removed. That removes exactly those 25 rows and nothing else.

The trade-off: if a site re-posts a job under a brand-new link, both copies stay. A visible duplicate is better than a fresher never seeing a job.

## API

### `GET /jobs`

| Parameter | What it does | Default |
|---|---|---|
| `city` | Only posts in this city. Ignores case and knows the aliases: `bangalore`, `Bangalore` and `BENGALURU` all match Bengaluru. | all cities |
| `q` | Only posts whose title contains this text, in any case. | all titles |
| `fresher_only` | Set to `false`, `0` or `no` to include posts that ask for 2+ years. | `true` |

The response is a JSON array of posts sorted by `posted_on`, newest first, or `[]` when nothing matches. Posts keep their original fields, and `city` holds the cleaned name. `GET /` returns a short usage hint.

```bash
curl "https://job-feed-aditya.vercel.app/jobs?city=Pune&q=analyst"
```

```json
[
  {
    "id": "J156",
    "title": "Data Analyst",
    "company": "Acme Labs",
    "city": "Pune",
    "experience": "0-2 yrs",
    "posted_on": "2026-11-13",
    "url": "https://jobs.example.com/156"
  }
]
```

J156 is the only fresher analyst job in Pune, and it says "0-2 yrs". The old code read that as 2 years, so before the fix this exact query had nothing to show.

More live requests:

| Request | Posts |
|---|---|
| [`/jobs`](https://job-feed-aditya.vercel.app/jobs) | 206, the whole fresher feed |
| [`/jobs?city=bangalore`](https://job-feed-aditya.vercel.app/jobs?city=bangalore) | 29, all shown as Bengaluru |
| [`/jobs?city=GURGAON&q=intern`](https://job-feed-aditya.vercel.app/jobs?city=GURGAON&q=intern) | 9 |
| [`/jobs?fresher_only=false`](https://job-feed-aditya.vercel.app/jobs?fresher_only=false) | 300, every unique post |
| [`/jobs?city=Atlantis`](https://job-feed-aditya.vercel.app/jobs?city=Atlantis) | 0, returns `[]` |

### From Python

```python
from jobfeed.feed import load, search

jobs = load()                                       # works from any folder
search(jobs, city="pune", role_contains="ANALYST")  # one post: J156
search(jobs, fresher_only=False)                    # all 300 unique posts, newest first
```

The original function names (`load`, `normalize_city`, `min_years`, `is_fresher`, `dedupe`, `fresher_feed`) are unchanged. `search(jobs, city=None, role_contains=None, fresher_only=True)` is new.

### How `search()` decides

1. Drop duplicates as described above. The first copy wins.
2. Keep fresher posts only (posts that accept 0 or 1 years of experience), unless `fresher_only=False`.
3. Clean the city name: `bangalore` becomes Bengaluru, `Gurgaon` Gurugram, `Delhi` New Delhi, `Navi Mumbai` Mumbai. Anything else is put in title case.
4. Filter by city and by text in the title. Empty filters are ignored.
5. Sort by `posted_on`, newest first. Dates are ISO (`YYYY-MM-DD`), so text order is date order, and posts with the same date keep their feed order.

The input list is never changed. Results are copies.

## Project layout

```
jobfeed/feed.py               cleaning rules and search()
app.py                        Flask app: GET /jobs, plus GET / with a usage hint
requirements.txt              Flask, the only dependency (only the API and its tests need it)
data/jobs.json                325 fictional posts
tests/test_feed.py            the three original tests, unchanged
tests/test_search_and_api.py  11 tests for search() and GET /jobs
pytest.ini                    lets plain pytest -q import jobfeed
NOTES.md                      what broke, what changed, what was thrown away
ISSUE.md                      the brief
```

## Known limits

- 17 "Senior Software Engineer" posts are tagged with fresher-level experience ("0-2 yrs", "Internship", "Fresher" and similar). The feed trusts the experience field, so they stay in.
- Experience parsing is simple. "intern" is a substring match, so "international" would count as 0 years, and "6 months" reads as 6 years. Neither appears in this data.
- The API loads the JSON file once at startup. There is no database, paging or auth, because 325 rows don't need them.

## Deploy

The live API runs on Vercel, which detects the Flask app in `app.py` without any config. `.vercelignore` keeps the local virtualenv out of the upload. To ship a change, run this from the repo folder:

```bash
vercel deploy --prod
```

Pushing to GitHub does not redeploy, because the Vercel project isn't linked to the repo.
