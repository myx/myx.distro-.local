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
