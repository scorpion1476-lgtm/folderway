# Tidying an existing project

For a person who wants files rearranged, not only new ones added. Nothing is moved before they have seen the list and said yes.

1. **Look, and touch nothing.** List the folders, two or three levels down. For each: what it is, when it was last changed, and what points to it.
2. **Find the shape that is already there.** Most untidy folders hold a real sequence, a set of records or areas of work. Bring it out. Do not press another one on it.
3. **Give every file one role:**

| Role | Goes to |
|---|---|
| Says where things are | `AGENTS.md`, `CONTEXT.md`. An old `CLAUDE.md` becomes one line, `@AGENTS.md`, once its content has a new home |
| Says how a step works | The `CONTEXT.md` of that step or area |
| Rule that stays the same | `shared/` |
| Result of one run | `output/`, `work/` or its record |
| Source from outside | `reference/` or `knowledge/sources/raw/` |
| Old, double or replaced | `archive/`, never the bin |

4. **Find what points to a file before moving it:** links in the project, scripts, build files, settings, shortcuts, scheduled jobs, other projects, and shared links. Nothing in the folder names what is outside, so ask. "Looks unused" is not proof. Code folders that a build expects stay where they are.
5. **Show the list.** Write it as a CSV file with the columns `old,new,why`, outside the project, and run it without `--apply`. This changes nothing, and it names the files that mention something in the list:
   `python3 "<this skill>/scripts/move.py" "<folder>" "<list.csv>"`
   Show the person the list in plain words, with what points to each file and what stays where it is. Also name pairs that differ only in capitals, such as `context.md` and `CONTEXT.md`: on Windows and Mac one would replace the other. Wait for a yes to this list. A list that changes needs a new yes.
6. **Pick the moment.** Other people, open files and running programs can be in the way. Ask whether now is a good time, and do not stop anything yourself.
7. **Move:** the same command with `--apply`. It makes a backup beside the project, moves all or nothing, compares every file, and writes a record in `decisions/`. Start with a small group that nothing else points to. Without Python: back up by hand, copy, compare size and content, and only then remove the old one.
8. **Correct what points to the old places,** from the list that the command printed, and nothing else.
9. **Prove it:** draw the folder picture and the lists again with `python3 tools/check.py --index`, run the project's own tests or open what people use every day, then `python3 tools/check.py`. If something broke, put it back: the same command with the record from `decisions/` and `--undo`. Texts that were changed after the move come from the backup.
10. **Report** what moved, what stayed and why, and where the backup is. The person deletes the backup, not you.
