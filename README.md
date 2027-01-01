# KeepUp

**One app to keep up with everything.** KeepUp is an Android app where you create your own trackers (school courses, meals, strength training, doctor appointments, or anything else) and see every upcoming reminder in one priority-sorted home feed.

> Status: 🚧 Stage 1 in progress. See [docs/ROADMAP.md](docs/ROADMAP.md).

## Why this project exists

KeepUp is a learning and portfolio project. It practices two things I use at work and in school:

- **Python service orchestration:** an orchestrator service coordinates several small back-end services and returns one combined result to the app.
- **Android UI architecture in both styles:** some screens use **Kotlin MVVM** (Fragments + XML + ViewModel), and others use **Jetpack Compose with Unidirectional Data Flow (UDF)**. One screen is deliberately built in MVVM first and then migrated to Compose, to show how a real migration works.

## Tech stack

| Layer | Technology |
|---|---|
| Android UI (classic) | Kotlin, Fragments, XML layouts, ViewBinding, ViewModel, StateFlow |
| Android UI (modern) | Kotlin, Jetpack Compose, UDF (single `UiState` + events) |
| Android data | Repository pattern, Retrofit, Room (later), Hilt (later) |
| Back end | Python, FastAPI, Pydantic, pytest |
| Orchestration | Orchestrator service calling tracker, entry, and reminder services |
| Quality | Unit tests on both sides, GitHub Actions CI |

## Repository layout

```
KeepUp/
├── app/            # Android app module (Kotlin), created by Android Studio
├── backend/        # Python services
├── gradle/, *.gradle.kts   # Android build files, created by Android Studio
├── docs/           # Roadmap, architecture, checklists, learning log
├── study-sheets/   # Printable study cards (Word files built from specs/)
├── tools/          # Study sheet builder
├── CLAUDE.md       # Rules for the AI tutor working in this repo
└── README.md
```

The whole repository is one Android Studio project, so the Kotlin app, the Python services, and the docs are all edited in one window (with the Python Community Edition plugin).

## Running it

Instructions are added as each stage is built. See the checklist for the current stage in [docs/](docs/).

## Design decisions

Key decisions and the reasoning behind them are recorded in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), including a side-by-side comparison of MVVM and Compose UDF once both exist.
