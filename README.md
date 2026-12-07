# Job feed (fresher jobs) - Beep hiring task, backend track

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed, and `app.py` serves it over HTTP.

Live: https://job-feed-beep-ujor.onrender.com/jobs?city=Pune&q=analyst
(Render free tier: the first request after an idle period can take up to ~50 seconds.)

## API

`GET /jobs` returns a JSON list, newest first (`posted_on` descending).

| Param | Meaning | Default |
|---|---|---|
| `city` | City filter, case-insensitive, aliases work (`bangalore` -> Bengaluru) | all cities |
| `q` | Case-insensitive match on the job title | no filter |
| `fresher_only` | `false` to include non-fresher posts | `true` |

Examples:
```
/jobs
/jobs?city=Pune&q=analyst
/jobs?city=bangalore
/jobs?fresher_only=false
```
The total count is also returned in the `X-Total-Count` response header.

## Python function

```python
from jobfeed.feed import load, search
search(load(), city="Pune", role_contains="analyst", fresher_only=True)
```

## Run locally

```
pip install -r requirements.txt
pytest -q          # 8 tests
python app.py      # http://localhost:8000/jobs  (set PORT=8001 to change the port)
```
Deploy command: `gunicorn app:app` (plain WSGI, no framework).

## More

- `ISSUE.md`: the original task description.
- `NOTES.md`: what broke, what I changed, what I threw away, limits.
