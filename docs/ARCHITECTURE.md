# KeepUp architecture

This document grows with the project. Record every important decision here with a short "why."

## Big picture

```
Android app  ──HTTP──▶  Orchestrator (Python)  ──▶  tracker-service
(MVVM + Compose UDF)                            ──▶  entry-service
                                                ──▶  reminder-service
```

- The app talks **only** to the orchestrator (from Stage 3 on). In Stages 1 and 2 it talks to a single service directly.
- Each service owns its own data. Services never read another service's data directly.

## Data model (target for Stage 2)

| Model | Holds |
|---|---|
| **Tracker** | id, name, icon, template (Course, Meal, Strength, Appointment, Custom) |
| **Field** | id, tracker id, name, type (text, number, date, checkbox, choice), required |
| **Entry** | id, tracker id, a value for each field, created time |
| **Reminder** | id, entry id, due time, priority |

Every tracker type is the same code with different fields. A template is just a pre-made list of fields.

## Orchestration flows (target for Stage 3)

**Home feed:** the app calls `GET /home`. The orchestrator asks the reminder, entry, and tracker services for their data, combines it, and sorts by priority (overdue → due today → upcoming). If one service is slow or down, the orchestrator returns what it has plus a warning instead of failing the whole feed.

**Add entry:** the app calls `POST /trackers/{id}/entries`. The orchestrator saves the entry, then creates its reminder. If the reminder step fails, the orchestrator either removes the entry (compensating action) or marks the reminder as pending.

## Android architecture

```
UI (Fragment + XML  OR  Composable)
        │ observes state / sends events
        ▼
    ViewModel
        │
        ▼
    Repository  ──▶  Retrofit API (later also Room)
```

### MVVM vs. Compose UDF in this project

| | MVVM screens | Compose UDF screens |
|---|---|---|
| UI | Fragment + XML layout + ViewBinding | `@Composable` functions |
| State | Several observable properties (for example `appointments`, `isLoading`, `error`) | One immutable `UiState` data class |
| User actions | Fragment calls ViewModel functions directly | UI sends events up (`onEvent(...)`); state flows down |
| Updating the screen | Observers set each View | Compose recomposes from the new state |

*Fill in real observations here once both styles exist (Stage 4).*

## Decision log

| Date | Decision | Why |
|---|---|---|
| | Monorepo with the Android app and `backend/` | One repo is easier to showcase and keeps the API and app changes in the same commits |
| | Android Studio project root = repo root | Kotlin, Python, and docs are all edited in one Android Studio window |
| | FastAPI for services | Modern, typed, automatic API docs at `/docs`, easy to test |
