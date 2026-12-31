# Step {{NUMBER}}: {{STAGE}}

One job: [Fill in: the single thing this step does]

## Reads
- This run, to work on: {{READS}}
- Every run, to follow: `../../shared/rules.md`
- [Fill in: of a long file, name the part to read. A good input and result from an earlier run can stand in `references/`. Delete this line if there is nothing to add]

## Do not read
- Other steps' references, earlier runs, and the rest of `shared/`.

## Does
1. If something under Reads is missing or empty, stop and say which.
2. [Fill in: the steps of this job. Where a script does the work, name the command]

## Stop and ask
- [Fill in: the point where a person chooses, or sees a first part, before the work goes on. Delete this section if there is none]

## Writes
- `output/`: [Fill in: the file, named like subject-{{STAGESLUG}}.md]

## Checked by
- [Fill in: one check by a person or a script, stated as something they do]
- [Fill in: from the third step on, what must still agree with an earlier step, such as the figures or the decisions of the first one. Delete this line if nothing must]
- When an AI checks, it is a new session that did not do the work. It gets the result, the inputs and the rules, and corrects nothing itself.

A person can correct the file in `output/`. The next step reads whatever is there. The result of the check goes in `output/check.md`, also when a person did it: the first line is `pass`, or `fail:` with the reason. After a fail, the work stops here.

`output/` holds one run. When the run is finished, its files move to its record or to `archive/`. When several runs go on at the same time, each file starts with the name of its subject, and the check of each is written in its record.
