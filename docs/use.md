# Use

[Back to the README](../README.md)

## Common tasks

Re-create the `Distro*Console.sh` launcher script for every installed toolset:

	DistroLocalTools.fn.sh --make-workspace-integrations

Read and change workspace settings — `--system-` applies to the whole workspace,
`--custom-` to the current user:

	DistroLocalTools.fn.sh --system-config-option --select-all
	DistroLocalTools.fn.sh --system-config-option --upsert MDLT_CONSOLE_HISTORY workspace-shared
	DistroLocalTools.fn.sh --system-config-option --upsert-if MDLT_CONSOLE_ORIGIN source ""
	DistroLocalTools.fn.sh --system-config-option --delete MDLT_CONSOLE_SCRIPT

Clean OS junk files and extended attributes out of the workspace:

	DistroLocalTools.fn.sh --make-clean-fs-garbage

Apply the macOS Finder presets for a workspace:

	DistroLocalTools.fn.sh --make-setup-mac

Open the local console:

	./DistroLocalConsole.sh

From there, `ConsoleSource`, `ConsoleDeploy` and `ConsoleRemote` open the other
consoles for the same workspace.

## The Manager Console

One screen in a terminal to look at a workspace and to work in it:

	DistroLocalTools.fn.sh --manager

It needs `python3`. The source, deploy, remote and agents consoles open the same screen with their own `--manager`, and each installed package adds what it brings.

With this package alone it shows:

- `Dashboard (Monitor)`, with what needs your attention first, where an installed package brings such things, and below it the figures of the machine and the disk.
- `Workspace (System)` and `Locations (Places)`, with the commands each of them offers.
- `Consoles`, the ones that can be started.
- `This Machine`, with `Local AI`.
- `Settings` and `Scope Settings`, to read and to change.
- `Installed Subsystems` with `Optional Features`, to install, update and remove.

Source and deploy add their projects and the deploy targets. Source also adds `Tasks and Lines` to `Workspace (System)`: what runs and what waits, the output of a task, and a key to stop one. The agents add the team, its sessions, its questions and the manuals.

Keys: ENTER opens, BACKSPACE goes up, TAB changes the window, `/` filters, `m` opens the menu, `?` lists the keys, Ctrl-X leaves.

A tool of your own project appears there too: see [Tools of a project](project-tools.md).

Planned:

- the manuals and the help of the tooling, with this package alone.
- a search over them, and the tools of projects, with no agents installed.

The Hub, the web page of a rig, shows the same things in a browser where the package `setup.machine-mdci` runs it.
