#!/usr/bin/env python3
"""Move files and folders by a list that a person has approved. Shows first, makes a backup, checks every file, and can undo.

    move.py <folder> <list.csv>            show what would happen, change nothing
    move.py <folder> <list.csv> --apply    back up, move, and check
    move.py <folder> <moves-....csv> --undo    put everything back, by the record that --apply wrote

The list has the columns old, new and why. Paths start at the project folder. Files are never deleted or replaced.
"""
import argparse
import csv
import datetime
import fnmatch
import hashlib
import os
import shutil
import sys
from pathlib import Path

HEAVY = {"node_modules", ".venv", "venv", "__pycache__"}        # can be made again, so not searched and not in the backup
FIXED = [".git", ".github", ".claude", ".gitignore", ".env*", "node_modules", ".venv", "venv", "package*.json", "pyproject.toml", "requirements*.txt", "dockerfile*",
         "docker-compose*", "compose*.y*ml", "makefile", "*.sln", "*.csproj", "agents.md", "claude.md", "gemini.md"]
BIG = 2_000_000     # longer files are not searched for names


def rows(path):
    raw = path.read_bytes()
    text = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig", errors="replace")
    first = (text.splitlines() or [""])[0]
    found = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if not isinstance(v, list)}
             for r in csv.DictReader(text.splitlines(), delimiter=";" if first.count(";") > first.count(",") else ",")]
    if not found or not {"old", "new"} <= set(found[0]):
        sys.exit("The list needs a first line with the columns old, new and why, and at least one line below it.")
    return [(clean(r["old"]), clean(r["new"]), r.get("why", "")) for r in found if r["old"] or r["new"]]


def clean(name):
    return name.replace("\\", "/").rstrip("/").removeprefix("./")


def walk(root):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in HEAVY and not os.path.islink(os.path.join(folder, d)))
        for f in sorted(files):
            p = Path(folder, f)
            if not p.is_symlink():
                yield p


def prints(path):
    """A fingerprint of every file under a path, by its place in it."""
    def one(p):
        h = hashlib.sha256()
        with open(p, "rb") as f:
            while part := f.read(1 << 20):
                h.update(part)
        return h.hexdigest()
    if path.is_file():
        return {"": one(path)}
    return {p.relative_to(path).as_posix(): one(p) for folder, _, files in os.walk(path) for p in (Path(folder, f) for f in files) if p.is_file()}


def problems(root, moves, undo=False):
    bad, olds, news = [], [o for o, _, _ in moves], {}
    for old, new, _ in moves:
        def say(text):
            bad.append(f"{old or '(empty)'} to {new or '(empty)'}: {text}")
        if not old or not new or any(Path(x).is_absolute() or ":" in x or ".." in x.split("/") for x in (old, new)):
            say("both places must be inside the project")
            continue
        a, b = root / old, root / new
        if not a.exists() and not a.is_symlink():
            say("the old place does not exist")
            continue
        if a.is_symlink() or any(p != root and root in p.parents and p.is_symlink() for p in list(a.parents) + list(b.parents)):
            say("this goes through a link to another place, so it is not moved")
        if not undo and any(fnmatch.fnmatch(part.lower(), f) for part in old.split("/") for f in FIXED):
            say("tools expect this in its place")
        if b.exists() and not (old.lower() == new.lower() and a.samefile(b)):
            say("something is already at the new place")
        if any(p != root and root in p.parents and p.exists() and not p.is_dir() for p in b.parents):
            say("a file stands where a folder is needed")
        if new.lower().startswith(old.lower() + "/"):
            say("a folder cannot go into itself")
        if new.lower() in news:
            say(f"{news[new.lower()]} goes to the same place")
        news[new.lower()] = old
        if olds.count(old) > 1 or any(old.startswith(o + "/") for o in olds if o != old):
            say("it is in the list twice, by itself or inside a folder")
    return bad


