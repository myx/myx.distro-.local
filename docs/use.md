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

- `Dashboard (Monitor)`, with what needs your attention first, where an installed package brings such things, and below it the figures of the machine and the disk. A load, the memory and a disk show their limit after the value, and their bar has two marks where the levels `warn` and `bad` begin. The percent of a load is what it asks of the processors: above 100, work waits for them.
- `Workspace (System)` and `Locations (Places)`, with the commands each of them offers.
- `Consoles`, the ones that can be started.
- `This Machine`, with `Local AI`.
- `Settings` and `Scope Settings`, to read and to change.
- `Installed Subsystems` with `Optional Features`, to install, update and remove.

Source and deploy add their projects and the deploy targets. The list of projects names the last deploy of each and whether its source has changed since its ingest. `Hosts` names each ssh host and the projects that deploy to it; a host stays `unknown` until a check answers. `Check now`, key `c`, asks the selected host by ssh: an answer is `reached`, no answer is `unknown`. The page of a deploy project shows its hosts, its last deploys, what changed since its last deploy from here, what is not yet committed in git, the last script made here, what it uploads, its install steps in the order they run, its settings by name, never by value, what it requires, and whether an ssh key is found for each host. `Deploy...` on that page, key `p`, starts a deploy after the name of the project is typed. It runs as a task in the line `deploy`, and does not start where a host, a folder, a step or a setting of the project changed since it was read, or where a host has no ssh key. Only deploys started in this way are listed, not one run by hand. `Run again...`, key `g`, opens the same confirmation with the way its last deploy from here used. `Open the last output`, key `o`, opens the task of the last deploy from here and its output. A project whose last deploy from here failed stands in `Dashboard (Monitor)` under `Needs Attention`. Where the source package is installed, `Build...` stands in the list of projects of both consoles, key `b`. It takes in what changed in the source, makes the index of the source anew, or builds everything, as a task in the line `build`. That task fails where a step of the build failed, and its last lines say what is still wrong. `Routing` lists the routers, names what an apply of the structure file changes on each, and applies it to one, key `p`, after its name is typed. A build and a deploy do not start while the other runs or waits in its line. Source also adds `Tasks and Lines` to `Workspace (System)`: what runs and what waits, the output of a task, and a key to stop one. The agents add the team, its sessions, its questions and the manuals.

Keys: ENTER opens, BACKSPACE goes up, TAB changes the window, `/` filters, `m` opens the menu, `?` lists the keys, Ctrl-X leaves.

With the agents installed, `Act as a role...` in the menu `View`, key `W`, lists the roles you hold:

- A role for one product leaves the folders, rows and commands of that role. It shows no panels and no numbers, because they count the whole rig.
- The menu bar names the role you act in.
- `No role: the whole console` shows everything again.
- The roles come from the Hub, so its service must run on this host. Your contact must carry the keyword `login:<account>` with your login account.
- A role changes what you see. It is no lock: each operation asks for its own permission.

A tool of your own project appears there too: see [Tools of a project](project-tools.md).

Planned:

- the manuals and the help of the tooling, with this package alone.
- a search over them, and the tools of projects, with no agents installed.
- running a command of a place with its plan first and its output followed.
- the sync of all sources as a task, with a guard for work that is not committed.

The Hub, the web page of a rig, shows the same things in a browser where the package `setup.machine-mdci` runs it.
