# Tools of a project

[Back to the README](../README.md)

For developers who want a tool of their project to appear in the Manager Console and in the Hub, the web page of a rig.

A tool describes itself once. Both interfaces then show it, with no code written for either. In the files a tool is called a *part*. The example `example-lamps` in the package `setup.testbed-manager-example-projects` is a small, whole one to copy.

## What you write

1. One line in the `project.inf` of the project:

		Declares: \
			magic-team:part:<id>:<folder> \

2. In that folder `part.list`, which says what the tool offers and to whom.
3. In that folder `part.sh`, the program that answers.

An ingest of the sources makes the declaration known.

## `part.list`

A row a line, with one TAB between its fields. A row that is wrong is passed over and named on the error output.

| Row | What it says |
|---|---|
| `part <name> <icon> [<lowest tier>]` | the name and the picture of the tool |
| `feature <id> <tier, everyone or nobody> <giver> <title> <purpose>` | a right of its own: who has it from the start, and who may give it |
| `call <id> <read\|write> <tier or feature>` | one thing the tool does, and who may ask for it |
| `about <call> <purpose>` | describes a call, so that it has a form, a line on the command line and a help |
| `field <call> <name> <kind> <required\|optional> <options> <label>` | one field of that call |
| `option <call> <field> <id> <name> <hint> <icon> <refusal>` | one choice, in place of the cell with options |
| `trait <call> <field> <trait> <value>` | more about a field: `hint`, `value`, `unit`, `min`, `max`, `step`, `digits`, `shows`, `open` |
| `when <call> <field> <other field> <values>` | the field shows only while the other one has one of these values |
| `needs <call> <field or column> <tier or feature>` | hides one field or column from who lacks the right |
| `form <call> <file>` | a layout of your own for the form |
| `syntax <call> <help file> <command> <operation>` | takes the fields from a syntax line of a help |
| `subject <call> <field>` | the field that says in the log what a write was about |
| `inbox <call>`, `dashboard <call>`, `directory <call>` | a reading call that fills the inbox, the dashboard or the directory |

The kinds of a field are `text`, `long`, `number`, `flag`, `choice`, `several`, `moment`, `day`, `clock`, `mail`, `phone` and `map`. A password is no kind, because a typed line stays in the log.

The first `call` a person may make opens the tool. The rows of a call stand below its `call` row.

A field of the kind `choice` or `several` takes its options in one cell, with a comma between them. Leave the cell empty to write them as `option` rows.

### A layout of your own

The row `form` names an HTML file of the project, of at most 8192 characters. Write `<form-field name="…">` where each field stands. Around the fields the file may hold headings, paragraphs, lists and `<section class="columns">`. Nothing else is taken from it. A field the file does not name follows at the end.

## `part.sh`

It runs once for each call, as `bash part.sh <call> <tier>`. Its input is one JSON object:

	{"person": {…}, "role": "team", "arguments": {"values": {"name": "Attic", "watts": 40}}}

`role` is the role the person acts in:

- `team`: the tier held in the team.
- `product:<id>`: a product, or several with a space between.
- `role:<id>`: a role by keyword.
- empty: no role is chosen, as in a console.

| Exit | Meaning |
|---|---|
| `0` | the output is the answer, one JSON object |
| `10` | refused. The error output is the reason the person reads. The output may be `{"refusal": "…", "fields": {"<field>": "<reason>"}}`, which puts a reason beside each wrong field |
| any other | a fault. Its text goes to the log alone |

Limits: 20 seconds, 4 MiB of answer, and a short list of settings in the environment, `MMDAPP` and `MDLT_ORIGIN` among them. Read any other setting yourself. The rights are checked before the program starts.

## The answer

An answer is `{"blocks": […]}`. Each block names its `kind`:

| Kind | What it shows |
|---|---|
| `text`, `markdown`, `message`, `link` | words, a message with its reason and its code, a link |
| `record`, `value`, `list`, `table` | one record, one value, a list, rows with columns |
| `figures`, `chart` | numbers side by side, a chart |
| `menu`, `form` | what the person can do next, a form |
| `select` | a choice of options, where each option opens one block of any kind, a form for example |
| `tabs`, `columns` | other blocks on tabs or side by side |

- A row, a record and a message may hold entries that make a call: `{"name": "Rename", "icon": "settings", "call": "rename", "values": {…}, "fields": […]}`.
- An entry that destroys something says `"isDanger": true`. With `"word"` the person types that word first. With `"plan"` they see the answer of that reading call first.
- An answer never leads a person to a call they may not make. Such entries are taken out.
- The call behind `inbox` answers `{"entries": […]}`. An entry has `id`, `name`, `note`, `text` and `since`, the moment in seconds since 1970. Its `call` with `values` opens it.
- The call behind `directory` answers `{"nodes": […]}`. A node has `id`, `name`, `note`, `text`, `call`, `values` and `edges`. An edge has a `name` and the id of one `person`, `group`, `session` or `node`. An edge to something the person may not see is left out.
- A write may add `"log"`, a few words for the log, and `"subject"`, what it was about.

## Approval

The tooling's own projects count at once, and so do those the setting `MDAT_ACCESS_PROJECTS` names. Any other project waits for the owner, who sees what it declares and approves it. A changed file in the folder of the tool closes it again until the next approval. So the program leaves no files in its own folder.

## Try it

With `myx.distro-agents` installed:

	DistroAgentsTools.fn.sh --part-list
	DistroAgentsTools.fn.sh --part-call lamps home
	DistroAgentsTools.fn.sh --part-gather inbox
	echo '{"name": "Attic", "watts": 40}' | DistroAgentsTools.fn.sh --part-call lamps add --from-stdin

A call that writes needs a person: the one contact with the keyword `login:<your console account>`.

## What the console does not draw yet

The console shows the same tools under `Tools`. Inside a tool stand `What waits`, `Its dashboard` and `What it knows`, for the rows `inbox`, `dashboard` and `directory`. What waits in all tools stands together in `Pending Questions` > `From Tools`, and is counted on the Dashboard under `Needs Attention`. The panels of all tools stand in `Dashboard` > `From Tools`. An entry with `since` stands by how long it waits. What the tools know stands in `Contacts` > `From Tools`, and on the page of each contact and product that an edge names. Every tool is asked again each five minutes while one of these is shown, so keep those calls cheap. It does not draw the trait `open` yet.

## Planned

- The tools appear in the console and in the Hub of a workspace with no agents installed. Their list and their calls move to this package.
- A package names its tools and its access files in a data file of its own, so that an installed package is found as well as one in the sources.
- More rows: a call that runs longer than 20 seconds, a choice filled by a read, a danger said in the list, a check of the health of a tool, and settings of a tool.
- A check that names each wrong row of a list.
