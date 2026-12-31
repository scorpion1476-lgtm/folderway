# Setting up without Python

Make the same files by hand, with the file tools.

1. Copy everything under `assets/core/` to the project. For each chosen kind, copy everything under `assets/records/`, `assets/knowledge/`, `assets/memory/`, `assets/organisation/`, `assets/brand/` or `assets/code/` as well. The path under that folder is the path in the project.
2. **Steps:** for each step make `stages/01-name/` with `CONTEXT.md` from `assets/steps/stage.md`, and empty folders `references/` and `output/`. Number them 01, 02, 03. Under Reads, the first step names `../../reference/`, and each later step names the `output/` of the one before, such as `../01-collect/output/`.
3. **Areas:** for each area make `areas/name/` with `CONTEXT.md` from `assets/areas/area.md`, and an empty folder `work/`.
4. Copy `assets/settings.json` to `.claude/settings.json`, and `scripts/check.py` to `tools/check.py`. Somebody with Python can use it later.
5. Fill in every `{{...}}`: the name, the purpose, the place for facts (`memory/`, or the record, note or file they belong to), a line for each kind under "Where things are" in `AGENTS.md`, and a line for each kind in the table of `CONTEXT.md`:

| Kind | Line in `AGENTS.md` | Task, go to, read, leave out in `CONTEXT.md` |
|---|---|---|
| Steps | `stages/`: the steps of the work, in order | Start or continue a run; the first step without a checked result; its `CONTEXT.md` and what it names; other steps |
| Areas | `areas/`: one folder for each kind of work | The area's name; its folder; its `CONTEXT.md`; other areas |
| Records | `records/`: one folder for each person, client, project or meeting | Look up a record; `records/_index.md`, then the record; its `CONTEXT.md`; other records |
| Knowledge | `knowledge/`: what we know, in linked notes with sources | Answer from what we know; `knowledge/_index.md`; `essentials/`, then the notes that fit; raw sources |
| Memory | `memory/`: what came up in earlier sessions and a later one needs | Remember or recall something; `memory/_index.md`; `memory/README.md`, then the notes that fit; other notes, and `raw/` unless a detail is missing |
| Organisation | `teams/`: how each team works. `patterns/`: what three teams or more have in common | See how a team works; `teams/_index.md`; that team's cards; other teams |
| Brand | `brand/`: logos, pictures, icons, starters, and how our work looks | Make something in our look; `brand/`; its `CONTEXT.md`; the picture files, until one is chosen |
| Code | `docs/map/`: the main parts of the code, and what else moves | Change the code; `docs/map/effects.md`; the cards it names; cards not affected |

6. Under Layout in `AGENTS.md`, draw the folders as a tree between the two marks: one line for each folder, two spaces for each level, and a few words about what is in it. Folders only, 60 lines at most, and without what programs make, such as `node_modules`. Draw it again whenever a folder is added, moved or renamed.
7. Knowledge also gets the empty folders `essentials`, `concepts`, `claims`, `plans` and `sources/raw`. Memory gets `raw`. Brand gets `logos`, `pictures`, `icons` and `starters` in `brand/`. Organisation gets `patterns`. Code gets `docs/map/things` and `docs/map/actions`. Write each `_index.md` as a table with name, type, status and about.
8. Add to `.gitignore` the lines that are missing: `.env`, `.env.*`, `!.env.example`, `*.pem`, `*.key`, `.DS_Store`, `Thumbs.db`, `__pycache__/`, `/reference/`, `.claude/settings.local.json`, and `memory/raw/` when memory was chosen.
9. Never overwrite a file that exists. Write text as UTF-8.

Then check by hand: no `{{` or `[Fill in:` is left without a reason, every path under Reads exists, every step and area has the parts Reads, Does, Writes and Checked by, `AGENTS.md` and each `CONTEXT.md` stay within 80 lines without the picture, the picture matches the folders, every place that `AGENTS.md` and `CONTEXT.md` name exists, `reference/README.md` names everything in that folder, `CLAUDE.md` holds only `@AGENTS.md`, and no password file is in git.
