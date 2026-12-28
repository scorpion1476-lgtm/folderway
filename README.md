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
  <a href="https://github.com/scorpion1476-lgtm/folderway/releases/latest/download/folderway-film.mp4"><img src="media/preview.webp" alt="Preview of the film: how Folderway works" width="100%"></a><br>
  <a href="https://github.com/scorpion1476-lgtm/folderway/releases/latest/download/folderway-film.mp4">Watch the film with sound (54 seconds)</a>
</p>

Your AI is brilliant, but it does not know your project. So you explain it, again and again. Folderway sets up your project folder so that the AI reads one short map, finds where a task belongs, and opens only the files it needs.

It is a skill for Claude Code and other AI tools that read `SKILL.md`. It makes plain folders and text files. There is no server, no account and nothing to pay.

[Download the skill](https://github.com/scorpion1476-lgtm/folderway/releases/latest/download/folderway.zip) · [Ready-made prompts](prompts)

## What you get

- **One map.** `AGENTS.md` says what the project is and where things are. `CLAUDE.md` and `GEMINI.md` only point to it.
- **Only the parts you need.** Steps, areas of work, records, knowledge, a brand library, a map of teams, a map of code. Pick one or several.
- **Nothing overwritten.** In a project that already exists, the set-up only adds what is missing.
- **Safe rearranging.** You see every planned move first. After your yes it makes a backup, moves everything or nothing, compares every file, and can undo the moves.
- **A checker.** It finds dead links, open questions, missing parts and password files in git.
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
  brand/            logos, pictures, how things look
  shared/           rules that hold for every task
  decisions/        what was decided, when and why
  tools/check.py    checks it all
```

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

Try the last one on a copy of your project first.

### Without an AI

The scripts also run by themselves. They need Python 3.10 or newer and nothing else. On Windows, use `py` in place of `python3`.

```bash
# see what would be added, and change nothing
python3 folderway/scripts/setup.py "My Project" --stages "brief,draft,review" --kind records,brand --dry-run

# inside the project: check it, show the state, write the page
python3 tools/check.py
python3 tools/check.py --status
python3 tools/check.py --page

# move files by a list with the columns old,new,why (add --apply to do it, --undo to put it back)
python3 folderway/scripts/move.py "My Project" list.csv
```

## Tested

The tests run on Windows, Mac and Linux whenever the skill, its prompts or its tests change: [see the results](https://github.com/scorpion1476-lgtm/folderway/actions). They cover the scripts. How well an AI follows the instructions depends on the AI. So far it was tried with Claude Code on a Mac.

## Good to know

- An ordinary chat window cannot see your folders. Attach `AGENTS.md`, `CONTEXT.md` and the files that the task names.
- The backup is made on the same disk. It leaves out folders that can be made again, such as `node_modules`.
- Undo puts the files back. Texts that were corrected after the move come from the backup.
- It does not search Word, Excel or PDF files for links to moved files.
- It is not made for many people changing the same file at the same moment.

## Credit

Folderway follows the [Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) by Jake Van Clief and David McDermott, and the open templates of [icm-architect](https://github.com/RinDig/icm-architect). That project also builds and restructures workspaces, and is worth a look. This one is separate and not connected to its authors.

The film was made on one Mac with open models: pictures with Z-Image, moving shots with LTX-2.5, the voice with Kokoro and the music with ACE-Step.

## Licence

MIT, © 2026 Bharat Kumar. See [LICENSE](LICENSE). The notice for the templates it follows is in [LICENSE-ICM.txt](LICENSE-ICM.txt). Keep both with every copy.
