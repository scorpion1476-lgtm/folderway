# Teams

How the organisation works, drawn as small cards that link to each other. One folder for each team:

| File or folder | Holds | Start from |
|---|---|---|
| `team.md` | What comes in, what the team does, what goes out | `templates/team.md` |
| `processes/` | One card for each piece of regular work | `templates/process.md` |
| `data/` | One card for each list, system or file the team depends on | `templates/data.md` |
| `limits.md` | What may not be automated, and why | A short list, one line for each limit |

- Fill the cards together with the people who do the work, and end every session with finished cards.
- A process with high value and high effort (8 or more together) is a candidate for a first trial.
- `patterns/` holds only what was seen in three teams or more.
- `_index.md` is built by `python tools/check.py --index`. Do not edit it by hand.
