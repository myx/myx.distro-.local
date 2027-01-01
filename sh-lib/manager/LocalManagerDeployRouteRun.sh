#!/usr/bin/env bash
## LocalManagerDeployRouteRun.sh <router project> <file> <plan> -- the program of a task that --manager-deploy-route-apply puts on the line `deploy`.
## Applies the file to that router by DeployRouting.fn.sh, found on PATH, and keeps it as the last one applied from here. An error that the command tells fails the task, whatever its status.
[ -z "${LC_ALL:-}" ] || { LANG="$LC_ALL" ; export LANG ; unset LC_ALL ; } ; LC_COLLATE=C ; export LC_COLLATE

runFolder="$MMDAPP/output/deploy/$1"
if ! cmp -s "$MMDAPP/source/$2" "$runFolder/route-asked.$3.json" ; then
	echo "⛔ ERROR: $2 is not the file that was shown when the apply was asked for, or it was applied already -- nothing is applied" >&2
	exit 1
fi
DeployRouting.fn.sh --project "$1" "$2" 2>&1 | awk '{ print ; fflush() ; } /⛔ ERROR:/ { toldError = 1 ; } END { exit toldError ; }'
runStatus="${PIPESTATUS[*]}"
if [ "$runStatus" != "0 0" ] ; then
	echo "⛔ ERROR: the routing of $1 was not applied" >&2
	exit 1
fi
if ! cmp -s "$MMDAPP/source/$2" "$runFolder/route-asked.$3.json" ; then
	echo "⛔ ERROR: $2 changed while it was applied, so what the router took is not known: read it again and apply it again" >&2
	exit 1
fi
touch "$runFolder/route-asked.$3.json" && mv -f "$runFolder/route-asked.$3.json" "$runFolder/route-applied.json"
