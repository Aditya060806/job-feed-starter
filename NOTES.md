## What broke
- `min_years` used the last number, so "0-2 yrs" meant 2 years and "1-3 years" meant 3. That kept 59 fresher jobs out of the feed.
- City aliases and `dedupe` were case-sensitive, so "Gurgaon" never became "Gurugram" and 8 re-posts with their titles in capitals counted as new jobs.
## What I changed
- `min_years` takes the lowest number now. Aliases and `dedupe` ignore case and extra spaces, and `load()` works from any folder. The 3 given tests pass and I didn't edit them.
- `dedupe` also compares the job link with tracking params like `utm_source` stripped, which drops the 25 re-posts and nothing else. The feed went from 132 jobs to 206.
- I added `search()` and served it at `GET /jobs` with Flask on Vercel, with 11 new tests. The 3 API tests skip if Flask isn't installed. Plain `pytest -q` couldn't find `jobfeed`, so there's a `pytest.ini`.
## What I threw away or skipped
- I first tried the old company + title + city key with case and city names fixed. It passed the tests but deleted 69 jobs that weren't duplicates, 42 of them for freshers. I dropped it.
- The frontend track. I also left in 17 "Senior Software Engineer" posts, since the data marks them as fresher jobs and I'd rather trust that field than guess from the title.
