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
- **Worked on:** Stage 1, Parts 0 and 1. Installed Claude Code (CLI + Android Studio plugin) and switched it to manual mode. Created the KeepUp repo, made the first commit, and pushed it to GitHub over SSH.
- **Learned:**
  - **PATH:** the shell only finds commands in the folders listed in `PATH`. Claude installed to `~/.local/bin`, which wasn't listed, so `claude` was "not found" until I added that folder in `~/.zshrc`. Apps like Android Studio read PATH only at startup, so they need a restart after a change.
  - **`git config` order:** plain `git config` saves to the repo's `.git/config`, which only exists after `git init`. `--global` saves to `~/.gitconfig` for every repo on my Mac. I use my GitHub no-reply email so my real email never appears in commits.
  - **add / commit / push:** `git add` puts changes in the box (staging). `git commit` seals and labels the box as a snapshot on my own shelf; it works offline and only exists on my Mac. `git push` ships the sealed boxes to the GitHub warehouse. Until I push, nobody else (and no CI) can see my commits, and if my laptop died they would be lost, so I push my branch at the end of every session.
  - **SSH vs. HTTPS remotes:** GitHub no longer accepts passwords for Git over HTTPS (it needs a personal access token). My Mac already had an SSH key registered with GitHub, so I switched the remote to `git@github.com:epearson3/KeepUp.git` and push with no password. `ssh -T git@github.com` checks that the key works.
  - **Protecting `main`:** even working alone, protection stops my own mistakes (force pushes, deleting `main`), forces every change through a pull request where CI tests run, and builds the same branch → PR → merge habit we use at work. It also matters once anyone else joins the repo.
- **Stuck on / questions:** `git config` failed before `git init` (fixed by running init first). Git defaulted to `master`; renamed to `main` and set `main` as my global default.
- **Next:** Protect `main` with a ruleset, then start Part 2 (FastAPI appointment service) on branch `stage1-appointment-service`.
