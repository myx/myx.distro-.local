#!/usr/bin/env bash

##
## NOTE:
## Designed to be able to run without distro context. Used to install required parts.
##


if [ -z "$MMDAPP" ] ; then
	set -e
	export MMDAPP="$( cd "$( dirname "$0" )/../../../.." && pwd )"
	echo "$0: Working in: $MMDAPP" >&2
	[ -d "$MMDAPP/.local" ] || ( echo "⛔ ERROR: expecting '.local' directory." >&2 && exit 1 )
fi

: "${MDLT_ORIGIN:=$MMDAPP/.local}"
export MDLT_ORIGIN

##
## This workspace's own myx.common always wins over any machine-global install.
##
[ -d "$MDLT_ORIGIN/myx/myx.common/os-myx.common/host/tarball/bin" ] \
	&& PATH="$MDLT_ORIGIN/myx/myx.common/os-myx.common/host/tarball/bin:$PATH"
export PATH

if   [ -d "$MYXROOT" ] && [ -f "$MYXROOT/share/myx.common/bin/lib/catMarkdown.Common" ]; then
	export MYXROOT
elif   [ -f "$MDLT_ORIGIN/myx/myx.common/os-myx.common/host/tarball/share/myx.common/bin/lib/catMarkdown.Common" ]; then
	export MYXROOT="$MDLT_ORIGIN/myx/myx.common/os-myx.common/host/tarball/share/myx.common"
elif [ -f "/usr/local/share/myx.common/bin/lib/catMarkdown.Common" ]; then
	export MYXROOT="/usr/local/share/myx.common"
elif command -v myx.common 2>/dev/null && myx.common which lib/catMarkdown 2>/dev/null ; then
	export MYXROOT="$( myx.common which lib/catMarkdown | sed -e 's|/bin/lib/catMarkdown.*$||' )"
else
	export MYXROOT=''
fi

[ -n "${MYXUNIX-}" ] || export MYXUNIX="$(uname -s)"

