#!/usr/bin/env awk -f
# ^^^ for syntax checking in the editor only

## LocalToolsPlacesWorkspaceRoots.awk -- candidate roots on stdin, one per line; prints each workspace root once, in the order given.
## Takes ENVIRON MDAT_ROOTS_ASKING (the asking workspace) and -v rootsMode (with-rig keeps the other workspaces of its rig).
BEGIN {
	askingRoot = ENVIRON["MDAT_ROOTS_ASKING"] ; scratchMark = "/.local/agents/scratch/" ; rigPrefix = "" ; scratchAt = 0
	## the innermost scratch folder names the rig: an outer one may hold the whole test run
	while ( ( nextAt = index( substr( askingRoot, scratchAt + 1 ), scratchMark ) ) > 0 ) { scratchAt += nextAt ; }
	if ( rootsMode == "with-rig" && scratchAt > 0 ) {
		split( substr( askingRoot, scratchAt + length( scratchMark ) ), rigPart, "/" )
		if ( rigPart[1] != "" && rigPart[2] != "" ) { rigPrefix = substr( askingRoot, 1, scratchAt + length( scratchMark ) - 1 ) rigPart[1] "/" rigPart[2] "/" ; }
	}
}
{ sub( /\/+$/, "" ) ; }
$0 == "" || ( $0 in seenRoot ) || index( $0, "/.local/agents/spawned/" ) > 0 { next ; }
index( $0, scratchMark ) > 0 && ( rigPrefix == "" || index( $0 "/", rigPrefix ) != 1 ) { next ; }
{ seenRoot[$0] = 1 ; print ; }
