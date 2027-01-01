# Study sheet spec format

A sheet is one JSON file in `study-sheets/specs/`, named `YYYY-MM-DD-<topic-slug>.json`.
Build it from the repo root:

```
tools/study_sheets/.venv/bin/python tools/study_sheets/build_sheet.py study-sheets/specs/<name>.json
```

The `.docx` lands in `study-sheets/`. Every font, including diagram text, is 12 pt or larger; the builder enforces this, so never shrink text to fit. Cut text instead.

## Top level

```json
{
  "title": "FastAPI, Pydantic & Virtual Environments",
  "subtitle": "One line: what this sheet is about",
  "stage": "KeepUp · Stage 1, Part 2",
  "date": "2026-12-30",
  "sections": [ { "heading": "...", "tag": "short italic tag", "cards": [ ... ] } ]
}
```

Text fields accept `**bold**`, `*italic*` and `` `code` ``.

## Card types

| type | Fields | Use it for |
|---|---|---|
| `definition` | `title`, `text` | The book definition, in plain words, 1–2 sentences |
| `keywords` | `title`?, `rows`: [[word, meaning], …] | 3–6 vocabulary words |
| `analogy` | `name`, `text`, `mapping`: [[analogy part, code part], …] | An everyday comparison plus a mapping table |
| `notes` | `title`?, `bullets`: [ … ] | 2–4 short gotchas or rules |
| `connect` | `title`?, `intro`?, `header`?, `rows`: [[book term, where it is in KeepUp], …] | Linking book terms to exact code in the repo |
| `comparison` | `title`, `columns`: ["", A, B], `rows`: [[aspect, a, b], …] | Two things that are easy to confuse (MVVM vs. UDF) |
| `code` | `lang` (Python, Kotlin, Compose, Java, Bash, YAML, JSON, XML), `title`?, `code`, `source`?, `lines`?, `callouts`? | A code example. Comments after `#` or `//` print green italic |
| `diagram` | `title`, `analogy`?, `height` (inches, default 2.4), `nodes`, `edges`, `caption`? | Flows, layers, request paths, who-calls-whom |
| `pair` | `cards`: [card, card] | Two short cards side by side (not code or diagram cards) |

### Code card rules
- Copy real code from the repo; set `source` (repo-relative path) and `lines` (from `grep -n` or reading the file).
- At most 14 lines and 72 characters per line, so nothing wraps at 12 pt. Shorten comments, never the code's meaning; if you shorten comments, write `"lines": "9–19 (comments shortened)"`.
- Code that is not in KeepUp yet is labeled as a preview in `title`, for example `"title": "preview, not in KeepUp yet"`.

### Diagram nodes and edges
- Node: `{"id", "label", "sub"?, "x", "y", "w"? (in, default 1.6), "h"? (in, default 0.7), "role"?}`.
  `x` and `y` are fractions of the diagram width and height (0 = left/top, 1 = right/bottom).
  `role`: `"core"` (teal: the piece that makes the pattern work), `"user"` (purple: the user or client), `"error"` (red), or omitted (beige).
- Edge: `{"from", "to", "label"?, "style"? ("dashed"), "both"? (two-way arrow), "role"? ("error"), "bend"? (curve, e.g. 0.2), "dx"?, "dy"? (label offset in inches)}`.
- At most 6 nodes. A label of 12 pt bold fits about 14 characters per inch of node width.
