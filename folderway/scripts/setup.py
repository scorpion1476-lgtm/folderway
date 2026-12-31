#!/usr/bin/env python3
"""Add a clear structure to a project folder. Only adds what is missing: never overwrites, moves or deletes."""
import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
IGNORE = [".env", ".env.*", "!.env.example", "*.pem", "*.key", ".DS_Store", "Thumbs.db", "__pycache__/", "/reference/", ".claude/settings.local.json"]      # a slash in front: only the folder at the top, never one of the same name inside the code
PRIVATE = ["/AGENTS.md", "/CLAUDE.md", "/GEMINI.md", "CONTEXT.md", "/overview.html", "/.claude/", "/prompts/", "/reports/", "/shared/", "/templates/", "/decisions/", "/setup/", "/archive/", "/tools/check.py"]
KINDS = {
    "steps": ("- `stages/`: the steps of the work, in order. Each has its own `CONTEXT.md` and `output/`.",
              "| Start or continue a run | `stages/`, the first step without a checked result | The `CONTEXT.md` of that step and what it names | Other steps |"),
    "areas": ("- `areas/`: one folder for each kind of work. Each has its own `CONTEXT.md` and `work/`.",
              "| {area} | `areas/{slug}/` | Its `CONTEXT.md` and what the task's line names | Other areas |"),
    "records": ("- `records/`: one folder for each person, client, project or meeting, all with the same shape.",
                "| Look up or update a record | `records/_index.md`, then that record | Its `CONTEXT.md`, and `notes.md` when needed | Other records |\n"
                "| Add a record | `templates/record/` | `records/README.md` | Other records |"),
    "knowledge": ("- `knowledge/`: what we know, in small linked notes, with their sources.",
                  "| Answer from what we know | `knowledge/_index.md` | `essentials/`, then the notes that fit | Raw sources, unless a quote is checked |\n"
                  "| Work through a new source | `knowledge/sources/` | `knowledge/README.md` and that source | Other sources |"),
    "memory": ("- `memory/`: what came up in earlier sessions and a later one needs, in short dated notes.",
               "| Remember something for later, or recall it | `memory/_index.md` | `memory/README.md`, then the one or two notes that fit | Other notes, and `raw/` unless a detail is missing |"),
    "organisation": ("- `teams/`: how each team works, its regular work and its data. `patterns/`: what three teams or more have in common.",
                     "| See or describe how a team works | `teams/_index.md` | That team's cards | Other teams |"),
    "brand": ("- `brand/`: logos, pictures, icons, starters, and how our work looks.",
              "| Make something in our look, or find a logo | `brand/` | Its `CONTEXT.md` and what the task's line names | The picture files, until one is chosen |"),
    "code": ("- `docs/map/`: what the main parts of the code are, and what else moves when one changes.",
             "| Change the code | `docs/map/effects.md` | The cards it names, then the code | Cards that are not affected |"),
}
EMPTY = {"knowledge": ["knowledge/essentials", "knowledge/concepts", "knowledge/claims", "knowledge/plans", "knowledge/sources/raw"],
         "memory": ["memory/raw"], "organisation": ["patterns"], "brand": ["brand/logos", "brand/pictures", "brand/icons", "brand/starters"], "code": ["docs/map/things", "docs/map/actions"]}
JUNK = {".DS_Store", "Thumbs.db", "desktop.ini"}        # left behind when somebody opens a folder on a Mac or in Windows


def checker():
    spec = importlib.util.spec_from_file_location("folderway_check", HERE / "check.py")
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module


CHECK = checker()


def text(name):
    return (ASSETS / name).read_text(encoding="utf-8")


def slug(name):
    return re.sub(r"[^\w]+", "-", name.strip().lower(), flags=re.UNICODE).strip("-_")


def names(value, what):
    found = [(x.strip(), slug(x)) for x in value.split(",") if slug(x)]
    if len({s for _, s in found}) != len(found):
        sys.exit(f"Two {what} have the same name.")
    return found


def wanted(root, args):
    """Every file this set-up needs, with its text."""
    stages, areas = names(args.stages, "steps"), names(args.areas, "areas")
    kinds = [slug(k) for k in args.kind.split(",") if slug(k)]
    for kind, given in (("steps", stages), ("areas", areas)):
        if given and kind not in kinds:
            kinds.append(kind)
        if kind in kinds and not given:
            sys.exit(f"Name the {kind}: --{'stages' if kind == 'steps' else 'areas'} \"first,second\"")
    unknown = [k for k in kinds if k not in KINDS]
    if unknown:
        sys.exit(f"Unknown kind: {', '.join(unknown)}. Choose from {', '.join(KINDS)}.")
    kinds = [k for k in KINDS if k in kinds]
    routes = []
    for k in kinds:
        routes += [KINDS[k][1].format(area=a[:1].upper() + a[1:], slug=s) for a, s in areas] if k == "areas" else [KINDS[k][1]]
    fill = {"NAME": args.name or root.name, "ABOUT": args.about or "[Fill in: what this project is for, in one or two sentences]",
            "WHERE": "".join(KINDS[k][0] + "\n" for k in kinds), "ROUTES": "".join(r + "\n" for r in routes),
            "CODEFILE": ", or a code file" if "code" in kinds else "",
            "MEMORY": "`memory/`, by the rules in its `README.md`" if "memory" in kinds else "the record, note or file it belongs to"}

    def put(body, **more):
        return re.sub(r"\{\{(\w+)\}\}", lambda m: {**fill, **more}[m.group(1)], body)

    files = {}
    for part in ["core"] + [k for k in kinds if k not in ("steps", "areas")]:
        for p in sorted((ASSETS / part).rglob("*")):
            if p.is_file() and p.name not in JUNK:
                files[p.relative_to(ASSETS / part).as_posix()] = put(p.read_text(encoding="utf-8"))
    for i, (_, s) in enumerate(stages, 1):
        before = f"`../{i - 1:02d}-{stages[i - 2][1]}/output/`" if i > 1 else "`../../reference/`, only the files for this run"
        base = f"stages/{i:02d}-{s}"
        files[f"{base}/CONTEXT.md"] = put(text("steps/stage.md"), NUMBER=str(i), STAGE=s.replace("-", " "), STAGESLUG=s, READS=before)
        files[f"{base}/references/.gitkeep"] = files[f"{base}/output/.gitkeep"] = ""
    for a, s in areas:
        files[f"areas/{s}/CONTEXT.md"] = put(text("areas/area.md"), AREA=a[:1].upper() + a[1:])
        files[f"areas/{s}/work/.gitkeep"] = ""
    for k in kinds:
        files.update({f"{d}/.gitkeep": "" for d in EMPTY.get(k, [])})
    settings = json.loads(text("settings.json"))
    if args.private:
        settings["attribution"] = {"commit": "", "pr": ""}
    files[".claude/settings.json"] = json.dumps(settings, indent=2) + "\n"
    files["tools/check.py"] = (HERE / "check.py").read_text(encoding="utf-8")
    return files, kinds


