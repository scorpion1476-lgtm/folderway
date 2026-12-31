<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="media/folderway-dark.svg">
    <img src="media/folderway-light.svg" alt="Folderway" width="460">
  </picture>
</p>

<h3 align="center">A clear way through your folders, for you and your AI.</h3>

<p align="center">
  <a href="https://github.com/scorpion1476-lgtm/folderway/actions/workflows/test.yml"><img src="https://github.com/scorpion1476-lgtm/folderway/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="media/licence.svg" alt="Licence: MIT"></a>
</p>

<p align="center">
  <a href="https://github.com/scorpion1476-lgtm/folderway/releases/latest/download/folderway-film.mp4"><img src="media/preview.webp" alt="Preview of the film: an AI searches file after file, then follows a map straight to the right files" width="100%"></a><br>
  <a href="https://github.com/scorpion1476-lgtm/folderway/releases/latest/download/folderway-film.mp4">Watch the film with sound (80 seconds)</a>
</p>

Every new session, your AI starts with an empty head. It opens file after file to find its way, and every file costs tokens. Folderway gives it a map and a memory, as plain files inside your project. The AI reads one short map, finds where a task belongs, and opens only the files it needs.

It is a skill for Claude Code, Codex and other AI tools that read `SKILL.md`. It makes plain folders and text files. There is no database, no extra notes app, no plugin, no server and no account. Nothing to pay either.

