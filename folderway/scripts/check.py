#!/usr/bin/env python3
"""Check the structure of this project, show how far the work is, or build the lists of records and notes.

    python tools/check.py            check the structure
    python tools/check.py --status   show the state of steps, areas and records
    python tools/check.py --index    build again: every _index.md, the folder picture in AGENTS.md, the file lists of the code map
    python tools/check.py --layout   put the folder picture into an AGENTS.md that has none
    python tools/check.py --page     write overview.html, a page that anybody can open
    python tools/check.py --tokens   estimate how much each task reads, against the whole project
"""
import argparse
import ast
import datetime
import fnmatch
import html
import json
import re
import subprocess
import sys
import textwrap
import urllib.parse
from pathlib import Path

NEEDED = ["AGENTS.md", "CLAUDE.md", "CONTEXT.md", "prompts", "reports", "shared", "templates", "decisions/log.md", "reference", ".gitignore", ".claude/settings.json"]
SKIP = {"node_modules", "archive", "templates", "raw", "reference", "dist", "build", "vendor", "venv", "__pycache__"}
SHELVES = {"records": "*/CONTEXT.md", "knowledge": "*/*.md", "memory": "*.md", "teams": "**/*.md", "docs/map": "*/*.md"}
STATES = ("new", "active", "waiting", "closed")
SECRET = re.compile(r"(^|/)(\.env(\.(?!example$).+)?|.+\.(pem|key))$")
LINK = re.compile(r"\[[^\]]*\]\((<[^>]+>|[^)\s]+)\)")
PARTS = ("Reads", "Does", "Writes", "Checked by")
BUILT = "Built by `python tools/check.py --index`"
TEXT = set(".md .txt .csv .tsv .json .yaml .yml .toml .ini .xml .html .css .js .jsx .ts .tsx .py .java .cs .go .rs .rb .php .c .h .cpp .swift .kt .sql .sh .ps1 .tex".split())
NOISE = SKIP - {"archive", "templates", "raw", "reference"}
CODE = set(".py .js .jsx .ts .tsx .vue .svelte .java .cs .go .rs .rb .php .c .h .cpp .swift .kt .sql .sh .ps1 .css".split())
LIMIT = 8000        # tokens that one step may load, at about four letters each
NOTE = 3000         # tokens that one note in memory/ or one card of the code map may have
LINES = 60          # lines that the folder picture may have
FEW = 14            # a folder with more folders inside than this has their names side by side
MANY = 40           # and with more than this, only their number
TOP = re.compile(r"<!-- layout: built by tools/check\.py --index(?:, without ([^>]*?))? -->\n")
TOP_NEW, TOP_END = "<!-- layout: built by tools/check.py --index -->\n", "<!-- end of layout -->"
FILES, FILES_END = "<!-- files: built by tools/check.py --index -->\n", "<!-- end of files -->"
PASSING = NOISE | {"test-results", "coverage", "target", "obj"}         # made by programs, so never in the picture
OWN = {"output/", "work/", "raw/", "references/", "essentials/", "notes.md"}        # said of many folders, so not one place that can be looked up


def read(path):
    """The text of a file, however Windows or another editor saved it."""
    raw = path.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", errors="replace").replace("\r\n", "\n")
    return raw.decode("utf-8-sig", errors="replace").replace("\r\n", "\n")


def notes(root):
    todo = [root]
    while todo:
        folder = todo.pop()
        for p in sorted(folder.iterdir()):
            if p.is_symlink() or p.name.startswith("."):
                continue
            if p.is_dir():
                if p.name not in SKIP:
                    todo.append(p)
            elif p.suffix.lower() == ".md":
                yield p


def labels(body):
    m = re.match(r"---\n(.*?)\n---\n", body, re.S)
    return dict(re.findall(r"^([\w-]+):[ \t]*(.*?)[ \t]*$", m.group(1), re.M)) if m else {}


def section(body, name):
    m = re.search(rf"^## {re.escape(name)}[ \t]*\n(.*?)(?=^## |\Z)", body, re.M | re.S)
    return m.group(1) if m else ""


def results(folder):
    return sorted(p.name for p in folder.iterdir() if p.is_file() and not p.name.startswith(".") and p.name != "check.md") if folder.is_dir() else []


