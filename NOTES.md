## What broke
- `min_years` used the last number, so "0-2 yrs" meant 2 years and "1-3 years" meant 3. That kept 59 fresher jobs out of the feed.
- City aliases and `dedupe` were case-sensitive, so "Gurgaon" never became "Gurugram" and 8 re-posts with their titles in capitals counted as new jobs.
## What I changed
- `min_years` takes the lowest number now. Aliases and `dedupe` ignore case and extra spaces, and `load()` works from any folder. Tests untouched, all 3 pass.
- `dedupe` also compares the job link with tracking params like `utm_source` stripped, which drops the 25 re-posts and nothing else. The feed went from 132 jobs to 206.
- Added `search()` and put it behind `GET /jobs` with Flask, deployed on Vercel. Plain `pytest -q` couldn't import `jobfeed`, so there's a `pytest.ini` too.
## What I threw away or skipped
- I first tried the old company + title + city key with case and city names fixed. It passed the tests but deleted 69 jobs that weren't duplicates, 42 of them for freshers. I dropped it.
- The frontend track. I also haven't written tests for `search()` or the API yet. I checked both with scripts, locally and on the live URL.
