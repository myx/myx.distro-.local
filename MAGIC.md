# MAGIC.md — myx.distro-.local

Team-owned notes for the magic-* team. This package installs the others, so what a workspace actually exposes is recorded here.

## Goal and where things live

- The package creates a workspace, installs the other `myx.distro-*` toolsets into `.local/myx/`, and generates the `Distro*Console.sh` launchers. It carries no pipeline builders.
- `sh-scripts/DistroLocalTools.fn.sh` is the tool. Its header says it must run without a distro context, because it installs the parts that context needs.
- `sh-scripts/workspace-install.sh` is the stand-alone bootstrap. It reads the workspace config file and then calls `DistroLocalTools.fn.sh`.
- `sh-lib/LocalTools.Config.include` handles every `--*-config-option` scope, including the remote profiles (`remote/static/<name>.remote.env`) and the agents scope (`.local/.agents/`).
- `sh-lib/LocalTools.Make*.include` hold the `--make-*` operations. `sh-lib/console-.local-bashrc.rc` is this package's console.
- `sh-lib/manager/LocalTools.ManagerInterface.include` is the one declaration of the console interface settings of the manager screen. Those settings are its style (`MDLT_MANAGER_STYLE`), its mouse, the spacers of its lists and the side its list stands on (`MDLT_MANAGER_SELECTOR_SIDE`). The agents settings digest expands them into its `interface` subject.
- `sh-lib/help/Man.Project.Inf.file.help.md` is the `project.inf` grammar for the whole family.
- `sh-lib/manager/LocalManagerScreen.py` is the manager screen's entry, and this package's own parts are the `sh-lib/manager/LocalManagerScreen.*.py` beside it. Each package declares its own parts in its `sh-lib/config/screen-parts.list`, and the entry runs them in its own namespace. This package holds the screen engine: `LocalManagerScreen.Plugins.py`, `Looks.py`, `Styles.py`, `Windows.py`, `State.py`, `Layout.py`, `Cells.py`, `List.py`, `Pane.py`, `ViewTable.py`, `ViewFeed.py`, `ViewMarkdown.py`, `ViewKinds.py`, `Draw.py`, `Dialogs.py`, `Output.py`, `Keys.py`, `Terminal.py`, `Reads.py`, `Actions.py`, `Mouse.py`, `Menus.py`, `Roots.py`, `Glance.py`, `Settings.py`, `Pending.py`, `Consoles.py` and `CliForms.py`. The parts of `myx.distro-agents`, and that package's own rows, load beside these, so no package names another's entry. `LocalManagerScreen.Features.py` draws `Optional Features` (in `Installed Subsystems`) and `Local AI` (in `This Machine`). It decides nothing: every row and action is a `--manager-feature-*` operation of `myx.distro-agents`.

## Installed copies are distributions

- An install or upgrade exports `MYX_GIT_CLONE_PULL_ON_CONFLICT="discard"`. The comment beside it states the decision: local edits in an installed copy are illegal and are never kept.
- The embedded `GitClonePull` fallback does the same. When `git pull --ff-only` fails, it lists each discarded file and commit on stderr, then runs `git reset --hard` and `git clean -fd`.
- `--install-distro-*` and `--upgrade-installed-tools` act on `$MMDAPP/.local`, whatever origin the console runs from. Each sets a local `MDLT_ORIGIN` to `.local`. The upgrade covers the toolsets installed there, and no other.
- User-facing warning: [Installation](docs/installation.md).

## Families are packages

- A family is a package. The families are source, deploy, remote, system, agents and `.local`. They are separate sets.
- Which console exposes which family, and how to tell a missing package from an unexposed family: [Troubleshooting](docs/troubleshooting.md). The same page covers tab completion and the console pipeline that returns 0.

## The prompt hook announces a change it cannot apply

- `SourceConsole.include` and `DeployConsole.include` each carry a `--shell-prompt` arm. That arm applies a pending working-directory change from `MDSC_INT_CD`, `cd`s to it, clears it, then prints the prompt string. It reaches the interactive shell through two nested subshells, and therefore changes nothing in it. The console's own `Source`/`Deploy` wrapper sources the include inside `(…)`. `PROMPT_COMMAND` calls that wrapper inside a `$(…)` substitution to build `PS1`.
- The `cd` and the `export -n` both land in the innermost subshell. The working directory is unchanged on return and `MDSC_INT_CD` is still set, so the arm re-fires on every prompt.
- **The arm prints `⤵️ <Console>: Changing directory: <path>` on stderr before applying nothing.** So the hook reports success on every invocation, and reads as working.
- With `MDSC_INT_CD` unset, the announcement does not appear.
- `MDSC_INT_CD` is written only by `JumpTo.fn.sh`. Run as a script, it changes its own process and exports into it, so neither the directory nor the variable reaches the caller. Open: whether the `cd` at the end of the `JumpTo` function body moves a console that called it as a function. A bare harness cannot test it, because `Distro ListDistroProjects` inside `JumpTo` needs a console `PATH`.
- Nothing else reads `MDSC_INT_CD`, and no equivalent arm exists for any other console state.
- **This arm is not a precedent to copy.** Anything modelled on it inherits the same two subshells and the same silent non-application. A `PATH` refresh written into it would announce and apply nothing, exactly as the directory change does.