def working(root):
    if (root / "brand/CONTEXT.md").exists():
        yield "brand", root / "brand"
    for group in ("stages", "areas"):
        if (root / group).is_dir():
            for p in sorted((root / group).iterdir()):
                if p.is_dir() and not p.name.startswith((".", "_")):
                    yield group, p


def ours(root, shelf):
    """True for a folder made by this skill, so that a project's own folder of the same name is left alone."""
    card = root / shelf / "README.md"
    return card.exists() and "check.py --index" in read(card)


def index(root):
    """One line for each record or note, built from the first lines of the file."""
    for shelf, pattern in SHELVES.items():
        base = root / shelf
        if not ours(root, shelf):
            continue
        rows = []
        for p in sorted(base.glob(pattern)):
            where = p.relative_to(base)
            if p.name in ("_index.md", "README.md", "effects.md") or "raw" in where.parts:
                continue
            body = read(p)
            info, title = labels(body), re.search(r"^# (.+)$", body, re.M)
            cells = [f"[{(title.group(1) if title else p.stem).replace('|', '/')}]({urllib.parse.quote(where.as_posix())})",
                     info.get("type", ""), info.get("status", ""), info.get("about", "")]
            rows.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
        body = f"# List\n\n{BUILT}. Do not edit it by hand.\n\n| Name | Type | Status | About |\n|---|---|---|---|\n" + "".join(r + "\n" for r in rows)
        out = base / "_index.md"
        if out.is_symlink() or (out.exists() and BUILT not in read(out)):
            print(f"Left alone: {shelf}/_index.md was not built by this tool")
            continue
        if not out.exists() or read(out) != body:
            with open(out, "w", encoding="utf-8", newline="\n") as f:
                f.write(body)
    if ours(root, "docs/map"):
        for card, body in cards(root)[0].items():
            write(card, body)
    fresh = drawn(root)
    if fresh is not None:
        write(root / "AGENTS.md", fresh)


def says(folder, known=None):
    """What a folder says about itself: the first sentence of its README.md or CONTEXT.md, or the line of its card in the code map."""
    for name in ("README.md", "CONTEXT.md"):
        card = folder / name
        if card.is_file():
            body = re.sub(r"\A---\n.*?\n---\n", "", read(card), flags=re.S)
            body = re.sub(r"^```.*?^```$", "", body, flags=re.S | re.M)
            for line in body.split("\n"):
                line = line.strip()
                if line and line[0] not in "#|<!-`[*>=" and not line.startswith("One job:"):
                    first = re.split(r"(?<=[.!?:])\s", line)[0].rstrip(".:")
                    return first if len(first) <= 90 else first[:87].rsplit(" ", 1)[0] + " ..."
    return (known or {}).get(folder, "")


def picture(root, without=()):
    """The folders as a tree, widest level first, so that a reader goes to the right place without searching."""
    def inside(folder):
        try:
            return sorted((p for p in folder.iterdir() if p.is_dir() and not p.is_symlink() and not p.name.startswith((".", "_")) and p.name not in PASSING
                           and p.relative_to(root).as_posix() not in without), key=lambda p: p.name.lower())
        except OSError:
            return []
    known = {}
    for card in sorted((root / "docs/map").glob("*/*.md")):
        words = labels(read(card))
        places = [x.strip().strip("`").rstrip("/") for x in words.get("covers", "").split(",") if x.strip()]
        if places and words.get("about"):       # the first place is the one that the card is about
            known.setdefault(root / places[0], words["about"])
    tree, todo, count, crowded = {}, [root], 0, set()
    while todo:
        folder = todo.pop(0)
        below = inside(folder)
        if not below:
            continue
        if folder != root and (len(below) > FEW or count + len(below) > LINES):
            tree[folder] = [p.name for p in below]
            crowded.add(folder)
            continue
        tree[folder], count = below, count + len(below)
        todo += below
    out = []

    def side_by_side(names, depth):
        """The names of very many folders, on a few lines."""
        if len(names) > MANY:
            return ["  " * depth + f"{len(names)} folders"]
        return textwrap.wrap(", ".join(names), 110, initial_indent="  " * depth, subsequent_indent="  " * depth, break_long_words=False, break_on_hyphens=False)

    def draw(folder, depth):
        for p in tree.get(folder) or []:
            name, what = "  " * depth + p.name + "/", says(p, known)
            out.append(f"{name:<34}{what}" if what else name)
            if p in crowded:
                out.extend(side_by_side(tree[p], depth + 1))
            else:
                draw(p, depth + 1)
    draw(root, 0)
    return "```text\n" + "\n".join(out) + "\n```\n"