def mentions(root, moves, skip):
    """Text files that name something that moves. Whole path first, then the bare name."""
    for p in walk(root):
        if ".git" in p.parts or p in skip or p.stat().st_size > BIG:
            continue
        raw = p.read_bytes()
        if b"\0" in raw[:4096] and raw[:2] not in (b"\xff\xfe", b"\xfe\xff"):
            continue
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8", errors="replace").replace("\\", "/").lower()
        for old, _, _ in moves:
            name = old.split("/")[-1].lower()
            if old.lower() in text or name in text:
                yield p.relative_to(root).as_posix(), old, "path" if old.lower() in text else "name only"


def backup(root, stamp):
    to = root.parent / f"{root.name}-backup-{stamp}"
    size = sum(p.stat().st_size for p in walk(root))
    if shutil.disk_usage(root.parent).free < size * 1.2 + 50_000_000:
        sys.exit(f"Not enough free space for a backup of {size // 1_000_000:,} MB. Nothing was moved.")
    shutil.copytree(root, to, symlinks=True, ignore=shutil.ignore_patterns(*HEAVY))
    a, b = sum(1 for _ in walk(root)), sum(1 for _ in walk(to))
    if a != b:
        sys.exit(f"The backup has {b} files and the project {a}. Nothing was moved.")
    return to, a


def shift(root, moves):
    """Move all or nothing. Returns the number of files that were compared."""
    done, count = [], 0
    try:
        for old, new, _ in moves:
            a, b = root / old, root / new
            before = prints(a)
            b.parent.mkdir(parents=True, exist_ok=True)
            os.rename(a, b)
            done.append((a, b))
            if prints(b) != before:
                raise OSError(f"{new} differs from what was moved")
            count += len(before)
    except OSError as e:
        for a, b in reversed(done):
            a.parent.mkdir(parents=True, exist_ok=True)
            os.rename(b, a)
        sys.exit(f"Stopped, and everything is back in its old place. Reason: {e}. A file may be open in another program.")
    return count


def main():
    for out in (sys.stdout, sys.stderr):
        if hasattr(out, "reconfigure"):
            out.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder")
    p.add_argument("list")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--undo", action="store_true")
    args = p.parse_args()
    root, plan = Path(args.folder).expanduser().resolve(), Path(args.list).expanduser().resolve()
    if not root.is_dir() or not plan.is_file():
        sys.exit(f"There is no {'folder ' + str(root) if not root.is_dir() else 'list ' + str(plan)}")
    if root in (Path.home().resolve(), Path(root.anchor)):
        sys.exit("Choose a project folder, not the home folder or the whole disk.")
    moves = rows(plan)
    if args.undo:
        moves = [(new, old, why) for old, new, why in reversed(moves)]
    bad = problems(root, moves, args.undo)
    if bad:
        print("\n".join("Problem: " + b for b in bad))
        sys.exit("Nothing was moved. Correct the list first.")
    if args.undo:
        print(f"Put back: {len(moves)} entries, {shift(root, moves)} files compared. Texts that were changed after the move are not put back: they are in the backup.")
        return
    for old, new, why in moves:
        print(f"{old}  ->  {new}" + (f"   ({why})" if why else ""))
    found = list(mentions(root, moves, {plan}))
    print(f"\nPlaces that name something in this list: {len(found) or 'none found'}")
    for where, old, how in found[:200]:
        print(f"  {where}: {old} ({how})")
    if len(found) > 200:
        print(f"  and {len(found) - 200} more")
    print("Not searched: Word, Excel and PDF files, very large files, and anything outside this folder.")
    if not args.apply:
        print("\nNothing was changed.")
        return
    now = stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    again = 1
    while (root.parent / f"{root.name}-backup-{stamp}").exists() or (root / "decisions" / f"moves-{stamp}.csv").exists():
        again += 1
        stamp = f"{now}-{again}"
    to, files = backup(root, stamp)
    print(f"\nBackup: {to} ({files} files, without {', '.join(sorted(HEAVY))})")
    count = shift(root, moves)
    record = root / "decisions" / f"moves-{stamp}.csv"
    record.parent.mkdir(exist_ok=True)
    with open(record, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([("old", "new", "why"), *moves])
    print(f"Moved: {len(moves)} entries, {count} files compared and the same.\nRecord, also for undo: {record.relative_to(root).as_posix()}\nNow correct the places named above.")


if __name__ == "__main__":
    main()
