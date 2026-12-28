# Working on this folder together

The folder is the shared memory. Put it where the team keeps files already, such as OneDrive, SharePoint, Google Drive or a private Git repository. Everybody opens it with their own AI and starts from the same map. A tool that works in the folder, such as Claude Code or Codex, finds the map by itself. A plain chat window does not: attach `AGENTS.md`, `CONTEXT.md` and the files that the task names.

- Set who may read and change it there. A folder with sensitive content gets its own rights, or stays out.
- On a synced drive, keep the folder available offline, so that the AI can open every file.
- Two people do not change the same file at the same time. Take different steps, areas or records. After a conflict copy, compare the two and keep one.
- Changes to `AGENTS.md`, `CONTEXT.md` and `shared/` are agreed first and written in `decisions/log.md`.
- `reference/` is not in git. On a synced drive it is shared like everything else, so look at what is in it before inviting somebody.
- For people without an AI: `python tools/check.py --page` writes `overview.html`, which opens in any browser.
