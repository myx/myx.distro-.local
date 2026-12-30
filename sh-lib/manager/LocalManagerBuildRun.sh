#!/usr/bin/env bash
## LocalManagerBuildRun.sh ingest|index|distro -- the program of a task that --manager-build-start puts on the line `build`.
## Runs the command of that way, found on PATH. A build goes on after a builder that failed and ends well, so this asks
## for the problems that stand then, prints them last, and ends with a failure where there is one.
[ -z "${LC_ALL:-}" ] || { LANG="$LC_ALL" ; export LANG ; unset LC_ALL ; } ; LC_COLLATE=C ; export LC_COLLATE
set -e

case "$1" in
	ingest) exec DistroSourcePrepare.fn.sh --ingest-distro-index-from-source ;;
	index) BuildCachedFromSource.fn.sh ; buildStages="cached" ;;
	distro) BuildDistroFromSource.fn.sh ; buildStages="cached output image" ;;
	*) echo "⛔ ERROR: LocalManagerBuildRun.sh: syntax is LocalManagerBuildRun.sh ingest|index|distro" >&2 ; exit 1 ;;
esac
buildProblems="$( for buildStage in $buildStages ; do DistroBuildProblems.fn.sh --print "$buildStage" 2>&1 ; done )"
[ -n "$buildProblems" ] || exit 0
printf '⛔ ERROR: the build went to its end, and this is still wrong:\n%s\n' "$buildProblems" >&2
exit 1
