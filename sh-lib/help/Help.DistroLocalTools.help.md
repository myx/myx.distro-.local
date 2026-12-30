📘 syntax: DistroLocalTools.fn.sh --{system|custom|remote|agents}-config-option <operation>

##  Arguments:

		None. This command is option-driven.

##  Options:

		--verbose
			Turns on detailed progress output for the rest of the command line, then keeps
			parsing. Give it before the option it should apply to. Sets MDSC_DETAIL to 'true'.

		--help-install-unix-bare
			Displays instructions for barest unix install and exits.

		--install-distro-remote
		--install-distro-deploy
		--install-distro-source
			Installs basic system tools into designated workspace directory that allows
			to enter workspace console or otherwise work with workspace data and commands.

			Any number of `--install-distro-*` options combine into a single install run:
			they are collected first, installed together, and the command exits after the
			last one. Any other option following them is rejected.

		--install-distro-agents
			Installs magic-team agents tools into designated workspace directory and
			creates the workspace `agents` data directory.

		--upgrade-installed-tools
			Upgrades the toolsets installed in this workspace to the latest `master`
			versions and exits.

		--uninstall-distro-remote
		--uninstall-distro-deploy
		--uninstall-distro-source
		--uninstall-distro-agents
			The mirror of `--install-distro-*`: removes the installed copy of the toolset from
			`.local/myx` of the workspace, with the console command the install made for it,
			`Distro<Name>Console.sh` at the workspace root. The data of the workspace (`remote`,
			`distro`, `source`, `agents` and the settings) is never touched. Any number of
			`--uninstall-distro-*` options combine in one run. A toolset that is not installed is
			refused, and nothing is removed then. So is the one `--people-from` names. `--uninstall-distro-.local` and
			`--uninstall-distro-system` are refused: `.local` installs the rest, and `system`
			is shared by source and deploy and comes with either. The console's `Installed
			Subsystems` offers these commands, and never the uninstall of its own subsystem.

		--people-from [console|<package>]
			Prints who gives the people of this workspace: `console`, or one installed package such
			as `myx.distro-agents`. With a name it changes that. The name typed at a terminal
			confirms the change, so a program that calls this only reads. The word stands in
			`.local/people-from`. An `--install-distro-*` writes it where it is missing: `console`
			where the agents have left no data, else `myx.distro-agents`. A record that stands is
			kept. The package it names is not uninstalled before another one is named.

		--install-distro-.local
			Upgrades local .local packages with latest `master` version.

		--install-embedded-python [--uv-version <version>] [--from-folder <folder>]
			Installs a pinned `uv` release, its archive checked against the checksum published beside it, and
			a standalone CPython installed by that uv, into `.local/embedded-python/` of the workspace. Every
			folder uv uses is in it, and nothing is written in the home folder, in a shell startup file or in
			the system. Refused, with the reason, on FreeBSD and any system no standalone build covers. It is
			an operation of its own and does not combine with `--install-distro-*`; its manual is
			`DistroLocalTools.fn.sh --install-embedded-python --help`.

		--system-config-option <arguments...>
		--custom-config-option <arguments...>
		--remote-config-option <remote-id> <arguments...>
		--agents-config-option <entity-id> <arguments...>
			Sets the workspace environment parameter. 'system' is common for workspace,
			'custom' is for the current workspace user, 'remote' is for one registered
			remote and 'agents' is for one agent entity, kept accessible to its owner
			and group only. 'remote' and 'agents' require their id argument immediately
			after the scope option. Performs requested config operation and exits.

			Following operations (arguments) are supported:

				--select <option-name>
				--select-default <option-name> <default-value>
					Reads one or all variables. If value is not set, default-value is returned.

				--select --all
				--select-all
					Reads all variables. 

				--upsert <option-name> <value>
				--upsert-if <option-name> <value> <if-value>
					Sets a variable. Optionally, sets variable only if it's current value
					is set to given value.

				--upsert-from-stdin <option-name>
					Sets a variable, reading its value from standard input rather than the
					command line. Rejects an empty value, or a value containing a newline.

				--delete <option-name>
				--delete-if <option-name> <if-value>
					Deletes a variable. Optionally, deletes the variable only if it's value
					is set to given value.

			Shared config variables (implemented in LocalTools.Config.include and consumed
			across distro consoles):

				MDLT_CONSOLE_ORIGIN
					Supports values of ".local", "source" or absolute path to whatever workspace's 
					".local" or "source" directory. This parameter is used (with some extra sanity 
					checks) while detecting MDLT_ORIGIN context value.

				MDLT_CONSOLE_SCRIPT
					Shell script to include in console initialisation process. Allows to setup 
					extra commands or settings. Note: before including this script, $HOME/.bashrc
					will be included automatically, if present.

				MDLT_CONSOLE_HISTORY
					Defines where and how your interactive shell (Console) history is stored. The
					default setting is `workspace-personal`.

					Supported values:
					– workspace-personal: each user gets their own file under <workspace>/.local/home/$USER/.bash_history;
					– local-machine-home: write to a per-workspace file in $HOME (e.g. ~/.bash_history_<workspace>);
					– workspace-separate: each user gets separate own history files, one per each subsystem (if ant)
						under <workspace>/.local/home/$USER/.bash_history_{source,deploy,remote};
					– workspace-shared: everyone shares a single history at <workspace>/.local/.common_bash_history;
					– bash-default: same as user-default, explicitly resets to Bash’s standard ~/.bash_history;
					– user-default: leave history in the user’s default (whatever settings currently are, untouched).

					Based on this setting the scripts configure HISTFILE along with HISTCONTROL, 
					HISTSIZE, HISTFILESIZE and histappend to achieve the desired isolation or 
					sharing.

				MDLT_MANAGER_STYLE
					The interface style of the manager screen: the style and its colours,
					`<style>-<colours>`: nu-system, nu-blue, nu-gray, tv-system, tv-blue,
					tv-gray, bw-system, bw-dark or bw-light. `tv-system` where nothing
					names one. It is declared, with MDLT_MANAGER_MOUSE and
					MDLT_MANAGER_SPACERS, in sh-lib/manager/LocalTools.ManagerInterface.include.

				MDLT_MANAGER_SPACERS
					The blank lines between the groups of the agents console screen's lists.
					`disable` turns them off. The default is on.

				MDLT_MANAGER_MOUSE
					The mouse of the agents console screen. `disable` leaves the mouse to the
					terminal, so that its own selection copies text. The default is on.

				MDLT_MANAGER_SELECTOR_SIDE
					The side of the manager screen that its main selector, the list, stands on.
					`left` stands it on the left. The default is right.

				MDLT_ACTIONS_SH_WRAP
					Shell command to wrap shell actions to execute. Allows to run actions on
					remote runner machine or add extra logging/notification, etc...

		--make-console-command [--quiet]
			Re-Creates `DistroLocalConsole.sh` script to be used as a command to quickly enter workspace 
			console and exits.

			Won't output helpful information on files created and how to use those files, when
			`--quiet` option specified.

		--make-console-script
			Prints local console script body (used by --make-console-command) and exits.

		--make-workspace-integrations [--quiet]
			Sets the workspace up for use with every toolset installed in it and exits: a
			`Distro*Console.sh` command in the workspace root for each console, the VS Code
			`.code-workspace` file when source tools are installed, the magic-team agents'
			VS Code and Claude Code setup when agents tools are installed, and Finder view
			presets on macOS.

			With `--quiet`, doesn't list the console commands afterwards.

		--make-clean-fs-garbage [<path>]
			Removes known filesystem junk files/dirs and xattrs under workspace or given path and exits.

		--make-setup-mac
			Applies macOS workspace integration setup (Finder view presets, etc.) and exits.

##  Environment Variables:

		Context variables used by local tools:

			MMDAPP
				Workspace root path.

			MDLT_ORIGIN
				Source root for distro command libraries and scripts.

			MDLC_INMODE
				Detected console input mode (.local, source, extern).

			MDSC_DETAIL
				Debug verbosity control (<empty>, true, full).

			MYXROOT
				Resolved myx.common root used by embedded helper fallbacks.

##  Examples (in Local Console, within workspace context):

		# Install source subsystem tools into current workspace
		`DistroLocalTools.fn.sh --install-distro-source`
		# Install deploy subsystem tools into current workspace
		`DistroLocalTools.fn.sh --install-distro-deploy`
		# Install remote subsystem tools into current workspace
		`DistroLocalTools.fn.sh --install-distro-remote`

		# Show DistroLocalTools detailed help
		`DistroLocalTools.fn.sh --help`

		# Install source and deploy toolsets in one run
		`DistroLocalTools.fn.sh --install-distro-source --install-distro-deploy`
		# Install source, deploy, and remote toolsets in one run
		`DistroLocalTools.fn.sh --install-distro-source --install-distro-deploy --install-distro-remote`

		# Set MDLT_CONSOLE_ORIGIN to source only when currently empty
		`Distro DistroSourceTools --system-config-option --upsert-if MDLT_CONSOLE_ORIGIN source ""`
		# Remove MDLT_CONSOLE_ORIGIN only when it equals source
		`Distro DistroSourceTools --system-config-option --delete-if MDLT_CONSOLE_ORIGIN source`
		# Print all configured source-tool options
		`DistroSourceTools.fn.sh --system-config-option --select-all`

##  Examples (in OS default shell):

		# Install source, deploy, and remote toolsets from the OS shell
		`bash .local/myx/myx.distro-.local/sh-scripts/DistroLocalTools.fn.sh --install-distro-source --install-distro-deploy --install-distro-remote`

		# Show syntax/help from the OS shell
		`bash .local/myx/myx.distro-.local/sh-scripts/DistroLocalTools.fn.sh`
		# Show full help from the OS shell
		`bash .local/myx/myx.distro-.local/sh-scripts/DistroLocalTools.fn.sh --help`
		# Open bare Unix install instructions from the OS shell
		`bash .local/myx/myx.distro-.local/sh-scripts/DistroLocalTools.fn.sh --help-install-unix-bare`
