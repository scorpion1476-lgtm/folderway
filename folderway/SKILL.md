---
name: folderway
description: Set up or tidy a project folder so that Claude, or any other AI, finds the right rules and files for every task. Can also rearrange an existing project, with a preview, a backup and an undo. Covers work in fixed steps, areas of work, records, knowledge collections, a memory that later sessions read, a brand library, a map of an organisation and a map of code, with templates, decisions, reports and a checker. Use when someone asks for Folderway, for a second brain or memory in the project, to read fewer tokens, or to start, set up, organise, restructure or check a project folder.
---

# Folderway

A well-arranged folder tells Claude what to read and when. Each session starts small, nothing has to be explained twice, and a person can open any folder and see how far the work is.

The method is the Interpretable Context Methodology (ICM) by Jake Van Clief and David McDermott, arXiv 2603.16021. This skill was created by Bharat Kumar (`LICENSE.txt`). It follows Van Clief's open templates (`LICENSE-ICM.txt`). Keep both licence files with every copy.

## How it is read: five layers

| Layer | File | Answers |
|---|---|---|
| 0 | `AGENTS.md`, with `CLAUDE.md` and `GEMINI.md` only pointing to it | Where am I, and where is everything? Holds the folder picture. Loaded every time, 80 lines at most without the picture |
| 1 | `CONTEXT.md` | Where does this task go, what is read, what is left out? |
| 2 | `CONTEXT.md` of a step or area | What do I do here, and how is it checked? |
| 3 | `shared/`, `references/` | Which rules hold every time? |
| 4 | `output/`, `work/`, records | What am I working on now? |

Layers 0 to 2 say where things are and how work is done. They hold no results. Layer 3 is the factory and stays. Layer 4 is the product and changes with every run.

## The folder picture

`AGENTS.md` shows the folders as a tree, each with a few words about what is in it. An AI that sees it goes straight to a file two folders down. Without it, the AI opens folder after folder to find its way, in every session again.

- `python3 tools/check.py --index` draws it from the real folders, so it is never written or corrected by hand. The words come from the first sentence of the `README.md` or `CONTEXT.md` in that folder, or from the `about:` line of its card in the code map.
- It shows folders, not files, and stays within 60 lines. When there is no room for a line each, the names inside a folder stand side by side, so that no folder is hidden.
- Folders that a reader never needs are left out in the first line of the picture: `<!-- layout: built by tools/check.py --index, without exchange, logs -->`.
- The check says when the picture is old, when `AGENTS.md` or `CONTEXT.md` names a place that is not there, and when a folder is explained nowhere.

## Choose the kinds

Every project gets the core: rules, routing, `shared/`, `templates/`, `prompts/`, `reports/`, `decisions/`, `reference/`, `setup/`, `archive/`, a checker and safe settings. Add only the kinds that fit, one or several:

| The work is | Add |
|---|---|
| The same steps again and again, with a result each time | `--stages "collect,draft,review"` |
| Different kinds of work side by side, such as writing and production | `--areas "writing,production"` |
| People, clients, projects or meetings that are looked up and updated | `--kind records` |
| Knowledge from talks, papers or research, used for texts and courses | `--kind knowledge` |
| Facts, wishes and figures from earlier sessions that a later one needs, as a second brain | `--kind memory` |
| Logos, pictures and rules for how things look | `--kind brand` |
| How teams work, and where AI could help | `--kind organisation` |
| Software that others will change | `--kind code` |

The best shape is the one the person would use by hand, because they must find things in it too. Use their words for the folders. Three real steps are better than seven imagined ones. A first step that sets the direction deserves its own check by a person, because a mistake there is the cheapest to correct. No empty folder is made for a day that may never come. A long list belongs in one Excel or CSV file, not in many notes. If the whole job fits in one saved prompt, say so and set up nothing.

When the person wants this conversation turned into a structure, read it for the steps that were done, where they stopped to check, and what they corrected. Steps become `stages/`, corrections become lines in `shared/rules.md`, and facts go to `memory/`. Show that list first. Leave out passwords, private paths and the raw text.

## Where it runs

- **Windows:** `py -3`, or `python`. Put every path in double quotes, because folder names often hold spaces.
- **Mac and Linux:** `python3`.
- **Any of these without Python:** do not ask the person to install it. Copy the files from `assets/core/` and from `assets/` for each chosen kind, by the rules in [references/by-hand.md](references/by-hand.md).
- **The Claude app, with a folder of the computer connected:** work in that folder.
- **The Claude app, with no folder connected:** make the structure in the workspace, in a folder with the project's name, and give it as one zip file to unpack. For an existing project, ask the person to attach it, or say that only a new structure can be made.

`python3` below stands for whichever of these works, and `<this skill>` for the folder of this file.

## Set up a project

1. **Listen first.** Read the folder and the conversation, then ask together only what is still missing: what the project is for, what comes back again and again, the steps of one run and where somebody stops to check, what stays the same every time, who else uses it, and whether this structure must stay out of git because clients see the repository. Pauses become steps. "I always check this first" becomes a check. "It must always sound like that" goes to `shared/`.
2. **Show it.** This changes nothing:
   `python3 "<this skill>/scripts/setup.py" "<folder>" --name "<name>" --about "<text>" --kind records --stages "collect,draft,review" --dry-run`
   Use the options that fit. `--private` keeps the structure out of git.
