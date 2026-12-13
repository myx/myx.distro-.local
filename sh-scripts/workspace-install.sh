#!/usr/bin/env bash
set -euo pipefail

###############################################################################
#
# This is 'boot' standalone installer script, that allows to bootstrap and install
# any myx.distro workspace project and setup the base system and utilities.
#
# Supported flags:
#   --web-fetch				Download GitHub ZIP & unpack (default)
#   --git-clone				Clone via git
#   --force					Always re-bootstrap even if already present
#   --config-stdin			Read workspace config from stdin
#   --config-file <file>	Use workspace config file specified
#
# Usage:
#   TGT_APP_PATH=…/workspace ./workspace-install.sh [--git-clone|--web-fetch] [--force]
#
# You need to provide workspace config to stdin or as a file path on local filesystem.
# workspace-config is a text file with columns, containing directives for installer.
# First column is {source|remote|deploy|system|.local} and identifies the system and 
# other columns are system-specific directives that installer translates to set of commands,
# installs systems mentioned and then feeds these commands to each respective system's console.
#
# Example of workspace config:
#
#	# Workspace config for: myx/util.workspace-myx.devops
#
#	# Repository roots for source projects:
#	source root lib
#	source root myx
#
#	# Initial list of source projects to pull
#	source pull myx/util.workspace-myx.devops:main:git@github.com:myx/util.workspace-myx.devops.git
#
#	# Executable commands to setup source sub-system
#	source exec Source DistroSourceTools --system-config-option --upsert-if MDLT_CONSOLE_ORIGIN source ""
#	source exec Distro DistroImageSync --all-tasks --execute-source-prepare-pull
#
###############################################################################

: "${TGT_APP_PATH:?⛔ ERROR: TGT_APP_PATH env must be set}"

# ─── 1) PARSE FLAGS ──────────────────────────────────────────────────────────
BOOT_METHOD=--web-fetch
BOOT_UPDATE=0
BOOT_CONFIG=
: "${MDSC_DETAIL:=}"
while [ $# -gt 0 ]; do case "$1" in
	--web-fetch|--git-clone)
		BOOT_METHOD=$1; shift ;;
	--force)
		BOOT_UPDATE=1; shift ;;
	--config-stdin)
		BOOT_CONFIG= ; shift ;;
	--config-file)
		[ $# -gt 1 ] || { echo "⛔) ERROR: workspace-install: $1 needs argument" >&2; exit 1; }
		BOOT_CONFIG=$2 ; shift 2 ;;
	--verbose)
		export MDSC_DETAIL=${MDSC_DETAIL:-true}; shift ;;
	*)
		echo "⛔) ERROR: workspace-install: invalid option: $1" >&2
		exit 1
esac done

# ─── 2) NORMALIZE WORKSPACE ROOT ─────────────────────────────────────────────
MMDAPP="$TGT_APP_PATH"

# expand ‘~’
case "$MMDAPP" in
  "~"*) MMDAPP="$HOME${MMDAPP#\~}" ;;
esac

