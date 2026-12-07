# NOTES
**What broke:** (1) `min_years` read the LAST number, so "0-2 yrs" became 2 and "1-3 years" became 3 and real freshers were dropped; (2) `normalize_city` looked up aliases case-sensitively ("bangalore" worked, "Bangalore" did not); (3) `dedupe` compared raw strings, so "DATA ANALYST"/"pune" duplicates survived (the URL utm param is not part of the key, so it never mattered).
**What I changed:** `min_years` takes the first number; alias lookup is lower-cased and whitespace-collapsed; dedupe key is company + title + normalized city, all case-insensitive; `load()` now resolves `data/jobs.json` from the file location, not the cwd.
**Added:** `search(jobs, city, role_contains, fresher_only)` (cleans, filters, newest first, id as tie-break) and `app.py` serving `GET /jobs?city=&q=` (plain WSGI, returns a JSON list, optional `fresher_only=false`). Tests added in `tests/test_search.py`; original tests untouched.
**Threw away:** no framework (Flask/FastAPI) to keep zero dependencies; no frontend (only one track). Kept the first of two duplicates, did not pick the newer one.
**Deployed:** https://job-feed-beep-ujor.onrender.com/jobs?city=Pune&q=analyst (Render free tier, first request after idle can take ~50s).
**Limits:** "Remote" is treated as a city; "1-3 years" counts as fresher because it accepts 1 year; no frontend built (backend track only).