[Download the skill](https://github.com/scorpion1476-lgtm/folderway/releases/latest/download/folderway.zip) · [Ready-made prompts](prompts)

## What you get

- **One map.** `AGENTS.md` says what the project is and where things are, with a picture of the folders. The AI sees that a file is two folders down and goes there, without searching. The picture is drawn from the real folders, and the checker tells you when it is old. `CLAUDE.md` and `GEMINI.md` only point to it.
- **A second brain.** Facts, decisions, rules and results are written down, each in its own place, and the next session starts from them. Choose the memory, and the AI also looks in the original text when a note lacks a detail, before it says that something is not known.
- **Fewer tokens.** Each task names what to read and what to leave out. One command estimates how much each task reads in your own project.
- **One AI for all the steps.** It follows numbered folders, and a person or a new session checks each result. No new agent for every step.
- **Any AI.** Claude, ChatGPT, Gemini and others can read the same plain files.
- **Only the parts you need.** Steps, areas of work, records, knowledge, a memory, a brand library, a map of teams, a map of code. Pick one or several.
- **Nothing overwritten.** In a project that already exists, the set-up only adds what is missing.
- **Safe rearranging.** You see every planned move first. After your yes it makes a backup, moves everything or nothing, compares every file, and can undo the moves.
- **A checker.** It finds dead links, places on the map that are not there, folders that nobody explained, code that is missing on the code map, notes that grew too long, open questions and password files in git.
- **A page for everybody.** One command writes a page that shows how far the work is. It opens in any browser.

```text
Client Proposals/
  AGENTS.md         the map: what this is and where things are
  CONTEXT.md        which task goes where, and what to read for it
  stages/
    01-brief/       each step has its own instructions and results
    02-draft/
    03-review/
  records/          one folder for each client
  memory/           what earlier sessions learned
  brand/            logos, pictures, how things look
  shared/           rules that hold for every task
  decisions/        what was decided, when and why
  tools/check.py    checks it all
```

## How many tokens does it save?

It depends on your project. A published test of the method that Folderway follows compared two ways to answer a question about roughly 48 earlier conversations ([The Cost of Remembering](https://github.com/RinDig/cost-of-remembering), 2026, 39 questions):

| For each question | Whole history in the prompt | Folders |
|---|---|---|
| Tokens read | 184,186 | 5,314 (97% fewer) |
| Cost | $0.37 | $0.018 (95% less) |
| Right answers | 34 of 39 | 29 of 39 |

Filing the conversations cost about $2.46 once. By the authors' calculation, that is won back after about seven questions. Folders gave fewer right answers. The authors say that a test of this size cannot tell whether that difference is real or chance. In the wrong answers that we looked at, a detail had often been left out of the notes. So Folderway's memory keeps exact figures and the originals. That addition has not been measured yet.

See your own numbers: `python3 tools/check.py --tokens`

## Install

1. Download [folderway.zip](https://github.com/scorpion1476-lgtm/folderway/releases/latest/download/folderway.zip).
2. Unpack it, so that `SKILL.md` sits directly in the `folderway` folder:

| Tool | Put the `folderway` folder in |
|---|---|
| Claude Code on Windows | `C:\Users\you\.claude\skills\` |
| Claude Code on Mac or Linux | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` |
| Claude app | Do not unpack it. Add the zip as a skill in the settings, where your plan allows it |
| Another AI that can work in your folders | Anywhere. Tell it to read `SKILL.md` and follow it |

3. Start a new session.

Rather not do it by hand? Paste [this prompt](prompts/1-install.md) and let the AI install it.

## Use

Say it in your own words, or start from a prompt:

| You want to | Prompt |
|---|---|
| Start a new project | [2-new-project.md](prompts/2-new-project.md) |
| Add the structure to a project that is already running | [3-running-project.md](prompts/3-running-project.md) |
| Rearrange an old, messy project | [4-rearrange.md](prompts/4-rearrange.md) |
| Test the map with a fresh session | [5-fresh-test.md](prompts/5-fresh-test.md) |

Try rearranging on a copy of your project first.

### Without an AI

The scripts also run by themselves. They need Python 3.10 or newer and nothing else. On Windows, use `py` in place of `python3`.

```bash
# see what would be added, and change nothing
python3 folderway/scripts/setup.py "My Project" --stages "brief,draft,review" --kind records,memory --dry-run

# inside the project: check it, show the state, write the page, estimate the tokens
python3 tools/check.py
python3 tools/check.py --status
python3 tools/check.py --page
python3 tools/check.py --tokens

# after a folder was added, moved or renamed: draw the map again
python3 tools/check.py --index

# put the folder picture into an AGENTS.md that you already had
python3 tools/check.py --layout

# show what a list with the columns old,new,why would move. Add --apply to do it
python3 folderway/scripts/move.py "My Project" list.csv

# put it back, with the record that --apply wrote in decisions/
python3 folderway/scripts/move.py "My Project" "My Project/decisions/moves-20261228-181137.csv" --undo
```

## Tested

The tests run on Windows, Mac and Linux whenever the skill, its prompts or its tests change: [see the results](https://github.com/scorpion1476-lgtm/folderway/actions). They cover the scripts. How well an AI follows the instructions depends on the AI. So far it was tried with Claude Code on a Mac.

## Good to know

- An ordinary chat window cannot see your folders. Attach `AGENTS.md`, `CONTEXT.md` and the files that the task names.
- The backup is made on the same disk. It leaves out folders that can be made again, such as `node_modules`.
- Undo puts the files back. Texts that were corrected after the move come from the backup.
- It does not search Word, Excel or PDF files for links to moved files.
- The memory is only as good as what is written into it. Ask the AI to file what matters before you close a session.
- That less reading gives better results is likely, but not proven. The [paper behind the method](https://arxiv.org/abs/2603.16021) says that no controlled comparison has been made, and that it was tried with one family of models.
- `--status` says when an input changed after a result was made. It goes by the time of the files, so after a copy or a download it can be mistaken.
- It is not made for many people changing the same file at the same moment.

## Credit

Folderway follows the [Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) by Jake Van Clief and David McDermott, and the open templates of [icm-architect](https://github.com/RinDig/icm-architect). That project also builds and restructures workspaces, and is worth a look. The fresh check of a result and the place for proposed rules follow ideas in [agentless](https://github.com/RinDig/agentless). The folder picture in the map follows advice that Jake Van Clief gives in [a video about design systems](https://www.youtube.com/watch?v=pdoSAWWCDO8). His videos on [the ICM Architect](https://www.youtube.com/watch?v=WvBtBy011Ww) and on [work in one folder](https://www.youtube.com/watch?v=KLRIjQHptxo) shaped the questions in `CONTEXT.md` and the rule that folders point one way. Folderway is separate from these projects and not connected to their authors.

The film was made on one Mac. The voice (Qwen3-TTS) and the music (ACE-Step) come from open models. The pictures are animated graphics.

## Licence

MIT, © 2026 Bharat Kumar. See [LICENSE](LICENSE). The notice for the templates it follows is in [LICENSE-ICM.txt](LICENSE-ICM.txt). Keep both with every copy.