# make absolute
case "$MMDAPP" in
  /*) ;; 
  *)  MMDAPP="$PWD/$MMDAPP" ;;
esac

MDLT_ORIGIN="$MMDAPP/.local"

export MMDAPP MDLT_ORIGIN
mkdir -p "$MMDAPP"
cd "$MMDAPP"
echo "🫣) workspace-install: Workspace root: $PWD" >&2

# ─── 3) VALIDATE TOOLS FOR CHOSEN BOOT_METHOD ────────────────────────────────
case "$BOOT_METHOD" in

  --git-clone)
	if ! command -v git >/dev/null 2>&1; then
	  echo "⛔) ERROR: workspace-install: git is required for --git-clone" >&2
	  exit 1
	fi
	;;

  --web-fetch)
	# downloader
	if   command -v curl >/dev/null 2>&1; then
		DLOAD_CMD() { curl -fsSL -o "$1" "$2"; }
	elif command -v wget >/dev/null 2>&1; then
		DLOAD_CMD() { wget -q -O "$1" "$2"; }
	elif command -v fetch >/dev/null 2>&1; then
		DLOAD_CMD() { fetch -q -o "$1" "$2"; }
	else
		echo "⛔) ERROR: workspace-install: need curl, wget or fetch" >&2; 
		exit 1
	fi

	# unzipper
	if   command -v unzip  >/dev/null 2>&1; then
	  UNZIP_CMD() { unzip -q "$1" -d "$2"; }
	elif command -v bsdtar >/dev/null 2>&1; then
	  UNZIP_CMD() { bsdtar -C "$2" -x -f "$1"; }
	else
	  echo "⛔) ERROR: workspace-install: need unzip or bsdtar for --web-fetch" >&2
	  exit 1
	fi

	# rsync (we'll use it to sync the fetched archive)
	if ! command -v rsync >/dev/null 2>&1; then
	  echo "⛔) ERROR: workspace-install: rsync is required for --web-fetch" >&2
	  exit 1
	fi
	;;

  *)
	echo "⛔) ERROR: workspace-install: unsupported boot mode: $BOOT_METHOD" >&2
	exit 1
	;;
esac

# ─── 4) CONDITIONAL BOOTSTRAP ────────────────────────────────────────────────
LOCAL_BASE="$MMDAPP/.local/myx"
DISTRO_DIR="$LOCAL_BASE/myx.distro-.local"

if [ "$BOOT_UPDATE" -eq 1 ] || [ ! -d "$LOCAL_BASE" ] || [ ! -f "$DISTRO_DIR/sh-scripts/workspace-install.sh" ] ; then
  echo "📜) workspace-install: → Bootstrapping distro-.local via $BOOT_METHOD" >&2
  mkdir -p "$LOCAL_BASE"

  case "$BOOT_METHOD" in

	--git-clone)
		# mkdir -p ".local/myx" ; ( cd ".local/myx" ; rm -rf "myx.distro-.local" ; git clone git@github.com:myx/myx.distro-.local.git )

		if [ -d "$DISTRO_DIR" ]; then
			echo "🌏) workspace-install: • updating existing clone…" >&2
			git -C "$DISTRO_DIR" fetch --depth=1 origin main \
				&& git -C "$DISTRO_DIR" reset --hard FETCH_HEAD
		else
			echo "🌏) workspace-install: • git clone…" >&2
			git clone --depth=1 \
				https://github.com/myx/myx.distro-.local.git \
				"$DISTRO_DIR" >&2
		fi
	  ;;

	--web-fetch)
		# running in subshell to cleanup it's temp upon arm exit
		(
			TMPBASE="$MMDAPP/.local/temp/boot-web-fetch.XXXXXXXXXX"
			mkdir -p "$MMDAPP/.local/temp"

			# created, used and deleted within this arm only
			WORKTMP=$(mktemp -d "$TMPBASE")
			trap 'rm -rf "$WORKTMP"' EXIT INT TERM

			echo "🌏) workspace-install: • downloading ZIP…" >&2
			DLOAD_CMD "$WORKTMP/boot.zip" "https://github.com/myx/myx.distro-.local/archive/refs/heads/main.zip"

			echo "🗂️) workspace-install: • unpacking ZIP…" >&2
			UNZIP_CMD "$WORKTMP/boot.zip" "$WORKTMP"

			# find the extracted folder (GitHub names it myx.distro-.local-main)
			SRC_DIR=$(find "$WORKTMP" -maxdepth 1 -type d -name 'myx.distro-.local-*' | sed -n 1p)
			[ -n "$SRC_DIR" ] || { echo "⛔) ERROR: workspace-install: failed to locate extracted archive" >&2; exit 1; }

			echo "🔂) workspace-install: • syncing files to $DISTRO_DIR" >&2
			rsync -a --delete "$SRC_DIR"/ "$DISTRO_DIR"/
		)
	  ;;

  esac
fi


# ─── LOAD WORKSPACE CONFIG ────────────────────────────────────────────────────

# supports both: stdin and file specification
CONFIG_CONTENT=$(
  # 1) drop blank lines & comments  
  grep -E -v '^[[:space:]]*($|#)' "${BOOT_CONFIG:-"-"}" |
  # 2) trim leading/trailing space, squeeze inner spaces to one  
  sed \
    -e 's/^[[:space:]]*//' \
    -e 's/[[:space:]]*$//' \
    -e 's/[[:space:]]\{1,\}/ /g' |
  # 3) only keep lines with ≥3 fields (i.e. two spaces)  
  grep -E '^([^[:space:]]+ +){2}.*'
)