##
## To make this script self-sufficient, this copied from:
## `myx/myx.common/os-myx.common/host/share/myx.common/bin/git/clonePull.Common`
##
[ -f "$MYXROOT/bin/git/clonePull.Common" ] && . "$MYXROOT/bin/git/clonePull.Common" || GitClonePull(){
	set -e

	if [ -x "$MYXROOT/bin/git/clonePull.Common" ] ; then 
		echo "😻 GitClonePull: executable found!" >&2
		"$MYXROOT/bin/git/clonePull.Common" "$@"
		return $?
	fi

	echo "-- using embedded function" >&2

	## Never hang an install on an unreachable host or a credential prompt. A command the caller composed
	## (the sync's ssh wrapper script) is kept as given: options appended after a script break git's ssh.
	[ -n "${GIT_SSH_COMMAND:-}" ] || GIT_SSH_COMMAND="ssh -o ConnectTimeout=${MYX_GIT_CONNECT_TIMEOUT:-15} -o BatchMode=yes"
	GIT_HTTP_LOW_SPEED_LIMIT="${MYX_GIT_HTTP_LOW_SPEED_LIMIT:-1000}"
	GIT_HTTP_LOW_SPEED_TIME="${MYX_GIT_HTTP_LOW_SPEED_TIME:-30}"
	export GIT_SSH_COMMAND GIT_HTTP_LOW_SPEED_LIMIT GIT_HTTP_LOW_SPEED_TIME

	: "${1:?⛔ ERROR: GitClonePull: tgtPath is required!}"
	: "${2:?⛔ ERROR: GitClonePull: repoUrl is required!}"
	local tgtPath="$1" repoUrl="$2"

	local specificBranch="$3"
	
	local currentPath="$PWD"
	
	if [ -d "$tgtPath" ] && [ -d "$tgtPath/.git" ] ; then
		cd "$tgtPath"
		if git rev-parse --abbrev-ref HEAD > /dev/null ; then
			local clonedBranch="$( git rev-parse --abbrev-ref HEAD )"
			if [ "$clonedBranch" != "${specificBranch:-master}" ] && [ "$clonedBranch" != "${specificBranch:-main}" ] ; then
				echo "GitClonePull: Switch branches: $clonedBranch -> ${specificBranch:-master}..." >&2
				cd "$tgtPath/.."
				rm -rf "$tgtPath"
			fi
		fi
		cd "$currentPath"
	fi
	if [ ! -d "$tgtPath" ] || [ ! -d "$tgtPath/.git" ] ; then
	    echo "GitClonePull: $tgtPath: creating..." >&2
	    mkdir -p "$tgtPath"
		local GIT_BRANCH_OPT=""
		if [ -n "$specificBranch" ] ; then
			local GIT_BRANCH_OPT="--single-branch --branch $specificBranch"
		fi
		if ! git clone $GIT_BRANCH_OPT "$repoUrl" "$tgtPath" ; then
		    rm -rf "$tgtPath"
		    return 1
		fi
		cd "$currentPath"
	else
		if [ -d "$tgtPath" ] ; then
			cd "$tgtPath"
			echo "GitClonePull: $tgtPath: updating..." >&2
			git remote set-url origin "$repoUrl"
			if [ -n "$specificBranch" ] ; then
				git checkout $specificBranch
			fi
			if ! git pull --ff-only ; then
				local targetBranch="$specificBranch"
				[ -n "$targetBranch" ] || targetBranch="$( git rev-parse --abbrev-ref HEAD )"
				[ "$targetBranch" != "HEAD" ] || targetBranch="main"

				## An installed copy is a distribution: local edits and commits are illegal,
				## so they are named once here and discarded, never stashed or branched.
				echo "GitClonePull: $tgtPath: pull conflict, discarding local changes and resetting '$targetBranch'..." >&2
				git fetch origin
				git status --short | sed 's/^/GitClonePull: discarded: /' >&2
				git log --oneline "origin/$targetBranch..HEAD" 2>/dev/null | sed 's/^/GitClonePull: discarded commit: /' >&2

				if ! git checkout "$targetBranch" ; then
					git checkout -b "$targetBranch" --track "origin/$targetBranch"
				fi
				git reset --hard "origin/$targetBranch"
				git clean -fd
			fi
			cd "$currentPath"
		fi
	fi
	if [ ! -d "$tgtPath" ] || [ ! -d "$tgtPath/.git" ] ; then
		echo "⛔ ERROR: GitClonePull: error checking out!" >&2 && return 1
	fi

	echo "GitClonePull: $tgtPath: finished." >&2
}


##
## To make this script self-sufficient, this copied IN SIMPLIFIED FORM from:
## `myx/myx.common/os-myx.common/host/share/myx.common/bin/lib/prefix.Common`
##
[ -f "$MYXROOT/bin/lib/prefix.Common" ] && . "$MYXROOT/bin/lib/prefix.Common" || Prefix(){
	set -e
	( set -o pipefail ) 2>/dev/null && set -o pipefail || :

	if [ -x "$MYXROOT/bin/lib/prefix.Common" ] ; then 
		echo "😻 Prefix: executable found!" >&2
		"$MYXROOT/bin/lib/prefix.Common" "$@"
		return 0
	fi

	echo "-- using embedded function" >&2

	if [ "-o" = "$1" ]; then
		shift
	fi

	local PREFTEXT="$1"
	shift

	PREFTEXT="${PREFTEXT//^/-}"
	PREFTEXT="${PREFTEXT//$'\n'/}"

    ( "$@" 2>&1 \
    		|| ( EXITCODE=$? ; set +x ; echo "⛔ ERROR: exited with error status ($EXITCODE)" ; exit $EXITCODE ) \
   	) | case "$MYXUNIX" in
   		Linux) stdbuf -oL -eL sed -u -e "s^\^^$PREFTEXT: ^" ;;
   		*) sed -l -e "s^\^^$PREFTEXT: ^" ;;
   	esac 1>&2
   	
}