3. **Ask once** if the folder already holds a project: say in plain words what will be added, and wait for a yes. A new or empty folder needs no question when they asked for the set-up.
4. **Run it** without `--dry-run`.
5. **Fill it.** Every open place is marked `[Fill in: ...]`. Fill it from what the person said and what is really in the folder, or delete the line. Never invent a rule, a name or a check. Run a command before writing it down. What only the person can answer is asked in one go, from `setup/questions.md`.
6. **Draw and check it:** `python3 "<folder>/tools/check.py" --index` once the texts are filled in, then the same command without `--index`. Read the folder picture yourself: could a newcomer go straight to the right folder? Then walk it as a newcomer: from `AGENTS.md`, is the right place for a task found with two more files at most? Can the state be told from the files alone? The best proof is a new session that knows nothing: give it one real task and let it list what the files do not say. Each question is a line that is missing.
7. **Report** what was added, what is still open and what was not checked.

## Tidy an existing project

`setup.py` only adds. It never overwrites, moves or deletes, and an existing `AGENTS.md` or `CLAUDE.md` stays as it is. After a yes, `tools/check.py --layout` adds the folder picture to an old `AGENTS.md` and changes nothing else in it.

Look inside the folders, not only at the top. Name what stands in `reference/` and in every other folder with several folders in it. "All good" from the check covers the structure, not whether the texts are true: compare what `AGENTS.md`, `CONTEXT.md` and the notes in `memory/` say with what is really there and with the latest work.

When the person wants the files rearranged as well, follow [references/restructure.md](references/restructure.md): look, show a list of old and new places, and after a yes let `scripts/move.py` do it. It makes a backup, moves all or nothing, compares every file and can undo. Nothing is moved without that yes.

## Daily use

- "Where are we?": `python3 tools/check.py --status`. For people without an AI, `--page` writes `overview.html`.
- "How much does it read?": `python3 tools/check.py --tokens` compares each task with the whole project. It is an estimate, so pass on its last lines as well.
- "Remember this": with `memory/`, follow `memory/README.md`. Without it, the fact goes to its record or note. Never only to the chat.
- A person corrects a result: one line under Proposed in `shared/rules.md`. The person decides whether it becomes a rule. A corrected result is right once. When the same thing is corrected a third time, propose a change to the file that causes it: the rule, the step or the template.
- A result is wrong: go back through the files the step read until the one that caused it is found, and correct it there. Then run only the steps that read it. `--status` says when an input changed after the result was made. It goes by the time of the files, so after a copy or a download it can be mistaken.
- A helper that gets a part of a step gets the same files that the step names under Reads, and no more.
- A folder or code file was added, moved or renamed: `python3 tools/check.py --index`. It also builds the lists of the code map from `covers:` at the top of each card.
- Work goes on in several working folders of git at once: this structure is often kept out of git, so it is not in them. Give each session the full path of `AGENTS.md`, and copy its reports to `reports/` in the main folder before the working folder is removed.
- Sharing with a team: `setup/share.md`.
- New record, note, prompt or report: copy the file from `templates/`. After adding records, notes or memories, run `python3 tools/check.py --index`.
- A step ends at its check. An AI that checks is a new session, not the one that did the work. The next step starts only after it passes, and reads what is in `output/`, also when a person has corrected it.
- A decision gets a line in `decisions/log.md` when it is made.
- A rule that most tasks need belongs in `shared/`. What one task needs goes in its prompt. The same fact in two places: keep one and link to it.
- Rules and templates show how to work. Old results do not, so do not copy their style.
- A skill or a connector is named in the step or area that uses it, not loaded for everything.
- Work that must come out the same every time becomes a script in `tools/`, named in the step.
- Another kind, step or area later: run the script again with it. `AGENTS.md` and `CONTEXT.md` are kept as they are, so add its lines there by hand, from the table in [references/by-hand.md](references/by-hand.md).
- A step that keeps growing is split. A step that nobody ever corrects is joined to the next one. A check that never finds anything becomes a script.
- A collection in `shared/` or `reference/` that grows large gets a `CONTEXT.md` of its own, which says what to read for which question.
- Similar work for something else: copy the finished structure without its results, records and memory, then change the steps. That is often quicker than starting empty.
- Of a long file, a step or a route names the part to read, not only the file.
- Folders point one way. When a step reads `shared/`, nothing in `shared/` points back to that step.
- A rule of this method may be broken on purpose. The reason then stands in one line in the nearest `CONTEXT.md` or in `decisions/log.md`, so that nobody "repairs" it later.

## Where this does not fit

Many people changing the same thing at the same moment, live systems, AIs that answer each other all the time, and steps that branch by themselves need real software. This is for work that goes step by step, comes back, and is checked.

That smaller, sorted reading gives better results rests on research about long texts and on the experience of users. The paper behind the method says that it did not measure this against one big prompt. A later small test read far less, but did not get more right answers. Promise no percentage.
