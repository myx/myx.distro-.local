## LocalManagerDeploySourceChanges.awk -- the source files that differ from the manifest saved at the last deploy started here.
## Reads the current `cksum` manifest on standard input and the saved one from DEPLOY_SOURCE_SNAPSHOT. Prints
## `deploy-file added|changed|removed <path>` for each difference, in the manifest's own order.
##

function manifestPath(manifestLine,    pathText){
	pathText = manifestLine
	sub(/^[^[:space:]]+[[:space:]]+[^[:space:]]+[[:space:]]+/, "", pathText)
	sub(/^\.\//, "", pathText)
	return pathText
}

function manifestValue(manifestLine,    valueFields){
	split(manifestLine, valueFields, /[[:space:]]+/)
	return valueFields[1] " " valueFields[2]
}

BEGIN {
	while ((getline savedLine < ENVIRON["DEPLOY_SOURCE_SNAPSHOT"]) > 0) {
		if (savedLine == "") continue
		savedPath = manifestPath(savedLine)
		if (!(savedPath in savedValue)) savedOrder[++savedOrderCount] = savedPath
		savedValue[savedPath] = manifestValue(savedLine)
	}
}

$0 != "" {
	currentPath = manifestPath($0)
	if (!(currentPath in currentValue)) currentOrder[++currentOrderCount] = currentPath
	currentValue[currentPath] = manifestValue($0)
}

END {
	for (orderAt = 1; orderAt <= savedOrderCount; orderAt++) {
		savedPath = savedOrder[orderAt]
		if (!(savedPath in currentValue)) {
			print "deploy-file\tremoved\t" savedPath
		} else if (currentValue[savedPath] != savedValue[savedPath]) {
			print "deploy-file\tchanged\t" savedPath
		}
	}
	for (orderAt = 1; orderAt <= currentOrderCount; orderAt++) {
		currentPath = currentOrder[orderAt]
		if (!(currentPath in savedValue)) print "deploy-file\tadded\t" currentPath
	}
}
