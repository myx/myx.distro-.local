#!/usr/bin/env bash
## LocalManagerDeployRun.sh <project> sync|exec|full <host>... -- the program of a task that --manager-deploy-start puts on the line `deploy`.
## Runs the deploy, found on PATH, then asks each of its hosts by ssh whether it still answers. It ends as the deploy did: an install step may restart its host.
[ -z "${LC_ALL:-}" ] || { LANG="$LC_ALL" ; export LANG ; unset LC_ALL ; } ; LC_COLLATE=C ; export LC_COLLATE
MDSC_CMD="LocalManagerDeployRun.sh"

runStatus=0
DeployProjectSsh.fn.sh --project "$1" --no-sleep "--prepare-$2" "--deploy-$2" || runStatus=$?
## A function, because the include keeps its names in a `local` scope. What ssh says is left out: the reader of a failed deploy takes such lines for the deploy.
RunHostChecks(){
	. "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/manager/LocalTools.ManagerDeploy.include" --manager-deploy-host-check "$@" 2> /dev/null
}
runChecks="$( RunHostChecks "${@:3}" )" || echo "🙋 WARNING: after the deploy not every host could be asked whether it answers" >&2
printf '%s\n' "$runChecks" | awk -F'\t' '$1 == "host-check" { print ( $3 == "reached" ? "after the deploy " $2 " answers by ssh" : "🙋 WARNING: after the deploy " $2 " gives no answer by ssh" ) ; }'
exit "$runStatus"
