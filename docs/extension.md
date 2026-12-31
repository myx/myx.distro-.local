# Extension

[Back to the README](../README.md)

The installer and the local console are extended by declaration. A package states what it contributes in its own files, and the tools read every installed package's. Nothing is added by editing the installer.

## Declare a place

A place is a workspace or a directory the console can name. A project declares one line per host, in its `project.inf` `Declares`:

	magic-team:workspace:<name>:<path>:<host-glob>
	magic-team:directory:<name>:<ceiling-read|ceiling-write>:<path>:<host-glob>

- A path is absolute, `~/...`, or relative to the declaring workspace.
- Registering a place grants nothing. Its ceiling decides what may be written, and the permission model decides who may.
- Each workspace rewrites only its own rows, and it does so under its own lock.

`sh-lib/places/LocalTools.Places.include` holds the whole contract, the registry files included.

## Declare a console setting

A package declares its changeable settings beside their labels, in `sh-lib/config/settings-rows.list` and `settings-labels.list`. A row is one line, its fields parted by a pipe. `--manager-config-digest` reads both files from each installed package that declares them.

## Declare a manager screen part

The manager screen is assembled from the parts each package contributes. List them in `sh-lib/config/screen-parts.list`, one file name a line, in the order they load.

- `LocalManagerScreen.Constants.py` is the screen's vocabulary, and a screen without it refuses to start.
- `sh-lib/manager/LocalManagerScreen.py` reads the list, and each declared part loads in the screen's own namespace.

These files are Python code of the screen itself, for the packages of the tooling. A tool of any other project needs none: see [Tools of a project](project-tools.md).

### Bring a need to the Dashboard

The box `Needs Attention` of the Dashboard shows what the parts bring to its registry `needs`. A part adds its entry in `integrates` of its `registerPlugin`: `"integrates": {"dashboard": {"needs": ({"ids": ("answers",), "from": "askedNeeds"},)}}`.

- `ids` names the needs of the entry, in the order they stand.
- `from` names a function of the screen's state. It gives a list of needs, `None` while its list is not read, or `False` where the need does not belong in this console.
- A need holds `id`, `label`, `count` and `place`, the folder that Enter opens.
- It may also hold `rows`, the rows it counts, `leaf`, the row to select in the folder, and `since`, the moment of the oldest in epoch seconds. `level` gives its look, and `table` a function that sets out its rows.
- A need with `count` 0 has no line.

The list a need counts is read while the Dashboard shows, by two words of its read:

- `beside` names the list it is read together with, such as `list:@dashboard`, or several of them.
- `shown` names a function that says whether it is read there at all.

The Dashboard asks every few seconds, so such a read is cheap, or its `period` is long.

### Leave something out of the list

A part can hide levels, numbers, rows and commands of every other part. It adds a function to the registry `filters` of the list: `"integrates": {"list": {"filters": ("roleHides",)}}`.

- The function takes the screen's state, a kind and a subject. It gives the reason in words, or `""` to leave the subject in.
- The kind `path` is the steps of a level, and `count` is the number beside it.
- The kind `row` is a row that a list operation gave. The kind `command` is a command.
- A filter that lets other things through than before calls `filtersChanged`. The rows held are then filtered again, and the lists are read anew.

The registry `bar` takes functions of the state. The words each one gives stand in the menu bar, before the name of the workspace.

A read with `always` is made whatever is shown. Its word `shown` names a function that says whether it is made now, and `then` names one that takes in the answer.

## The `project.inf` grammar

This package carries the family's `project.inf` grammar, in `sh-lib/help/Man.Project.Inf.file.help.md`. Read it before adding a directive, a line continuation or an escape.