##
## To make this script self-sufficient, this copied from:
## `myx/myx.common/os-myx.common/host/share/myx.common/bin/lib/catMarkdown.Common`
##
[ -f "$MYXROOT/bin/lib/catMarkdown.Common" ] && . "$MYXROOT/bin/lib/catMarkdown.Common" || CatMarkdown() {
	set -e

	if [ -x "$MYXROOT/bin/lib/catMarkdown.Common" ] ; then 
		echo "😻 CatMarkdown: executable found!" >&2
		"$MYXROOT/bin/lib/catMarkdown.Common" "$@"
		return 0
	fi

	echo "-- using embedded function"

	local fromFile="$1"
	if [ -n "$fromFile" ] ; then
		if [ ! -f "$fromFile" ] ; then
			echo "⛔ ERROR: CatMarkdown: file not found: $fromFile" >&2
			set +e ; return 1
		fi
		shift
		CatMarkdown < "$fromFile"
		return 0
	fi

	# detect “real” TTY
	if     [ -t 1 ] \
		&& [ -z "${NO_COLOR-}" ] \
		&& [ -n "${TERM-}" ] && [ "$TERM" != dumb ] \
		&& tput colors >/dev/null 2>&1 \
		&& [ "$(tput colors)" -ge 8 ] \
	; then
		USE_COLOR=1
	fi

	if [ "${USE_COLOR-}" ]; then
		# ANSI codes
		esc=$'\033'
		reset="${esc}[0m"
		bold_on="${esc}[1m"   bold_off="${esc}[22m"
		ital_on="${esc}[3m"   ital_off="${esc}[23m"
		code_on="${esc}[96m"  code_off="${reset}"
		quote_on="${esc}[90m" quote_off="${reset}"
		bullet_on="${esc}[32m" bullet_off="${reset}"
		hdr1_on="${esc}[95m"  hdr2_on="${esc}[94m"  hdr3_on="${esc}[92m"
		hdr_off="${reset}"

		sed -E \
		-e "s/^###### (.*)/${hdr1_on}\1${hdr_off}/" \
		-e "s/^##### (.*)/${hdr1_on}\1${hdr_off}/" \
		-e "s/^#### (.*)/${hdr2_on}\1${hdr_off}/" \
		-e "s/^### (.*)/${hdr2_on}\1${hdr_off}/" \
		-e "s/^## (.*)/${hdr3_on}\1${hdr_off}/" \
		-e "s/^# (.*)/${hdr3_on}\1${hdr_off}/" \
		-e "s/^([[:space:]]*)> +(.*)/\1${quote_on}> ${quote_off}\2/" \
		-e "s/^([[:space:]]*)([0-9]+)\. +(.*)/\1${bullet_on}○ ${bullet_off}\3/" \
		-e "s/^([[:space:]]*)[-*] +(.*)/\1${bullet_on}• ${bullet_off}\2/" \
		-e "s/\*\*([^*]+)\*\*/${bold_on}\1${bold_off}/g" \
		-e "s/_([^_]+)_/${ital_on}\1${ital_off}/g" \
		-e "s/\`([^\`]+)\`/${code_on}\1${code_off}/g" \
		-e '/^[[:space:]]*\|?[-:]+(\|[-:]+)+\|?[[:space:]]*$/d'
	else
		sed -E \
		-e 's/^#{1,6} //g' \
		-e 's/^([[:space:]]*)> +(.*)/\1\2/' \
		-e 's/^([[:space:]]*)([0-9]+)\. +(.*)/\1- \3/' \
		-e 's/^([[:space:]]*)[-*] +(.*)/\1- \2/' \
		-e 's/\*\*([^*]+)\*\*/\1/g' \
		-e 's/_([^_]+)_/\1/g' \
		-e 's/\`([^`]+)\`/\1/g' \
		-e '/^[[:space:]]*\|?[-:]+(\|[-:]+)+\|?[[:space:]]*$/d'
	fi | column -s '|' -t
}


