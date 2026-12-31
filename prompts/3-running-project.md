# A project that is already running

Replace the words in square brackets, then paste this:

```text
Use the folderway skill on my existing project: [full path of the folder]. If you do not have it as a skill, read the file .claude\skills\folderway\SKILL.md in my user folder and follow it.

What the project is for: [one or two sentences]
Do clients or other people see this folder or its repository: [yes or no]

This project is in use, so nothing that works today may change.

1. Look first and change nothing. Tell me what is in the folder, how far the work is, and which parts of the structure fit it. Leave out parts that it does not need.
2. Show me the list of files you would add, and wait for my yes.
3. Then add only what is missing. Do not overwrite, move, rename or delete any of my files. Do not change code, settings or data. Do not start, stop or restart anything, and do not commit or push. The only existing file you may add lines to is .gitignore.
4. Fill in the new files from what is really in the project. Where you do not know something, ask me or leave it marked as open. Do not guess.
5. If I already have a CLAUDE.md or AGENTS.md, leave it as it is and show me the lines you suggest for it. Suggest the picture of the folders as well, and add it only after my yes.
6. Prove that my files are unchanged: compare them before and after. Then run the skill's own check.
7. If some files belong somewhere else, give me a list with the old place, the new place, the reason and what points to them. Move nothing now. That is a separate job.

At the end, tell me what was added, what is still open and what you did not check.
```
