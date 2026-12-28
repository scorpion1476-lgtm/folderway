# Rearrange the files and folders of an existing project

Replace the words in square brackets, then paste this:

```text
Use the folderway skill to rearrange this project: [full path of the folder]. If you do not have it as a skill, read the file .claude\skills\folderway\SKILL.md in my user folder and follow it, together with references\restructure.md beside it.

What the project is for: [one or two sentences]
What must keep working: [such as the website, the monthly report, links that clients use]

1. Look first and change nothing. Find the order that is already there and build on it. Use our own words for the folders.
2. Give me one list: the old place, the new place and the reason for each file or folder, what points to it, and what stays where it is and why. Files that a program or a build needs stay where they are.
3. Ask me what you cannot see from the folder: shortcuts, shared links, scheduled jobs and other projects that use these files, and whether now is a good time.
4. Wait for my yes to the list. If the list changes, ask again.
5. Then use the skill's move script. It makes a backup, compares every file and can undo. Delete nothing: old or double files go to the archive folder.
6. Correct every place that pointed to an old location, and nothing else.
7. Prove that everything still works: open or test what I named above, and run the skill's own check. If something broke and you cannot correct it at once, put everything back.
8. Do not commit, push, start, stop or restart anything unless I ask.

At the end, tell me what moved, what stayed, where the backup is, how to undo it, and what you did not check.
```
