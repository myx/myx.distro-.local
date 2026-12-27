#!/usr/bin/env bash
## Offline check: --upgrade-installed-tools upgrades what this workspace has installed in its own .local, and pulls into
## that .local only, whatever console origin the caller holds. Red: an absolute console origin (another tree) listed the
## toolsets of that tree, and the pulls landed in it. GitClonePull and Prefix are stubs that log their target.
set -u

rigHere="$( cd "$( dirname "$0" )" && pwd -P )" || exit 1
rigScript="${rigHere%/sh-test}/sh-scripts/DistroLocalTools.fn.sh"
[ -f "$rigScript" ] || { echo "⛔ ERROR: no script at $rigScript -- refusing to report a result" >&2 ; exit 1 ; }
rigWork="$( mktemp -d "$MMDAPP/.local/temp/local-tools-upgrade-check.XXXXXX" )" || exit 1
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

rigApp="$rigWork/ws" ; rigOrigin="$rigWork/origin" ; rigShare="$rigWork/share"
mkdir -p "$rigApp/.local/myx/myx.distro-deploy/sh-scripts" "$rigApp/.local/myx/myx.distro-source/sh-scripts" \
	"$rigApp/.local/myx/myx.distro-.local/sh-lib" "$rigWork/home" "$rigShare/bin/git" "$rigShare/bin/lib" "$rigShare/share/myx.common/bin/lib" || exit 1
for rigItem in deploy source remote agents .local ; do mkdir -p "$rigOrigin/myx/myx.distro-$rigItem/sh-scripts" || exit 1 ; done
printf '%s\n' 'GitClonePull(){ printf "%s\n" "${1%/}" >> "$RIG_PULL_LOG" ; }' > "$rigShare/bin/git/clonePull.Common"
printf '%s\n' 'Prefix(){ shift 2 ; "$@" ; }' > "$rigShare/bin/lib/prefix.Common"
: > "$rigShare/share/myx.common/bin/lib/catMarkdown.Common"
printf '%s\n' 'echo "rig: workspace integrations" >&2' > "$rigApp/.local/myx/myx.distro-.local/sh-lib/LocalTools.Make.include"

rigOut="$( cd "$rigApp" && env -i HOME="$rigWork/home" PATH=/usr/bin:/bin:/usr/sbin:/sbin MMDAPP="$rigApp" MDLT_ORIGIN="$rigOrigin" \
	MDLC_INMODE="$rigOrigin" MYXROOT="$rigShare" RIG_PULL_LOG="$rigWork/pulls" bash "$rigScript" --upgrade-installed-tools 2>&1 )"
rigStatus=$?
rigCheck 'the upgrade passes' "$rigStatus" 0
rigCheck 'every pull lands in the own .local' "$( grep -v -c "^$rigApp/.local/" "$rigWork/pulls" 2> /dev/null || : )" 0
rigCheck 'the installed toolsets are upgraded, and no other' "$( sed -n "s|^$rigApp/.local/myx/myx.distro-||p" "$rigWork/pulls" 2> /dev/null | sort -u | tr '\n' ' ' )" '.local deploy source system '
rigCheck 'the workspace integrations ran' "$( printf '%s\n' "$rigOut" | grep -c 'rig: workspace integrations' || : )" 1

[ "$rigFail" -eq 0 ] || { printf '⛔ LOCAL TOOLS UPGRADE CHECK FAILED: %d of %d\n' "$rigFail" "$(( rigPass + rigFail ))" ; exit 1 ; }
printf 'LOCAL_TOOLS_UPGRADE: OK (%d checks, offline)\n' "$rigPass"
