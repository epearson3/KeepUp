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

### 2026-12-30
- **Worked on:** Stage 1 back end. Committed the two Pydantic models, then wrote `main.py` with `GET /appointments` and `POST /appointments`. Installed pytest and wrote 4 passing tests in `test_main.py`. Also had a printable study sheet made for `git add`, `commit`, and `push`.
- **Learned:**
  - **`main.py` (the front desk):** it holds the `FastAPI()` app object, the list of appointments, and the endpoints. The list is only in memory, so it empties whenever the server restarts, until the database in Stage 6.
  - **Decorators:** the `@app.get("/appointments")` line above a function tells FastAPI to call it when that request comes in. It's the server-side partner of Retrofit's `@GET`.
  - **GET vs. POST:** GET reads data; POST sends data to create something. A browser's address bar only sends GET, so I try POST from the `/docs` page.
  - **Status codes:** 200 = OK, 201 = created, 422 = the client sent bad data, 500 = my code broke.
  - **`model_dump()` and `**`:** `model_dump()` turns a Pydantic model into a dictionary, and `**` unpacks it into named arguments. That's how an `AppointmentCreate` plus an `id` becomes an `Appointment`.
  - **An id counter (the deli ticket machine):** the number only goes up, so an id is never reused. `len(appointments) + 1` can repeat an id once appointments can be deleted.
  - **Local vs. top-level variables:** a variable created inside a function is made fresh on every call, like installing a new ticket machine for each customer. The counter has to live outside the function to keep its value. `global next_id` goes on its own line, because it's a statement, not a value. `appointments.append()` doesn't need `global`, because it changes the list instead of reassigning the name.
  - **Reading a traceback:** start at the bottom. The last line says what went wrong, and the lines above it say where. A `SyntaxError` stops the whole file from loading; an `AttributeError` only appears when that line runs. Kotlin's compiler would catch a wrong method name before the app ran, but Python doesn't, so tests matter even more.
  - **pytest and `TestClient` (a pretend phone):** pytest finds files named `test_*.py` and functions starting with `test_`, like JUnit. `TestClient` sends requests to the app in memory, so the server doesn't need to be running.
  - **`assert`:** means "this must be true". If it's false, the test stops there and fails, so any checks below it don't run.
  - **Independent tests (a clean kitchen):** my first tests passed together, but two failed when run alone because they relied on data left by earlier tests. A fixture with `autouse=True` resets the list and counter before every test, like `@Before` in JUnit. It needs `import main`, because `from main import next_id` makes a separate name.
  - **`requirements-dev.txt`:** keeps test tools out of the real server's install, like `testImplementation` in Gradle.
  - **`AM` in `git status --short`:** I staged a file and then edited it. `git add` copies the file as it is at that moment, so I have to add it again or the commit gets the older version.
- **Stuck on / questions:** Three bugs in the POST endpoint, all fixed: `.dump()` instead of `.model_dump()` (500 error), the counter inside the function (every id was 1), and `new_id = global next_id` (syntax error).
- **Next:** Protect `main` with a ruleset (if not done yet). Finish Part 2 of the Stage 1 checklist: sort `GET /appointments` by date, add `GET /appointments/{id}` with a 404, test both, then open a pull request and merge. After that, start the Android appointment list screen in MVVM.

### 2026-12-31
- **Worked on:** Stage 1, Part 3 (Android). Committed and pushed the empty Android Studio project on `stage1-appointment-list`. Wrote the first layer of the app, the `Appointment` data class in the `data` package, and fixed it over a few reviews until it matched the server.
- **Learned:**
  - **Commit the template first:** committing the empty project before adding features means my next diff shows only code I wrote. `app/` and `gradle/libs.versions.toml` were still untracked, so without them a clone of the repo couldn't build.
  - **`libs.versions.toml` (the version catalog):** one list of library versions that the Gradle build files look up.
  - **Building bottom to top:** Fragment → ViewModel → Repository → Retrofit → `Appointment`. I start with the data because every layer above passes `Appointment` objects around, and it depends on none of them.
  - **Data class:** a Kotlin class that only holds data. It's the app's copy of the form the Python service fills out. It looks like the Pydantic model but doesn't check rules such as `min_length=1`; the server does that. `val` means a loaded appointment can't change underneath the screen.
  - **The class is one side of a contract:** the names and types have to match the server's JSON. Kotlin's compiler can't see my Python code, so a mismatch only shows up when the app runs.
  - **Matching types:** Python `int` → `Int`, `str` → `String`, `str | None` → `String?`. The `?` makes Kotlin force me to handle a missing value before I use it.
  - **Dates in JSON:** JSON has no date type, so `starts_at` arrives as text. It's a `String` for now, and I'll convert it when I display it.
  - **Check new imports:** autocomplete can pick a class with the right name from the wrong package. `org.w3c.dom.Text` is a piece of an XML document, not Kotlin's text type. Compose has its own `Text` too, in `androidx.compose.material3`.
- **Stuck on / questions:** My first version had `id` as a `String`, `startTime` as a `Long`, and `notes` as never null. Then I used `Text` instead of `String` for `startsAt`. All fixed. `AM` showed up in `git status` again, so I had to re-add the file before committing.
- **Next:** Write the Retrofit interface with `getAppointments()`: learn how Retrofit works, add the first libraries to `libs.versions.toml`, and connect the JSON name `starts_at` to `startsAt`. After that, allow plain HTTP for `10.0.2.2` in debug only and add the `INTERNET` permission.
