# Learning log

One short entry per coding day, in my own words. This is for me, and it shows growth over time.

## Template

### YYYY-MM-DD
- **Worked on:**
- **Learned:**
- **Stuck on / questions:**
- **Next:**

---

### 2026-12-27
- **Worked on:** Stage 1, Parts 0 and 1. Installed Claude Code (CLI + Android Studio plugin) and switched it to manual mode. Created the KeepUp repo, made the first commit, and pushed it to GitHub over SSH. Started Part 2: learned the FastAPI concepts and chose the appointment fields (no code yet).
- **Learned:**
  - **PATH:** the shell only finds commands in the folders listed in `PATH`. Claude installed to `~/.local/bin`, which wasn't listed, so `claude` was "not found" until I added that folder in `~/.zshrc`. Apps like Android Studio read PATH only at startup, so they need a restart after a change.
  - **`git config` order:** plain `git config` saves to the repo's `.git/config`, which only exists after `git init`. `--global` saves to `~/.gitconfig` for every repo on my Mac. I use my GitHub no-reply email so my real email never appears in commits.
  - **add / commit / push:** `git add` puts changes in the box (staging). `git commit` seals and labels the box as a snapshot on my own shelf; it works offline and only exists on my Mac. `git push` ships the sealed boxes to the GitHub warehouse. Until I push, nobody else (and no CI) can see my commits, and if my laptop died they would be lost, so I push my branch at the end of every session.
  - **SSH vs. HTTPS remotes:** GitHub no longer accepts passwords for Git over HTTPS (it needs a personal access token). My Mac already had an SSH key registered with GitHub, so I switched the remote to `git@github.com:epearson3/KeepUp.git` and push with no password. `ssh -T git@github.com` checks that the key works.
  - **Protecting `main`:** even working alone, protection stops my own mistakes (force pushes, deleting `main`), forces every change through a pull request where CI tests run, and builds the same branch → PR → merge habit we use at work. It also matters once anyone else joins the repo.
  - **FastAPI (the front desk):** a Python web framework that matches an HTTP request, such as `GET /books`, to a Python function and turns the return value into JSON. Uvicorn is the front door: it listens on the network port and hands requests to FastAPI. On Android, Retrofit describes the calls the app sends; FastAPI defines the endpoints that receive them.
  - **Pydantic (the intake form):** describes the shape of data as a class and checks real data against it at runtime. Python doesn't enforce type hints on its own. A model looks like a Kotlin data class, but it also validates.
  - **How they fit together:** FastAPI matches the route, sees the model type on the function, and has Pydantic check the JSON body. Valid data: my function runs with a real object. Invalid data, such as a missing title: the client gets a 422 and my function never runs. An empty title (`""`) still passes, because it is a valid `str`, unless I add a rule. FastAPI also uses the types to build the docs page at `/docs`.
  - **Virtual environment (a toolbox per project):** a folder with one project's own Python command and packages, so upgrading a package here can't break another project. Activating it mostly puts its `bin` folder at the front of `PATH`, and only for that terminal session. If I see `No module named 'fastapi'` in a new tab, I check that the venv is activated first (`which python`). I commit the dependency list, not the venv, like Gradle.
  - **Two models for one appointment:** the create request has no `id`; the saved appointment does. The server picks the `id` because two phones could pick the same one. It's like a coat check: I hand over the coat and get the ticket number back.
  - **Appointment fields:** title, datetime, and location are required; notes are optional. Date and time are one `datetime` field, which makes sorting the home feed easier. The tradeoff is that all-day appointments have no natural time.
- **Stuck on / questions:** `git config` failed before `git init` (fixed by running init first). Git defaulted to `master`; renamed to `main` and set `main` as my global default. Two-finger scrolling stopped working in Android Studio's terminal after I turned on Claude Code's no-flicker mode.
- **Next:** Protect `main` with a ruleset (if not done yet). Create the venv for the appointment service, install FastAPI, and write the two Pydantic models.
