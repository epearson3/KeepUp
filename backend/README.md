# KeepUp back end

Python services built with FastAPI.

| Service | Stage | Purpose |
|---|---|---|
| `tracker_service` | 1 | Stage 1: appointments only. Stage 2: trackers, fields, entries |
| `orchestrator` | 3 | The only service the app calls; combines the others |
| `entry_service`, `reminder_service` | 3 | Split out of `tracker_service` when orchestration starts |

Edit these in Android Studio with the Python Community Edition plugin; set the interpreter to `backend/.venv`.

Setup and run instructions are added as each service is built. See `../docs/STAGE-1-CHECKLIST.md`.
