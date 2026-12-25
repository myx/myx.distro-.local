#!/usr/bin/env awk -f
# ^^^ for syntax checking in the editor only

## LocalToolsPlacesSourceRows.awk -- the shared directories registry and each root's own registry, one pass and one
## getline a root, never one awk fork a root. Reads the shared registry (stdin), and for each root path it names reads
## that root's own directories.registry; a root with none falls back to the shared row that named it.
## -v ws=<workspace>  the workspace whose own rows the caller already printed, left out of the roots.
BEGIN {
	FS = "\t" ; OFS = "\t" ; ws = ENVIRON["MDAT_PLACES_WS"]
}
NF >= 2 && $2 ~ /^\// && $2 != ws && !( $2 in rootSeen ) { rootSeen[$2] = 1 ; rootList[++rootN] = $2 }
NF >= 2 && $2 ~ /^\// && $2 != ws { if ( $2 in sharedName ) sharedName[$2] = sharedName[$2] "\n" $1 ; else sharedName[$2] = $1 }
END {
	for ( rootAt = 1 ; rootAt <= rootN ; rootAt++ ) {
		rootPath = rootList[rootAt] ; rootGot = 0
		while ( ( getline rootLine < ( rootPath "/.local/agents/directories.registry" ) ) > 0 ) {
			rootGot = 1 ; rootNf = split( rootLine, rootField, "\t" )
			if ( rootNf >= 5 ) print rootField[1], rootField[2], rootField[3], rootField[4], rootPath, rootField[5], "other"
		}
		close( rootPath "/.local/agents/directories.registry" )
		if ( rootGot == 0 ) {
			own = rootPath ; sub( /.*\//, "", own )
			rootCount = split( sharedName[rootPath], rootNameList, "\n" )
			for ( nameAt = 1 ; nameAt <= rootCount ; nameAt++ ) {
				if ( rootNameList[nameAt] == own ) print rootNameList[nameAt], "workspace", "read-write", rootPath, rootPath, "workspace", "other"
				else print rootNameList[nameAt], "-", "-", "-", rootPath, "-", "other"
			}
		}
	}
}