# ─── DETECT & INSTALL NEEDED SYSTEMS ─────────────────────────────────────────
INSTALL_SYSTEMS=
for systemName in $(printf '%s\n' "$CONFIG_CONTENT" \
             | awk '$1!~/^#/ && NF {print $1 ; }' \
             | sort -u); do
  # if --force OR the target sub‐directory doesn't exist in source namespace or .local
  if [ "$BOOT_UPDATE" -eq 1 ] || { [ ! -d "$systemName/myx/myx.distro-$systemName/sh-lib" ] && [ ! -d ".local/myx/myx.distro-$systemName/sh-lib" ]; }; then
    INSTALL_SYSTEMS="$INSTALL_SYSTEMS --install-distro-$systemName"
  fi
done

if [ -n "$INSTALL_SYSTEMS" ]; then
  echo "🛠️) workspace-install: DistroLocalTools.fn.sh $INSTALL_SYSTEMS" >&2
  bash .local/myx/myx.distro-.local/sh-scripts/DistroLocalTools.fn.sh $INSTALL_SYSTEMS
fi

## do 'source' commands
{
	ROOT_LIST=$(
		printf '%s\n' "$CONFIG_CONTENT" \
		| awk '/^source[[:space:]]+root[[:space:]]/ { print $3 ; }' \
		| tr '\n' ' '
	)

	# split third field on first two “:”, keeping “url” intact
	REPO_LIST=$(
		printf '%s\n' "$CONFIG_CONTENT" \
		| awk '/^source[[:space:]]+pull[[:space:]]/ { print $3 ; }' \
		| sed -E 's#([^:]+):([^:]+):(.*)#\1\t\3\t\2#' \
		| awk '!x[$0]++'
	) 

	EXEC_CMDS=$(
		printf '%s\n' "$CONFIG_CONTENT" \
		| sed -n -E 's/^source[[:space:]]+exec[[:space:]]+(.+)/\1/p' \
		| while read -r COMMAND_LINE ; do
			echo "echo '🖥️) workspace-install: executing: $COMMAND_LINE' >&2"
			echo "$COMMAND_LINE"
		done
	#	| sed -n -E 's/^source[[:space:]]+exec[[:space:]]+(.+)/Source \1/p'
	)

	# printf 'ROOTS: %s\n' "$ROOT_LIST"
	# printf 'REPOS: %s\n' "$REPO_LIST"
	# printf 'EXECS: %s\n' "$EXEC_CMDS"

	if [ -n "$ROOT_LIST$REPO_LIST$EXEC_CMDS" ]; then
		FULL_CODE="$(

			echo 'set -e'
			echo ': ${MDSC_DETAIL:=true}'

			if [ -n "$ROOT_LIST" ] ; then
				echo "echo '📝) workspace-install: Register namespace roots ($ROOT_LIST)...' >&2"
				echo "Source DistroSourceTools --register-namespace-roots $ROOT_LIST"
			fi

			if [ -n "$REPO_LIST" ] ; then
				echo "echo '⬇️) workspace-install: Pull workspace-initial git repositories...' >&2"
				[ -z "$MDSC_DETAIL" ] || printf '⬇️) workspace-install: initial source list: \n\n%s\n\n' "$REPO_LIST" >&2
				echo "printf '%s\n' $(printf '%q' "$REPO_LIST") | Distro DistroImageSync --execute-from-stdin-repo-list"
			fi

			echo
			echo "$EXEC_CMDS"
			echo

			echo 'echo "✅) workspace-install: All Source Console tasks done." >&2'

		)"

		# printf 'WHOLE: %s\n' "$FULL_CODE"

		printf '%s\n' "$FULL_CODE" | ./DistroSourceConsole.sh --non-interactive
	fi
}