def blocked(root, path):
    """A file standing where a folder is needed, or a link that leads out of the project."""
    for part in path.parents:
        if part == root or root not in part.parents:
            break
        if part.exists() and not part.is_dir():
            return f"{part.relative_to(root).as_posix()} is a file, not a folder"
    real = path.parent.resolve()
    return "" if real == root or root in real.parents else "it leads outside the project"


def setup(root, args):
    files, kinds = wanted(root, args)
    word = "Would add" if args.dry_run else "Added"
    failed, added = 0, 0
    old_rules = [n for n in ("AGENTS.md", "CLAUDE.md") if (root / n).exists() and not (root / "tools/check.py").exists()]
    for name, body in files.items():
        path = root / name
        if path.exists() or path.is_symlink():
            print(f"Kept      {name} (already there)")
            continue
        why = blocked(root, path)
        if why:
            print(f"Skipped   {name}: {why}")
            failed = 1
            continue
        if not args.dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "x", encoding="utf-8", newline="\n") as f:
                f.write(body)
        added += 1
        print(f"{word:<9} {name}")
    ignore = root / ".gitignore"
    old = CHECK.read(ignore) if ignore.exists() else ""
    have = {x.strip().strip("/") for x in old.splitlines()}
    new = [x for x in IGNORE + (["memory/raw/"] if "memory" in kinds else []) + (PRIVATE + ["/" + d + "/" for k, d in (("steps", "stages"), ("areas", "areas"), ("records", "records"),
           ("knowledge", "knowledge"), ("memory", "memory"), ("organisation", "teams"), ("organisation", "patterns"), ("brand", "brand")) if k in kinds] + (["/docs/map/"] if "code" in kinds else []) if args.private else [])
           if x.strip("/") not in have]
    if new and ignore.exists() and ignore.read_bytes()[:2] in (b"\xff\xfe", b"\xfe\xff"):
        print("Skipped   .gitignore: it is saved as UTF-16, which git cannot read. Save it as UTF-8 and run this again")
        failed = 1
    elif new:
        if not args.dry_run:
            with open(ignore, "a", encoding="utf-8", newline="\n") as f:
                f.write(("\n" if old and not old.endswith("\n") else "") + "\n".join(new) + "\n")
        print(f"{word:<9} .gitignore: {', '.join(new)}")
    if old_rules and added:
        print(f"\n{' and '.join(old_rules)} was there before and stays as it is. Suggest these lines:")
        if "AGENTS.md" in old_rules:
            print("In AGENTS.md: Start with `CONTEXT.md`: it says where each kind of task goes and what to read for it.")
            print("To show the folders in it: python tools/check.py --layout   (adds one part and changes nothing else)")
        if "CLAUDE.md" in old_rules:
            print("In CLAUDE.md: @AGENTS.md   (after checking that the two do not say different things)")
    if args.dry_run:
        print("\nNothing was changed.")
    else:
        CHECK.index(root)
    return failed


def main():
    for out in (sys.stdout, sys.stderr):
        if hasattr(out, "reconfigure"):
            out.reconfigure(encoding="utf-8", errors="replace")      # Windows may start with an older character set
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder")
    p.add_argument("--name", default="")
    p.add_argument("--about", default="")
    p.add_argument("--kind", default="", help="one or more, with commas: " + ", ".join(KINDS))
    p.add_argument("--stages", default="", help="names of the steps, in order, with commas")
    p.add_argument("--areas", default="", help="names of the areas of work, with commas")
    p.add_argument("--private", action="store_true", help="keep this structure out of git, and add no co-author line")
    p.add_argument("--dry-run", action="store_true", help="show what would happen and change nothing")
    p.add_argument("--check", action="store_true", help="check a folder that was set up")
    args = p.parse_args()
    root = Path(args.folder).expanduser().resolve()
    if root in (Path.home().resolve(), Path(root.anchor)):
        sys.exit("Choose a project folder, not the home folder or the whole disk.")
    if root.exists() and not root.is_dir():
        sys.exit(f"{root} is a file.")
    if args.check:
        sys.exit(CHECK.check(root) if root.is_dir() else f"There is no folder {root}")
    if not root.exists():
        if not root.parent.is_dir():
            sys.exit(f"There is no folder {root.parent}")
        wanted(root, args)          # wrong choices stop here, before anything is made
        if not args.dry_run:
            root.mkdir()
    sys.exit(setup(root, args))


if __name__ == "__main__":
    main()
