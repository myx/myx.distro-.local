#!/usr/bin/env bash
## Offline check of the tooling commands that the local, source, deploy and remote consoles list, `--manager-command-list`, and of the help of one, `--manager-help-read`.
## It runs on a made-up workspace whose index names the commands of a project, and once with the base alone installed, where no project has any.
set -u

rigHere="$( cd "$( dirname "$0" )" && pwd -P )" || exit 1
rigPackage="${rigHere%/sh-test}"
rigFamily="${rigPackage%/*}"
[ -f "$rigPackage/sh-lib/manager/LocalTools.ManagerManual.include" ] || { echo "⛔ ERROR: no reader of the commands in $rigPackage -- refusing to report a result" >&2 ; exit 1 ; }
rigWork="$( mktemp -d "$MMDAPP/.local/temp/local-tools-commands-check.XXXXXX" )" || exit 1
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

rigApp="$rigWork/app"
rigProject="$rigApp/source/rig/farm"
mkdir -p "$rigWork/home" "$rigApp/.local" "$rigProject/sh-scripts" "$rigProject/sh-lib/help" "$rigWork/bare/myx" || exit 1
printf '#!/bin/sh\necho ran\n' > "$rigProject/sh-scripts/JumpRig.fn.sh"
chmod +x "$rigProject/sh-scripts/JumpRig.fn.sh"
printf '%s\n' 'echo "📘 syntax: JumpRig.fn.sh <host>" >&2' > "$rigProject/sh-lib/help/Help.JumpRig.include"
printf '%s\n' 'Jumps to a host.' > "$rigProject/sh-lib/help/Help.JumpRig.help.md"
printf 'rig/farm JumpRig %s\n' "$rigProject/sh-scripts" > "$rigApp/.local/distro-commands.txt"
cp -R "$rigPackage" "$rigWork/bare/myx/myx.distro-.local" || exit 1

rigRun(){ ## the folder that holds `myx`, the console, its words: what it printed, and the exit status
	rigSaid="$( cd "$rigApp" && env -i HOME="$rigWork/home" PATH=/usr/bin:/bin:/usr/sbin:/sbin MMDAPP="$rigApp" MDLT_ORIGIN="$1" MDLT_OPTION="--run-from-path $1" \
		bash "$1/myx/myx.distro-$2/sh-scripts/Distro$3Tools.fn.sh" "${@:4}" 2> "$rigWork/err" < /dev/null )"
	rigStatus=$?
}
rigFileOf(){ awk -F '\t' -v commandName="$1" '$1 == commandName { print $2 ; }' <<< "$rigSaid" ; }

for rigConsole in ".local Local" "source Source" "deploy Deploy" "remote Remote" ; do
	read -r rigSubsystem rigTitle <<< "$rigConsole"
	[ -d "$rigFamily/myx.distro-$rigSubsystem" ] || { rigCheck "the $rigSubsystem console is there to be asked" no yes ; continue ; }
	rigRun "${rigFamily%/myx}" "$rigSubsystem" "$rigTitle" --manager-command-list
	rigCheck "the $rigSubsystem console lists a command of the family and one of a project, each with its file" \
		"$rigStatus $( rigFileOf DistroLocalTools.fn.sh ) $( rigFileOf JumpRig.fn.sh )" "0 $rigPackage/sh-scripts/DistroLocalTools.fn.sh $rigProject/sh-scripts/JumpRig.fn.sh"
	rigRun "${rigFamily%/myx}" "$rigSubsystem" "$rigTitle" --manager-help-read JumpRig.fn.sh
	rigCheck "and reads the help of one, which it never runs" "$rigStatus $rigSaid" "0 📘 syntax: JumpRig.fn.sh <host>"$'\n'"Jumps to a host."
done
rigRun "${rigFamily%/myx}" .local Local --manager-help-read NoSuchRig.fn.sh
rigCheck "a command there is not is refused by its name" "$rigStatus $rigSaid $( grep -c 'no tooling command of that name: NoSuchRig.fn.sh' "$rigWork/err" )" "1  1"

rigRun "$rigWork/bare" .local Local --manager-command-list
rigCheck "with the base alone installed its own commands are listed, and nothing fails" \
	"$rigStatus $( rigFileOf DistroLocalTools.fn.sh ) $( rigFileOf JumpRig.fn.sh ) $( grep -c 'not found\|No such file' "$rigWork/err" )" "0 $rigWork/bare/myx/myx.distro-.local/sh-scripts/DistroLocalTools.fn.sh  0"
rigRun "$rigWork/bare" .local Local --manager-help-read DistroLocalTools.fn.sh
rigCheck "and their help is read" "$rigStatus $( grep -c 'manager-command-list\|syntax: DistroLocalTools' <<< "$rigSaid" | awk '{ print ( $1 > 0 ? "some" : "none" ) ; }' )" "0 some"

[ "$rigFail" = 0 ] || { echo "LOCAL_TOOLS_COMMANDS: FAILED ($rigFail of $(( rigPass + rigFail )))" ; exit 1 ; }
echo "LOCAL_TOOLS_COMMANDS: OK ($rigPass checks, offline)"
