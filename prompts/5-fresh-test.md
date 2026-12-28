# Test it with a fresh session

The best test of the map: an AI that knows nothing about your project. Open a new session in the project folder, replace the words in square brackets, then paste this:

```text
You are new here. Start from AGENTS.md and use only what the files in this folder tell you.

The task: [one real task, such as: write the reminder for the client Acme]

1. Before you start, tell me which files you opened, in order, and why.
2. List everything that the files do not tell you and that you had to guess or would have to ask.
3. If something is missing or does not add up, say what it is and stop. Do not guess.
4. Otherwise do the task, and save the result where the files say it belongs.
5. Change no other file.
```

Each question it asks is a line that your map is missing. Add the answer to the file where it belongs, and test again. When it asks nothing and opens only the files it needs, the map is good.