def drawn(root):
    """AGENTS.md with a fresh folder picture, or None when it holds no place for one."""
    start = root / "AGENTS.md"
    body = read(start) if start.exists() else ""
    m = TOP.search(body)
    if not m or TOP_END not in body[m.end():]:
        return None
    without = [x.strip().strip("/") for x in (m.group(1) or "").split(",") if x.strip()]
    end = body.index(TOP_END, m.end())
    return body[:m.end()] + picture(root, without) + body[end:]


def write(path, body):
    if read(path) != body:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)


def layout(root):
    """Put the folder picture into an AGENTS.md that has none. Everything else in the file stays as it is."""
    start = root / "AGENTS.md"
    if not start.exists():
        print("There is no AGENTS.md")
        return 1
    if drawn(root) is None:
        body = read(start).rstrip("\n")
        block = f"## Layout\n{TOP_NEW}{TOP_END}\n"
        m = re.search(r"^## ", body, re.M)
        write(start, body[:m.start()] + block + "\n" + body[m.start():] + "\n" if m else f"{body}\n\n{block}")
    write(start, drawn(root))
    print("AGENTS.md shows the folders.")
    return 0


def about(path):
    """The first line that a code file says about itself."""
    text, line = read(path), ""
    if path.suffix == ".py":
        try:
            doc = (ast.get_docstring(ast.parse(text)) or "").strip().split("\n")
            line = doc[0] if doc[0].endswith((".", ":", "?")) or len(doc) < 2 else f"{doc[0]} {doc[1].strip()}"
        except (SyntaxError, ValueError):
            pass
    else:
        m = re.search(r"^\s*(?:///?|--|/\*+|#(?!!)|<!--)\s*(.+?)\s*(?:\*/|-->)?$", "\n".join(text.split("\n")[:5]), re.M)
        line = m.group(1) if m else ""
    return line.replace("|", "/").replace("\u2014", "-").replace("\u2013", "-").strip() or "Says nothing about itself yet"


def code(root):
    """Every code file of the project, without what git ignores."""
    try:
        r = subprocess.run(["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"], capture_output=True, encoding="utf-8", errors="replace")
        found = [root / f for f in r.stdout.split("\0") if f] if r.returncode == 0 else list(everything(root))
    except OSError:
        found = list(everything(root))
    names = (p.relative_to(root) for p in found if p.suffix.lower() in CODE and p.is_file() and not p.is_symlink() and p.name != "__init__.py")
    return sorted({n.as_posix() for n in names if not n.parts[0].startswith(".") and n.as_posix() not in ("tools/check.py", "tools/map.py") and not PASSING & set(n.parts)})


def cards(root):
    """The code map: ({card: its new text}, code files that are on no card). A card names its places after "covers:"."""
    base, new, seen = root / "docs/map", {}, set()
    places = {}
    for card in sorted(base.glob("*/*.md")):
        given = [x.strip().strip("`").rstrip("/") for x in labels(read(card)).get("covers", "").split(",")]
        if any(given):
            places[card] = [x for x in given if x]
    if not places:
        return {}, []
    files = code(root)
    for card, given in places.items():
        def close(f):       # the longest place that holds this file, so that a card for a subfolder takes it from the card above
            return max((len(g) for g in given if f == g or f.startswith(g + "/") or ("*" in g and fnmatch.fnmatch(f, g))), default=-1)
        mine = [f for f in files if close(f) >= 0 and close(f) >= max((len(g) for other, gs in places.items() if other != card for g in gs
                                                                       if f == g or f.startswith(g + "/") or ("*" in g and fnmatch.fnmatch(f, g))), default=-1)]
        seen.update(mine)
        rows = "".join(f"| `{f}` | {about(root / f)} |\n" for f in mine)
        block = f"{FILES}| File | What it does |\n|---|---|\n{rows}{FILES_END}"
        body = read(card)
        if FILES in body and FILES_END in body:
            new[card] = body[:body.index(FILES)] + block + body[body.index(FILES_END) + len(FILES_END):]
        else:
            new[card] = body.rstrip("\n") + f"\n\n## Files\n{block}\n"
    return new, [f for f in files if f not in seen]


