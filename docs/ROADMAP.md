# KeepUp roadmap

Each stage ends with a working app that can be demoed. Don't start a stage until the previous one is done.

| Stage | Goal | Back end | Android | Status |
|---|---|---|---|---|
| **1** | One hard-coded tracker type: appointments | One FastAPI service with list + create endpoints, pytest tests | Appointment list screen in **MVVM** (Fragment + XML + ViewModel), calls the service | 🚧 In progress |
| **2** | Generic tracker model + templates | Tracker, Field, and Entry models; Course, Meal, Strength, Appointment templates | Tracker list (MVVM) and tracker detail screens | ⏳ |
| **3** | Orchestration + priority home feed | Orchestrator service; separate tracker, entry, and reminder services (Docker Compose); timeouts, retries, partial failures | Home feed in **Compose UDF** | ⏳ |
| **4** | Migration + dynamic forms | — | Migrate the Stage 1 MVVM screen to Compose UDF (`ComposeView` interop), add-entry form built from field definitions | ⏳ |
| **5** | Custom trackers | User-defined fields | Create-your-own-tracker flow | ⏳ |
| **6** | Polish | Authentication, persistence (database) | Local notifications (WorkManager), offline cache (Room), Hilt, error/loading states | ⏳ |

Continuous throughout: unit tests, GitHub Actions CI, small commits, learning log entries.
