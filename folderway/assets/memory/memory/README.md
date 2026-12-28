# Memory

What came up in earlier sessions and a later one needs: facts about people, wishes, figures, dates, and where work stopped. Decisions go to `decisions/log.md`, and a client or project with its own record goes to `records/`.

## Remember something
1. Look in `_index.md` for the note that already covers it, and add it there. Make a new note only for a new subject, as a copy of `templates/memory.md`.
2. Write the fact, not the conversation. Keep names, figures, prices and dates exactly as they were said, with the day and the source. A detail left out here is lost.
3. This also holds for something the AI said that people went on to use, such as a figure or a recommendation.
4. When a fact changes, write the new one first and move the old one to Earlier.
5. When the exact words may matter, keep the original in `raw/` and name it in the note.
6. No passwords or keys. Personal facts only when the work needs them.

## Answer from memory
1. Read `_index.md`, then the one or two notes that fit. Never the whole folder.
2. When two notes disagree, the newest day counts. Say so.
3. When the detail is not in a note, search `raw/` for the name or word, and read only that place. Then put the detail in the note.
4. When it is nowhere, say that it is not known. Never guess.

`_index.md` is built by `python tools/check.py --index`. Do not edit it by hand. `raw/` is kept out of git.