{
	EXEC_CMDS=$(
		printf '%s\n' "$CONFIG_CONTENT" \
		| sed -n -E 's/^agents[[:space:]]+exec[[:space:]]+(.+)/\1/p' \
		| while read -r COMMAND_LINE ; do
			echo "echo '🖥️) workspace-install: executing: $COMMAND_LINE' >&2"
			echo "$COMMAND_LINE"
		done
	)

	# printf 'EXECS: %s\n' "$EXEC_CMDS"

	if [ -n "$EXEC_CMDS" ]; then
		FULL_CODE="$(

			echo 'set -e'
			echo ': ${MDSC_DETAIL:=true}'
			echo
			echo "$EXEC_CMDS"
			echo
			echo 'echo "✅) workspace-install: All AgentsContext tasks done." >&2'

		)"

		# printf 'WHOLE: %s\n' "$FULL_CODE"

		printf '%s\n' "$FULL_CODE" | ./DistroAgentsConsole.sh --non-interactive
	fi
}

## do 'remote' commands
{
	EXEC_CMDS=$(
		printf '%s\n' "$CONFIG_CONTENT" \
		| sed -n -E 's/^remote[[:space:]]+exec[[:space:]]+(.+)/\1/p' \
		| while read -r COMMAND_LINE ; do
			echo "echo '🖥️) workspace-install: executing: $COMMAND_LINE' >&2"
			echo "$COMMAND_LINE"
		done
	)

	# printf 'EXECS: %s\n' "$EXEC_CMDS"

	if [ -n "$EXEC_CMDS" ]; then
		FULL_CODE="$(

			echo 'set -e'
			echo ': ${MDSC_DETAIL:=true}'
			echo
			echo "$EXEC_CMDS"
			echo
			echo 'echo "✅) workspace-install: All Remote Console tasks done." >&2'

		)"

		# printf 'WHOLE: %s\n' "$FULL_CODE"

		printf '%s\n' "$FULL_CODE" | ./DistroRemoteConsole.sh --non-interactive
	fi
}

## do 'deploy' commands
{
	EXEC_CMDS=$(
		printf '%s\n' "$CONFIG_CONTENT" \
		| sed -n -E 's/^deploy[[:space:]]+exec[[:space:]]+(.+)/\1/p' \
		| while read -r COMMAND_LINE ; do
			echo "echo '🖥️) workspace-install: executing: $COMMAND_LINE' >&2"
			echo "$COMMAND_LINE"
		done
	)

	# printf 'EXECS: %s\n' "$EXEC_CMDS"

	if [ -n "$EXEC_CMDS" ]; then
		FULL_CODE="$(

			echo 'set -e'
			echo ': ${MDSC_DETAIL:=true}'
			echo
			echo "$EXEC_CMDS"
			echo
			echo 'echo "✅) workspace-install: All Deploy Console tasks done." >&2'

		)"

		# printf 'WHOLE: %s\n' "$FULL_CODE"

		printf '%s\n' "$FULL_CODE" | ./DistroDeployConsole.sh --non-interactive
	fi
}

## do 'local' commands
{
	EXEC_CMDS=$(
		printf '%s\n' "$CONFIG_CONTENT" \
		| sed -n -E 's/^\.local[[:space:]]+exec[[:space:]]+(.+)/\1/p' \
		| while read -r COMMAND_LINE ; do
			echo "echo '🖥️) workspace-install: executing: $COMMAND_LINE' >&2"
			echo "$COMMAND_LINE"
		done
		echo "Local DistroLocalTools --make-workspace-integrations"
	)

	# printf 'EXECS: %s\n' "$EXEC_CMDS"

	if [ -n "$EXEC_CMDS" ]; then
		FULL_CODE="$(

			echo 'set -e'
			echo ': ${MDSC_DETAIL:=true}'
			echo
			echo "$EXEC_CMDS"
			echo
			echo 'echo "✅) workspace-install: All Local Console tasks done." >&2'

		)"

		# printf 'WHOLE: %s\n' "$FULL_CODE"

		printf '%s\n' "$FULL_CODE" | ./DistroLocalConsole.sh --non-interactive
	fi
}

echo "🏁) workspace-install.sh: Installation finished." >&2