##
##
##		DistroLocalTools
##
##
DistroLocalTools(){
	local MDSC_CMD='DistroLocalTools'
	[ -z "$MDSC_DETAIL" ] || echo "> $MDSC_CMD" $MDSC_NO_CACHE $MDSC_NO_INDEX "$@" >&2

	set -e

	while true ; do
		case "$1" in
			--*-config-option)
				. "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/LocalTools.Config.include"
				return 0
			;;
			--manager)
				## The console's manager screen: the shared start of the sibling consoles (LocalTools.InternManager.include).
				. "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/manager/LocalTools.InternManager.include"
				return $?
			;;
			--manager-*)
				## The manager operations of the screen this console starts, answered by .local (LocalTools.Manager.include).
				. "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/manager/LocalTools.Manager.include"
				return $?
			;;
			--make-*)
				. "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/LocalTools.Make.include"
				return $?
			;;
			--init-distro-workspace)
				shift
				return 0
			;;
			--install-distro-*)
				# installs go to this workspace's own '.local', whatever origin the console runs its tools from
				local MDLT_ORIGIN="$MMDAPP/.local"
				local cmds peopleFrom=console
				## data of the agents may hold people, and a console that is named beside them would open what they closed
				[ ! -d "$MMDAPP/.local/agents" ] && [ ! -d "$MMDAPP/.local/.agents" ] || peopleFrom=myx.distro-agents
				cmds+="$(
					# echo '. "$( myx.common which lib/prefix )"'' ## included statically above
					# echo '. "$( myx.common which git/clonePull )"'' ## included statically above
					echo
					echo 'set -e'
					echo "export MMDAPP='$MMDAPP'"
					echo "export MDLT_ORIGIN='${MDLT_ORIGIN:-$MMDAPP/.local}'"
					echo 'export MYX_GIT_CLONE_PULL_ON_CONFLICT="discard" # installed copies are distributions: local edits are illegal, never kept'
					echo 'installJobs="" installFailed=""'
					echo
					echo 'set +e # for pulls (when no changes)'
					echo 'Prefix -o "os-myx.common" GitClonePull "$MDLT_ORIGIN/myx/myx.common/os-myx.common" "git@github.com:myx/os-myx.common.git" & installJobs="$installJobs $!"'
					echo 'Prefix -o "distro-.local" GitClonePull "$MDLT_ORIGIN/myx/myx.distro-.local/" "git@github.com:myx/myx.distro-.local.git" & installJobs="$installJobs $!"'
					echo 'set -e'
					echo
					echo 'touch "$MMDAPP/.local/MDLT.settings.env" # make sure workspace env file exists'
					echo 'export MYXROOT="$MDLT_ORIGIN/myx/myx.common/os-myx.common/host/tarball/share/myx.common"'
					echo 'export PATH="$MDLT_ORIGIN/myx/myx.common/os-myx.common/host/tarball/bin:$PATH"'
				)"

				while true ; do
					case "$1" in
						--install-distro-remote)
							shift
							cmds+="$(
								echo
								echo 'Prefix -o "distro-remote" GitClonePull "$MDLT_ORIGIN/myx/myx.distro-remote/" "git@github.com:myx/myx.distro-remote.git" & installJobs="$installJobs $!"'
								echo 'mkdir -p "$MMDAPP/remote" # make sure `remote` directory exists'
							)"
						;;
						--install-distro-agents)
							shift
							cmds+="$(
								echo
								echo 'Prefix -o "distro-agents" GitClonePull "$MDLT_ORIGIN/myx/myx.distro-agents/" "git@github.com:myx/myx.distro-agents.git" & installJobs="$installJobs $!"'
								echo 'mkdir -p "$MMDAPP/.local/agents" # make sure `agents` data directory exists'
								echo 'mkdir -p "$MMDAPP/.local/.agents" # make sure agents config scope directory exists'
							)"
						;;
						--install-distro-deploy)
							shift
							cmds+="$(
								echo
								echo 'Prefix -o "distro-system" GitClonePull "$MDLT_ORIGIN/myx/myx.distro-system/" "git@github.com:myx/myx.distro-system.git" & installJobs="$installJobs $!"'
								echo 'Prefix -o "distro-deploy" GitClonePull "$MDLT_ORIGIN/myx/myx.distro-deploy/" "git@github.com:myx/myx.distro-deploy.git" & installJobs="$installJobs $!"'
								echo 'Prefix -o "libs: xz pack" GitClonePull "$MDLT_ORIGIN/lib/lib.tukaani-xz-java/" "git@github.com:myx-distro-libs/lib.tukaani-xz-java.git" & installJobs="$installJobs $!"'
								echo 'Prefix -o "libs: commons" GitClonePull "$MDLT_ORIGIN/lib/lib.apache-commons-compress/" "git@github.com:myx-distro-libs/lib.apache-commons-compress.git" & installJobs="$installJobs $!"'
								echo 'mkdir -p "$MMDAPP/distro" # make sure `distro` directory exists'
								echo 'touch "$MMDAPP/.local/MDSC.deploy.settings.env" # make sure workspace deploy env file exists'
							)"
						;;
						--install-distro-source)
							shift
							cmds+="$(
								echo
								echo 'Prefix -o "distro-system" GitClonePull "$MDLT_ORIGIN/myx/myx.distro-system/" "git@github.com:myx/myx.distro-system.git" & installJobs="$installJobs $!"'
								echo 'Prefix -o "distro-source" GitClonePull "$MDLT_ORIGIN/myx/myx.distro-source/" "git@github.com:myx/myx.distro-source.git" & installJobs="$installJobs $!"'
								echo 'mkdir -p "$MMDAPP/source" # make sure `source` directory exists'
								echo 'touch "$MMDAPP/.local/MDSC.source.settings.env" # make sure workspace deploy env file exists'
							)"
						;;
						--install-distro-.local)
							shift
							cmds+="$(
								echo
								echo 'mkdir -p "$MMDAPP/.local" # make sure .local directory exists'
							)"
						;;
						'')
							if [ -z "$cmds" ] ; then
								echo "$MDSC_CMD: ⛔ ERROR: nothing to install, check arguments" >&2
								set +e ; return 1
							fi
							cmds+="$(
								echo
								echo 'set -e # after pulls'
								echo
								echo 'for installJob in $installJobs ; do wait "$installJob" || installFailed="true" ; done'
								echo '[ -z "$installFailed" ] || { echo "⛔ ERROR: a clone or pull above failed" >&2 ; exit 1 ; }'
								echo
								echo 'DistroLocalTools --make-workspace-integrations'
								echo '[ -f "$MMDAPP/.local/people-from" ] || echo '"$peopleFrom"' > "$MMDAPP/.local/people-from" # who gives the people of this workspace'
							)"
							break
						;;
						*)
							echo "$MDSC_CMD: ⛔ ERROR: invalid option: $1" >&2
							set +e ; return 1
						;;
					esac
				done

				cmds="$( awk '!$0 || $1 == "set" || !seen[$0]++' <<< "$cmds" )"

				printf "\n$MDSC_CMD: Will execute: \n%s\n\n" "$( sed 's|^|    |' <<< "$cmds" )" >&2

				( eval "$cmds" ) & wait $! || { set +e ; return 1 ; }

				return 0
			;;
			--uninstall-distro-*)
				## The mirror of --install-distro-*: the installed copy of a toolset is removed from `.local/myx`, with the console command
				## the install made for it. The workspace's data (`source`, `distro`, `agents`, the settings) is never touched. `.local` is the
				## base that installs the rest and `system` is shared by source and deploy: neither is uninstalled by itself.
				local uninstallName uninstallDir uninstallLauncher uninstallPeople=""
				{ IFS= read -r uninstallPeople < "$MMDAPP/.local/people-from" ; } 2> /dev/null || :
				case " $* " in
					*" --uninstall-distro-${uninstallPeople#myx.distro-} "*)
						echo "$MDSC_CMD: ⛔ ERROR: --uninstall-distro-${uninstallPeople#myx.distro-}: $uninstallPeople gives the people of this workspace. Name another with --people-from first -- nothing was removed" >&2
						set +e ; return 1
					;;
				esac
				while true ; do
					case "$1" in
						--uninstall-distro-remote|--uninstall-distro-deploy|--uninstall-distro-source|--uninstall-distro-agents)
							uninstallName="${1#--uninstall-distro-}"
							shift
							uninstallDir="$MMDAPP/.local/myx/myx.distro-$uninstallName"
							uninstallLauncher="$MMDAPP/Distro$( printf '%s' "${uninstallName:0:1}" | tr '[:lower:]' '[:upper:]' )${uninstallName:1}Console.sh"
							if [ ! -d "$uninstallDir" ] ; then
								echo "$MDSC_CMD: ⛔ ERROR: --uninstall-distro-$uninstallName: myx.distro-$uninstallName is not installed in this workspace (no $uninstallDir) -- nothing was removed" >&2
								set +e ; return 1
							fi
							rm -rf -- "$uninstallDir" || { echo "$MDSC_CMD: ⛔ ERROR: --uninstall-distro-$uninstallName: $uninstallDir could not be removed" >&2 ; set +e ; return 1 ; }
							[ ! -f "$uninstallLauncher" ] || rm -f -- "$uninstallLauncher"
							echo "$MDSC_CMD: removed $uninstallDir" >&2
						;;
						--uninstall-distro-.local|--uninstall-distro-system)
							echo "$MDSC_CMD: ⛔ ERROR: $1: this subsystem is not uninstalled by itself: .local installs the rest, and system is shared by source and deploy -- nothing was removed" >&2
							set +e ; return 1
						;;
						'')
							break
						;;
						*)
							echo "$MDSC_CMD: ⛔ ERROR: invalid option: $1" >&2
							set +e ; return 1
						;;
					esac
				done
				return 0
			;;
			--upgrade-installed-tools)
				shift
				# what this workspace has installed in its own '.local', whatever origin the console runs its tools from
				local MDLT_ORIGIN="$MMDAPP/.local"
				DistroLocalTools $(
					for distroItem in "deploy" "source" "remote" "agents" ; do
						[ -d "$MDLT_ORIGIN/myx/myx.distro-$distroItem/sh-scripts" ] || continue
						printf ' --install-distro-%s' "$distroItem"
					done
				) || { set +e ; return 1 ; }
				return 0
			;;
			--people-from)
				. "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/LocalTools.PeopleFrom.include"
				return $?
			;;
			--install-embedded-python)
				shift
				. "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/python/LocalTools.EmbeddedPython.include"
				return $?
			;;
			--help-install-unix-bare)
				(
					# . "$( myx.common which lib/catMarkdown )" ## included statically above
					CatMarkdown "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/help/Help.DistroLocalTools-install-unix-bare.help.md" >&2
				)
				return 0
			;;
			--help|--help-syntax)
				. "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/help/Help.DistroLocalTools.include"
				return 0
			;;
			--verbose)
				shift
				export MDSC_DETAIL="true"
				continue
			;;
			*)
				echo "$MDSC_CMD: ⛔ ERROR: invalid option: $1" >&2
				set +e ; return 1
			;;
		esac
	done
}

case "$0" in
	*/myx/myx.distro-.local/sh-scripts/DistroLocalTools.fn.sh)

		if [ -z "$1" ] || [ "$1" = "--help" ] ; then
			if [ -z "$1" ] || [ ! -f "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/help/Help.DistroLocalTools.help.md" ] ; then
				echo "📘 syntax: DistroLocalTools.fn.sh --install-distro-source" >&2
				echo "📘 syntax: DistroLocalTools.fn.sh --install-distro-deploy" >&2
				echo "📘 syntax: DistroLocalTools.fn.sh --install-distro-remote" >&2
				echo "📘 syntax: DistroLocalTools.fn.sh --install-distro-agents" >&2
			else
				DistroLocalTools "${1:-"--help-syntax"}"
			fi
			exit 1
		fi

		set -e
		DistroLocalTools "$@"
	;;
esac
