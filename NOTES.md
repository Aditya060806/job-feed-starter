# NOTES
- **What broke:** `min_years` took the last number, so 59 "0-2 yrs"/"1-3 years" posts read as senior. City aliases and `dedupe` were case-sensitive. Old feed: 132 posts, 82 real fresher posts missing, 8 duplicates in, cities split (Gurgaon/Gurugram, Delhi/New Delhi, Navi Mumbai/Mumbai).
- **What I changed:** the lowest number wins; aliases and dedupe ignore case and spacing; `load()` works from any folder. Tests untouched, 3/3 pass; the feed is now 206 posts.
- **Dedupe key:** company + title + city is not unique here. Keyed on that alone, 94 rows go: the 25 re-listings plus 69 distinct posts (own link, date, experience), 42 of them for freshers. So the key also has the link minus `utm_*`/`gclid`/`fbclid`; exactly the 25 re-listed rows (J301-J325) go.
- **Backend:** `search()` in `jobfeed/feed.py`; `app.py` (Flask) serves `GET /jobs?city=Pune&q=analyst`, JSON newest first. Live: https://job-feed-aditya.vercel.app/jobs?city=Pune&q=analyst
- **What I threw away:** the 25 duplicate rows and the company+title+city-only key. I skipped the frontend track.
- **Limits:** 17 "Senior ..." titles are tagged "Fresher"/"0-2 yrs"; they stay because I trust the experience field. "intern" is a substring match ("international" would count as 0 years) and "6 months" reads as 6 years. No new tests for `search()` or the API; I checked both by script, locally and live.