## Console PATH is hand-authored, not generated from `project.inf`

- Each console's `console-*-bashrc.rc` hand-lists its own family PATH additions. There is no "generated by"/"DO NOT EDIT" marker anywhere, each family lists itself first, and each differs in what it appends. Nothing adds a family later. `--make-console-command`/`--make-console-script` regenerate only the thin launcher wrapper that invokes the rc file, never the rc's own PATH-building content. No operation today regenerates a console's PATH from a project's `project.inf Declares:` tags. A settled, not-yet-built tag for a future such operation is recorded in `magic-devops`'s own `reference/myxdistro-pipeline.md`. The tag is `custom-commands-path:sh-scripts`, for a user-added custom project's own `sh-scripts/`. Read there for the full mechanism and the decision record it points to, not duplicated here.

## `local` in the config include needs a function on the stack

- `LocalTools.Config.include` declares `local` in its dispatcher arms, so every caller must reach it with a function on the stack.
- A `$` command substitution inherits the function context of the function that forked it. Sourcing the include inside `$` from within a function is therefore correct. Sourcing it inside `$` at a file's own top level is not.
- The top-level case fails twice over. Bash 3.2 rejects the `local`, and a rejected `local` never performs its assignment. The lookup key is then empty, nothing matches, and the include returns the caller's default in place of the configured value.
- Each `console-*-bashrc.rc` reads `MDLT_CONSOLE_HISTORY` from its own top level, so the read is wrapped in a function defined inside the substitution. That function is called with the arguments on the call line.

## `DistroLocalTools.fn.sh` runs bare 

- `DistroLocalTools.fn.sh` is the installer. It must run before any context or console exists.
- It is the one tool that does not follow the `ListDistroDeclares.fn.sh` form. Do not add the standard validator or context block to it.

## Parts of projects, and who gives the people

The base holds the mechanism that shows and calls what projects bring, and names no layer that builds on it. A layer is a package that knows people, as `myx.distro-agents` does with its contacts.

- `.local/people-from` holds one word: `console`, or the package that gives the people of this workspace. An install writes it only where it is missing. `--people-from` prints it, and changes it when the name is typed at a terminal. An uninstall that names that package removes nothing at all.
- `sh-lib/parts/LocalTools.PartsAccess.include` reads the access files of the projects and answers what somebody has. Its caller gives the person, the tiers, the word for a group of projects and the state of each approval as rows. A name of a tier or of a store of a layer in this folder is a defect.
- `sh-lib/parts/LocalTools.PartsProjects.include` says which projects wait for an approval, and `LocalTools.PartsDeclares.include` shows what one of them declares. The caller gives the declarations, the trusted projects and the approvals. The digest covers the access files and every file in the folder of a part, so a file that a script leaves there closes the project again.
- `sh-lib/parts/LocalTools.PartsLog.include` writes one row before a write and one after it, into `.local/parts/writes.<year>-<month>.log`. A row `asked` with no second row of the same start is a write that was cut off.
- `.local/parts/access-kept` holds each access file of a trusted project as it was last read. It counts while the file cannot be read. An approved project has no such reserve, because the kept rows are no part of what was approved.
- `sh-test/LocalToolsPartsCheck.test.sh` runs with this package alone at its origin, so a load from another package makes it fail.

## The Manager Console and the Hub show the same

- The console app is one app. Its base stands here in `sh-lib/manager`, and each package adds its own screens by its `screen-parts.list`. It must open on a bare `MMDAPP`.
- `docs/project-tools.md` is the contract for a tool of a project, and `docs/use.md` tells a user what the console shows. A change of a row, a kind or a limit changes the first in the same work.
- One operation serves both interfaces. A step that a screen works out by itself moves into the operation before the Hub needs it.
- `sh-lib/manager/LocalTools.ManagerManual.include` lists the commands and reads their help for the consoles local, source, deploy and remote, and for the Hub. Its list needs the system context wherever `myx.distro-system` is installed: without it the list is empty and nothing fails. `LocalToolsManagerCommandsCheck` holds both cases.
- Planned: the list and the call of project tools, the manuals and the root `Tools` move here from `myx.distro-agents`, so that they work with no agents installed.

## How a screen of the Manager Console is made

Audience: whoever adds a folder, a page or an act to the console.

- A feature is one part, a file named in `screen-parts.list` of its package, with one `registerPlugin` at its end. The header of `LocalManagerScreen.Plugins.py` explains every key.
- A part brings its rows, its reads, its commands with their keys, and what it adds to the folders of others. No other part is edited for it.
- A screen decides nothing. Each row and act is a `--manager-*` operation, so the Hub can call the same one.
- An act shows its plan first where it changes something others use. An act that cannot be undone has a word to type.
- ENTER opens. A command takes ENTER at a place only for opening, running or using what stands there.
- A read of the Dashboard is made every few seconds while it shows. A costly read has a long `period` of its own.
- A refused act says its reason at the foot of the screen, and a faulty read says so in its place. Neither closes anything.
- A new row in a folder moves the cursor in the checks of other parts. All `AgentsManagerScreen*Check` run before such a change lands.
- What the console shows, the Hub shows too, by the same operation. `AgentsHubConsoleParityCheck` names what is missing.