def state(p):
    """What the files say about one step: (state, results)."""
    done, verdict = results(p / "output"), p / "output" / "check.md"
    first = (read(verdict).strip().splitlines() or [""])[0].strip() if verdict.exists() else ""
    if first.lower().startswith("fail"):
        return "stopped, " + first, done
    return ("checked" if done and first.lower() == "pass" else "has a result" if done else "open"), done


def later(step):
    """The inputs of a step that changed after its result was written. The clock of the files is a hint, not proof."""
    made = [(step / "output" / n).stat().st_mtime for n in results(step / "output")]
    if not made:
        return []
    out = []
    for target in re.findall(r"`([^`\s]+)`", section(read(step / "CONTEXT.md"), "Reads")):
        f = step / target
        files = [f / n for n in results(f)] if f.is_dir() else [f] if f.is_file() else []
        if any(p.stat().st_mtime > max(made) + 2 for p in files):
            out.append(target.replace("../", ""))
    return out


def overview(root):
    """The state of the work as short tables: (title, rows)."""
    steps = [(p, *state(p)) for g, p in working(root) if g == "stages"]
    areas = [(p, results(p / "work")) for g, p in working(root) if g == "areas"]
    out = []
    if steps:
        out.append(("Steps", [(p.name, s, ", ".join(d) + (f". May be out of date: {', '.join(old)} changed later" if (old := later(p)) else "")) for p, s, d in steps]))
    if areas:
        out.append(("Areas", [(p.name, f"{len(d)} files", ", ".join(d[-3:])) for p, d in areas]))
    if ours(root, "records"):
        cards = [(p.parent.name, labels(read(p))) for p in sorted((root / "records").glob("*/CONTEXT.md"))]
        out.append(("Records", [(n, c.get("status", ""), c.get("about", "")) for n, c in cards]))
    if (root / "prompts").is_dir():
        asked = sorted(p.name for p in (root / "prompts").glob("[0-9]*.md") if not re.match(r"\d+[a-z]?-review-", p.name))      # a correction belongs to its task
        out.append(("Tasks", [(n, "has a report" if (root / "reports" / n).exists() else "no report yet", "") for n in asked]))
    return out


