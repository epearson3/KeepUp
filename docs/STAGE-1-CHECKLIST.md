# Stage 1 checklist: one tracker type (appointments)

**Goal:** a Python service that stores appointments, and an Android MVVM screen that lists them.
**You write all the code.** Ask the tutor for explanations, hints, and reviews (see `CLAUDE.md`).
Tick each box as you finish it, and commit after every part.

---

## Part 0: Tools (about 30 minutes)

- [ ] Android Studio is installed and up to date.
- [ ] In Android Studio, install the **Python Community Edition** plugin (Settings → Plugins → Marketplace) and the **Claude Code [Beta]** plugin by Anthropic, then restart.
- [ ] Delete the empty `android` folder inside `KeepUp` (Finder). The Android project will live at the repo root instead, so everything opens in one window.
- [ ] `python3 --version` in Terminal shows **3.11 or newer**. If not, install the current Python from python.org.
- [ ] `git --version` works in Terminal.
- [ ] You have a personal GitHub account, separate from any work account.

> **Learn:** Why should a portfolio project use a personal account and never contain work code?

---

## Part 1: Git and GitHub (about 45 minutes)

- [ ] In Terminal, go to this folder: `cd ~/AndroidStudioProjects/KeepUp`
- [ ] `git init` to turn this folder into a Git repository (it creates a hidden `.git` folder).
- [ ] Set your Git identity for this repo (this only works after `git init`). Using your GitHub "noreply" email keeps your real email private:
  `git config user.name "Evan Pearson"` and `git config user.email "<your-id>+<username>@users.noreply.github.com"`
- [ ] Check `git status` and confirm `.DS_Store` and `.idea/` are **not** listed (the `.gitignore` handles that).
- [ ] First commit: `git add .` then `git commit -m "Set up KeepUp repo with docs and tutor rules"`
- [ ] Create an empty repository named `KeepUp` on GitHub (no README, since you already have one).
- [ ] Connect and push: `git branch -M main`, `git remote add origin <repo URL>`, `git push -u origin main`
- [ ] **Protect `main`** (Settings → Branches). On a free account this requires a **public** repo. From now on, work on a branch and merge with a pull request, just like at work.

> **Learn:** What is the difference between `git commit` and `git push`? Why protect `main`?

---

## Part 2: The appointment service in Python (about 3 to 5 sessions)

Work on a branch: `git checkout -b stage1-appointment-service`

**Setup**
- [ ] Create `backend/tracker_service/` and a virtual environment inside `backend/` (`python3 -m venv .venv`, then `source .venv/bin/activate`).
- [ ] Install FastAPI and the test tools: `pip install "fastapi[standard]" pytest`, then save them with `pip freeze > requirements.txt`.

**Build it** (ask the tutor to explain each idea before you code it)
- [ ] An `Appointment` model with Pydantic: id, title, doctor or location, date and time, notes (optional).
- [ ] An in-memory list as the "database" for now (it resets when the server restarts, which is fine for Stage 1).
- [ ] `GET /appointments` returns all appointments, sorted by date and time.
- [ ] `POST /appointments` creates one and returns **201 Created**.
- [ ] `GET /appointments/{id}` returns one appointment, or **404** if it doesn't exist.
- [ ] Run it with `fastapi dev`, open `http://127.0.0.1:8000/docs`, and try every endpoint by hand.

**Test it**
- [ ] Write pytest tests with FastAPI's `TestClient`: list (empty and non-empty), create (201), get one (200), get a missing id (404), and create with bad data (422).
- [ ] All tests pass with `pytest`.
- [ ] Commit, push the branch, open a pull request, ask the tutor for a review, and merge.

> **Learn:** Why 201 instead of 200 for create? What does a 422 mean, and who generates it? How is `TestClient` like the Django test client you used in D781?

---

## Part 3: The Android MVVM screen (about 4 to 6 sessions)

Work on a branch: `git checkout -b stage1-appointment-list`

**Create the project**
- [ ] Android Studio → New Project → **Empty Views Activity** (XML-based, which is what you want for MVVM). Name: `KeepUp`. Package: something like `com.<yourname>.keepup`. Language: Kotlin. Build configuration: Kotlin DSL.
- [ ] Set **Save location** to the repo root, `~/AndroidStudioProjects/KeepUp`. It will warn that the folder isn't empty (your docs and `backend/` are there); continue.
- [ ] Run `git status`. If the wizard changed `.gitignore`, open it and make sure both your original lines and Android Studio's lines are kept.
- [ ] In the Project panel, switch the view from **Android** to **Project** so you can see `backend/` and `docs/` next to `app/`.
- [ ] Run the empty app on an emulator, then commit.

**Build the layers** (bottom to top, one commit each)
- [ ] `Appointment` data class matching the service's JSON.
- [ ] Retrofit API interface with `getAppointments()`. The emulator reaches your Mac's server at `http://10.0.2.2:8000/`.
- [ ] Allow plain HTTP **only for `10.0.2.2` in debug** with a network security config, and add the `INTERNET` permission. (Ask the tutor why Android blocks plain HTTP by default.)
- [ ] `AppointmentRepository` that calls the API. For now, create it by hand; Hilt comes in Stage 6.
- [ ] `AppointmentListViewModel` in classic MVVM style: **separate** observable properties for the list, loading, and error (StateFlow or LiveData). This is deliberate, so you can compare it with Compose UDF's single `UiState` in Stage 4.
- [ ] `AppointmentListFragment` with an XML layout, ViewBinding, and a RecyclerView + adapter that shows title, doctor, and date.
- [ ] Loading and error states are visible (a progress bar and an error message with a Retry button).

**Test it**
- [ ] Unit test the ViewModel with a fake repository: success, empty list, and error.
- [ ] Commit, push, open a pull request, get a tutor review, and merge.

> **Learn:** Why must the Fragment never call Retrofit directly? What survives a screen rotation: the Fragment or the ViewModel? Why?

---

## Part 4: CI with GitHub Actions (about 1 to 2 sessions)

- [ ] Write `.github/workflows/backend-tests.yml` yourself (you've done this before with GitLab in D781). It should run on every push and pull request, set up Python, install `requirements.txt`, and run `pytest` in `backend/`.
- [ ] Make it fail on purpose once (break a test), confirm the run turns red, then fix it.
- [ ] Add a CI status badge to the top of `README.md`.

> **Learn:** How does a GitHub Actions *workflow / job / step* map to GitLab's *pipeline / stage / job*?

---

## Stage 1 is done when

- [ ] The app shows appointments from the running Python service, with loading and error states.
- [ ] Back-end and ViewModel tests pass, and CI is green on `main`.
- [ ] `README.md` explains how to run the service and the app.
- [ ] `docs/ARCHITECTURE.md` has at least two new decision-log entries you wrote.
- [ ] `docs/LEARNING-LOG.md` has an entry for each day you worked.
- [ ] `docs/ROADMAP.md` shows Stage 1 as ✅.
