# Records

One folder for each person, client, project or meeting, always with the same shape. A new one starts as a copy of `templates/record/`, named in lower case with hyphens.

The first lines of its `CONTEXT.md` hold the status: `new`, `active`, `waiting` or `closed`. The status is written nowhere else.

`_index.md` is the list of all records. `python tools/check.py --index` builds it. Do not edit it by hand.