def status(root):
    for title, rows in overview(root):
        if title == "Records":
            found = [r[1] for r in rows]
            print("Records: " + (", ".join(f"{found.count(s)} {s}" for s in STATES if s in found) or "none yet"))
        elif title == "Tasks":
            left = [r[0] for r in rows if r[1] != "has a report"]
            print(f"Tasks: {len(rows)}, with a report: {len(rows) - len(left)}" + (f". Without: {', '.join(left)}" if left else ""))
        else:
            for name, now, more in rows:
                print(f"{name:<28} {now}{': ' + more if more else ''}")
    return 0


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<!-- Built by tools/check.py --page -->
<title>{name}</title><style>
body{{margin:0;background:#f6f6f4;color:#111;font:16px/1.5 system-ui,sans-serif}}main{{max-width:900px;margin:auto;padding:32px 20px}}
h1{{font-size:28px;margin:0}}h2{{font-size:18px;margin:0 0 8px}}p{{margin:4px 0 24px;color:#555}}
section{{background:#fff;border:1px solid #e3e3e0;border-radius:12px;padding:20px;margin:0 0 16px;overflow-x:auto}}
table{{width:100%;border-collapse:collapse}}td{{padding:8px 12px 8px 0;border-top:1px solid #ededea;vertical-align:top}}td:nth-child(2){{white-space:nowrap}}
</style></head><body><main><h1>{name}</h1><p>State of the work on {day}. The files are the truth, and this page is only a picture of them.</p>
{body}</main></body></html>
"""


def page(root):
    title = re.search(r"^# (.+)$", read(root / "AGENTS.md"), re.M) if (root / "AGENTS.md").exists() else None
    body = "".join(f"<section><h2>{html.escape(t)}</h2><table>" + ("".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in rows) or "<tr><td>None yet</td></tr>")
                   + "</table></section>\n" for t, rows in overview(root))
    out = root / "overview.html"
    if out.is_symlink() or (out.exists() and "Built by tools/check.py --page" not in read(out)):
        print("overview.html was there before and was not built by this tool, so it stays as it is")
        return 1
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(PAGE.format(name=html.escape(title.group(1) if title else root.name), day=datetime.date.today().isoformat(), body=body))
    print("Written: overview.html")
    return 0


def tracked(root):
    try:
        r = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, encoding="utf-8", errors="replace")
    except OSError:
        return None
    return r.stdout.split("\0") if r.returncode == 0 else None


def broken(root, p, body):
    """Links and paths under Reads that lead nowhere."""
    plain = re.sub(r"^```.*?^```", "", body, flags=re.M | re.S)
    for target in LINK.findall(re.sub(r"`[^`\n]*`", "", plain)):
        target = urllib.parse.unquote(target.strip("<>").split("#")[0])
        if target and not re.match(r"[a-zA-Z][\w+.-]*:", target) and not (p.parent / target).exists():
            yield target
    for target in re.findall(r"`([^`\s]+/[^`\s]*|[^`\s]+\.md)`", section(plain, "Reads")):
        if not ((p.parent / target).exists() or (root / target).exists()):
            yield target


def astray(root, body):
    """Places that the map names and that are not there. What a line says of a folder is looked for in the folders of that line too."""
    for line in body.split("\n"):
        said = [t for t in re.findall(r"`([^`\s]+)`", line) if not re.search(r"[*<>{}$|:\\]|\.\.\.", t) and not t.startswith(("/", "~", "-", "@"))]
        said = [t for t in said if ("/" in t or t.endswith(".md")) and t not in OWN and not re.search(r"\d{4}-\d\d|^0*\d+-", t)]
        near = [root] + [b for t in said for b in (root / t, (root / t).parent) if b.is_dir()]
        for t in said:
            if not any((b / t).exists() for b in near) and not any(next(b.glob(f"*/{t}"), None) for b in near[1:]):
                yield t


def finished(root):
    """Extra working folders of git whose work is in the main folder already."""
    def git(*a):
        return subprocess.run(["git", "-C", str(root), *a], capture_output=True, encoding="utf-8", errors="replace")
    try:
        r = git("worktree", "list", "--porcelain")
        if r.returncode:
            return
        for block in r.stdout.strip().split("\n\n")[1:]:
            info = dict(x.split(" ", 1) for x in block.split("\n") if " " in x)
            if "HEAD" in info and Path(info.get("worktree", "")).is_dir() and git("merge-base", "--is-ancestor", info["HEAD"], "HEAD").returncode == 0 \
                    and git("rev-parse", "HEAD").stdout.strip() != info["HEAD"]:
                yield Path(info["worktree"])
    except OSError:
        return


def loaded(p, body):
    size = len(body)
    for target in re.findall(r"`([^`\s]+)`", section(body, "Reads")):
        f = p.parent / target
        if f.is_file():
            size += len(read(f))
    return size // 4


def weight(p):
    """About how many tokens one text file is. Other files count as nothing."""
    try:
        return len(read(p)) // 4 if p.suffix.lower() in TEXT and p.stat().st_size < 5_000_000 else 0
    except OSError:
        return 0


def everything(root):
    todo = [root]
    while todo:
        folder = todo.pop()
        try:
            inside = list(folder.iterdir())
        except OSError:
            continue
        for p in inside:
            if p.is_symlink() or p.name.startswith("."):
                continue
            if p.is_dir():
                if p.name not in NOISE:
                    todo.append(p)
            elif weight(p):
                yield p


def tokens(root):
    """What each kind of task reads, against reading every text file of the project."""
    found = [(p, weight(p)) for p in everything(root)]
    whole = sum(n for _, n in found)
    start = sum(weight(root / n) for n in ("AGENTS.md", "CONTEXT.md") if (root / n).exists())
    rows = []
    for _, p in working(root):
        card = p / "CONTEXT.md"
        if card.exists():
            body = read(card)
            given = [(p / t).resolve() for t in re.findall(r"`([^`\s]+/)`", section(body, "Reads")) if t.endswith("output/")]
            rows.append((p.relative_to(root).as_posix(), loaded(card, body) + sum(weight(f) for d in given if d.is_dir() for f in d.iterdir() if f.is_file())))
    for shelf, one in (("records", "one record"), ("knowledge", "one note"), ("memory", "one note")):
        if ours(root, shelf):
            size = [weight(p) for p in (root / shelf).glob(SHELVES[shelf]) if p.name not in ("_index.md", "README.md")]
            if size:
                rows.append((f"{shelf}, {one}", weight(root / shelf / "_index.md") + max(size)))
    print(f"{'Every text file':<34}{whole:>10,}   in {len(found)} files")
    print(f"{'The map alone':<34}{start:>10,}")
    for name, n in rows:
        n += start
        print(f"{name:<34}{n:>10,}   " + (f"{100 - n * 100 / whole:.0f}% less" if n < whole else "no saving yet: the project is still small"))
    print("\nAn estimate, in tokens of about four letters. Each task includes the map. Word, Excel, PDF files and pictures are not counted,"
          "\nand no AI reads every file for every task, so this shows the most that can be saved, not your bill.")
    return 0


def check(root):
    bad = [f"Missing: {n}" for n in NEEDED if not (root / n).exists()]
    start, claude = root / "AGENTS.md", root / "CLAUDE.md"
    if start.exists() and "CONTEXT.md" not in read(start):
        bad.append("AGENTS.md does not point to CONTEXT.md")
    if start.exists() and claude.exists() and "AGENTS.md" not in read(claude):
        bad.append("CLAUDE.md does not point to AGENTS.md, so Claude never sees the map")
    for p in notes(root):
        name, body = p.relative_to(root).as_posix(), read(p)
        m = TOP.search(body)
        own = body[:m.start()] + body[body.index(TOP_END, m.end()):] if m and TOP_END in body[m.end():] else body       # the folder picture has a limit of its own
        if p.name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "CONTEXT.md") and len(own.splitlines()) > 80:
            bad.append(f"{name} has {len(own.splitlines())} lines. Aim for 80 or fewer, and move content to the folder it belongs to")
        count = body.count("[Fill in:")
        if count:
            bad.append(f"{name}: {count} to fill in or delete")
        bad += [f"{name} points to {t}, which is not there" for t in broken(root, p, body)]
    if start.exists():
        fresh = drawn(root)
        if fresh is None:
            bad.append("AGENTS.md does not show the folders, so each session has to search for them. Run tools/check.py --layout")
        elif fresh != read(start):
            bad.append("AGENTS.md shows old folders. Run tools/check.py --index")
        said = re.sub(r"^## Names[ \t]*\n.*?(?=^## |\Z)", "", read(start), flags=re.M | re.S)
        m = TOP.search(said)
        said = said[:m.start()] + said[said.index(TOP_END, m.end()):] if m and TOP_END in said[m.end():] else said
        routes = read(root / "CONTEXT.md") if (root / "CONTEXT.md").exists() else ""
        for name, text in (("AGENTS.md", said), ("CONTEXT.md", routes)):
            bad += [f"{name} names {t}, which is not there" for t in dict.fromkeys(astray(root, text))]
        for p in sorted(root.iterdir()):
            if p.is_dir() and not p.is_symlink() and not p.name.startswith((".", "_")) and p.name not in PASSING and f"`{p.name}/" not in said + routes and not says(p):
                bad.append(f"{p.name}/ is explained nowhere. Give it a line in AGENTS.md, or a README.md whose first sentence says what it is")
    for shelf in ("reference", "shared"):
        card = root / shelf / "README.md"
        if card.exists():
            listed = read(card)
            bad += [f"{shelf}/{p.name} is not in {shelf}/README.md" for p in sorted((root / shelf).iterdir()) if p.name != "README.md" and not p.name.startswith(".") and p.name not in listed]
    if ours(root, "memory"):
        bad += [f"memory/{p.name} is about {weight(p):,} tokens. Aim for {NOTE:,}: shorten it, and move what is over to archive/" for p in sorted((root / "memory").glob("*.md"))
                if p.name not in ("_index.md", "README.md") and weight(p) > NOTE]
    if ours(root, "docs/map"):
        new, lost = cards(root)
        if not new and any(p.name != "_index.md" for p in (root / "docs/map").glob("*/*.md")):
            bad.append("No card of docs/map says which code it covers, so nobody can see what is missing. Add covers: at the top of the cards")
        old = [c.relative_to(root).as_posix() for c, body in new.items() if body != read(c)]
        if old:
            bad.append(f"The code map is old: {', '.join(old[:5])}{' and more' if len(old) > 5 else ''}. Run tools/check.py --index")
        if lost:
            where = {}
            for f in lost:
                place = "/".join(f.split("/")[:-1][:3]) or "the top folder"
                where[place] = where.get(place, 0) + 1
            most = sorted(where.items(), key=lambda x: -x[1])
            bad.append(f"{len(lost)} code files are on no card of docs/map: " + ", ".join(f"{k} ({n})" for k, n in most[:8]) + (" and more" if len(most) > 8 else "") + ". Add the folder after covers: in a card")
        bad += [f"{c.relative_to(root).as_posix()} is about {len(body) // 4:,} tokens. Aim for {LIMIT:,}: give a part of its files a card of their own" for c, body in new.items() if len(body) // 4 > LIMIT]
    left = [p.relative_to(root).as_posix() if root in p.parents else str(p) for p in finished(root)]
    if left:
        bad.append(f"{len(left)} extra working folders are finished and still there: {', '.join(left[:6])}{' and more' if len(left) > 6 else ''}. Keep their reports, then git worktree remove")
    seen = []
    for group, p in working(root):
        name, card = p.relative_to(root).as_posix(), p / "CONTEXT.md"
        if group == "stages":
            seen.append(p.name[:2])
        if not card.exists():
            bad.append(f"{name} has no CONTEXT.md")
            continue
        body = read(card)
        gone = [h for h in PARTS if not re.search(rf"^## {h}[ \t]*$", body, re.M)]
        if gone:
            bad.append(f"{name}/CONTEXT.md has no part called {', '.join(gone)}")
        if loaded(card, body) > LIMIT:
            bad.append(f"{name} loads about {loaded(card, body):,} tokens. Aim for {LIMIT:,}, by splitting the step or reading less")
    if seen != [f"{i:02d}" for i in range(1, len(seen) + 1)]:
        bad.append(f"The steps are not numbered one after the other: {', '.join(seen)}")
    if ours(root, "records"):
        for p in sorted((root / "records").iterdir()):
            if p.is_dir() and not p.name.startswith((".", "_")):
                card = p / "CONTEXT.md"
                state = labels(read(card)).get("status", "") if card.exists() else None
                if state not in STATES:
                    bad.append(f"records/{p.name}: " + ("no CONTEXT.md" if state is None else f"status is '{state}', and should be one of {', '.join(STATES)}"))
    settings = root / ".claude/settings.json"
    if settings.exists():
        try:
            json.loads(read(settings))
        except ValueError as e:
            bad.append(f".claude/settings.json cannot be read: {e}")
    files = tracked(root)
    for f in files or []:
        if SECRET.search(f):
            bad.append(f"Password or key file is in git: {f}")
        if f.startswith("reference/"):
            bad.append(f"Reference file is in git: {f}")
    if files is None:
        print("Note: this is not a git project, so git was not checked")
    for b in bad[:60]:
        print("To do:", b)
    if len(bad) > 60:
        print(f"and {len(bad) - 60} more")
    print("All good" if not bad else f"{len(bad)} to do")
    return 1 if bad else 0


def main():
    for out in (sys.stdout, sys.stderr):
        if hasattr(out, "reconfigure"):
            out.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", nargs="?", default=str(Path(__file__).resolve().parent.parent))
    p.add_argument("--status", action="store_true")
    p.add_argument("--index", action="store_true")
    p.add_argument("--layout", action="store_true")
    p.add_argument("--page", action="store_true")
    p.add_argument("--tokens", action="store_true")
    args = p.parse_args()
    root = Path(args.folder).resolve()
    if args.index:
        index(root)
        print("Lists built.")
        return 0
    if args.layout:
        return layout(root)
    if args.tokens:
        return tokens(root)
    if args.page:
        return page(root)
    return status(root) if args.status else check(root)


if __name__ == "__main__":
    sys.exit(main())
