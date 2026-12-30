#!/usr/bin/env bash
## Offline check of the record that names who gives the people of a workspace: an install writes it once, `console` only where the
## agents have left no data, an uninstall of the package it names is refused, and a change needs the name typed at a terminal.
## GitClonePull and Prefix are stubs, so nothing is pulled.
set -u

rigHere="$( cd "$( dirname "$0" )" && pwd -P )" || exit 1
rigScript="${rigHere%/sh-test}/sh-scripts/DistroLocalTools.fn.sh"
[ -f "$rigScript" ] || { echo "⛔ ERROR: no script at $rigScript -- refusing to report a result" >&2 ; exit 1 ; }
rigWork="$( mktemp -d "$MMDAPP/.local/temp/local-tools-people-check.XXXXXX" )" || exit 1
trap 'rm -rf -- "$rigWork"' EXIT

rigPass=0
rigFail=0
rigCheck(){
	if [ "$2" = "$3" ] ; then
		rigPass=$(( rigPass + 1 ))
		printf '  PASS  %s\n' "$1"
	else
		rigFail=$(( rigFail + 1 ))
		printf '  FAIL  %s\n        expected: %s\n        actual:   %s\n' "$1" "$3" "$2"
	fi
}

rigShare="$rigWork/share"
mkdir -p "$rigWork/home" "$rigShare/bin/git" "$rigShare/bin/lib" "$rigShare/share/myx.common/bin/lib" || exit 1
printf '%s\n' 'GitClonePull(){ [ -z "${RIG_PULL_FAILS:-}" ] ; }' > "$rigShare/bin/git/clonePull.Common"
printf '%s\n' 'Prefix(){ shift 2 ; "$@" ; }' > "$rigShare/bin/lib/prefix.Common"
: > "$rigShare/share/myx.common/bin/lib/catMarkdown.Common"

rigMake(){ ## workspace: with the base installed
	rigApp="$rigWork/$1"
	mkdir -p "$rigApp/.local/myx/myx.distro-.local/sh-lib" || exit 1
	printf '%s\n' ':' > "$rigApp/.local/myx/myx.distro-.local/sh-lib/LocalTools.Make.include"
}
rigTools(){ ## the words of the local tools, run in $rigApp: the exit status, and the last line of the reason
	rigSaid="$( cd "$rigApp" && env -i ${rigFails:+RIG_PULL_FAILS=1} HOME="$rigWork/home" PATH=/usr/bin:/bin:/usr/sbin:/sbin MMDAPP="$rigApp" MDLT_ORIGIN="${rigHere%/myx/myx.distro-.local/sh-test}" \
		MYXROOT="$rigShare" ${rigTyped:+python3 "$rigHere/LocalToolsPeopleFromTerminal.py" "$rigTyped"} bash "$rigScript" "$@" 2>&1 < /dev/null )"
	rigStatus=$?
	rigSaid="${rigSaid//$'\r'/}" rigSaid="${rigSaid##*$'\n'}"
}
rigRecord(){ cat "$rigApp/.local/people-from" 2> /dev/null || echo none ; }
rigTyped="" rigFails=""

echo "-- 1. an install writes the record --"
rigMake bare ; rigTools --install-distro-source
rigCheck 'a workspace with no data of the agents names its console' "$rigStatus $( rigRecord )" '0 console'
rigMake first ; rigTools --install-distro-agents
rigCheck 'the first install of the agents switches nothing' "$rigStatus $( rigRecord )" '0 console'
rigMake team ; mkdir -p "$rigApp/.local/agents" ; rigTools --install-distro-source
rigCheck 'where the agents have data the record names them, whatever is installed' "$rigStatus $( rigRecord )" '0 myx.distro-agents'
rigMake settings ; mkdir -p "$rigApp/.local/.agents" ; rigTools --install-distro-source
rigCheck 'so it is where only settings of the agents are there' "$rigStatus $( rigRecord )" '0 myx.distro-agents'
rigMake kept ; mkdir -p "$rigApp/.local/agents" ; echo console > "$rigApp/.local/people-from" ; rigTools --install-distro-agents
rigCheck 'a record that stands is kept' "$rigStatus $( rigRecord )" '0 console'
rigMake broken ; rigFails=1 ; rigTools --install-distro-source ; rigFails=""
rigCheck 'an install that failed writes none' "$rigStatus $( rigRecord )" '1 none'

echo "-- 2. an uninstall of the package it names --"
rigMake holder ; mkdir -p "$rigApp/.local/myx/myx.distro-agents" "$rigApp/.local/myx/myx.distro-source" ; echo myx.distro-agents > "$rigApp/.local/people-from"
rigTools --uninstall-distro-agents
rigCheck 'it is refused, and the package stays' "$rigStatus $( [ -d "$rigApp/.local/myx/myx.distro-agents" ] && echo there ) ${rigSaid#*ERROR: }" '1 there --uninstall-distro-agents: myx.distro-agents gives the people of this workspace. Name another with --people-from first -- nothing was removed'
rigTools --uninstall-distro-source
rigCheck 'another package goes' "$rigStatus $( [ -d "$rigApp/.local/myx/myx.distro-source" ] || echo gone )" '0 gone'

mkdir -p "$rigApp/.local/myx/myx.distro-source" ; rigTools --uninstall-distro-source --uninstall-distro-agents
rigCheck 'named beside others it refuses them all, and nothing goes' "$rigStatus $( ls "$rigApp/.local/myx" | tr '\n' ' ' )" '1 myx.distro-.local myx.distro-agents myx.distro-source '

echo "-- 3. a change of the record --"
rigTools --people-from
rigCheck 'the record is read' "$rigStatus $rigSaid" '0 myx.distro-agents'
rigTools --people-from console
rigCheck 'with no terminal nothing changes' "$rigStatus $( rigRecord ) ${rigSaid#*ERROR: }" '1 myx.distro-agents --people-from: the owner confirms this change at a terminal -- nothing was changed'
rigTyped=yes ; rigTools --people-from console
rigCheck 'another word than the name changes nothing' "$rigStatus $( rigRecord ) ${rigSaid#*ERROR: }" '1 myx.distro-agents --people-from: not confirmed -- nothing was changed'
rigTyped=console ; rigTools --people-from console
rigCheck 'the name typed at a terminal changes it' "$rigStatus $( rigRecord )" '0 console'
rigTyped=myx.distro-other ; rigTools --people-from myx.distro-other
rigCheck 'a package that is not installed is refused' "$rigStatus $( rigRecord ) ${rigSaid#*ERROR: }" '1 console --people-from: myx.distro-other is not installed in this workspace -- nothing was changed'
rigTyped=../.. ; rigTools --people-from ../..
rigCheck 'a name that is a path is refused' "$rigStatus $( rigRecord ) ${rigSaid#*ERROR: }" '1 console --people-from: syntax is [console|<package>]'
rigTyped="" ; rigMake empty ; rigTools --people-from
rigCheck 'with no record it says so, and fails' "$rigStatus ${rigSaid#*ERROR: }" '1 --people-from: no record says who gives the people of this workspace'

[ "$rigFail" -eq 0 ] || { printf '⛔ LOCAL TOOLS PEOPLE FROM CHECK FAILED: %d of %d\n' "$rigFail" "$(( rigPass + rigFail ))" ; exit 1 ; }
printf 'LOCAL_TOOLS_PEOPLE_FROM: OK (%d checks, offline)\n' "$rigPass"
