## LocalManagerDeployChanges.awk -- the plan rows that differ from the plan saved at the last deploy started from here.
## Reads the current plan rows on standard input and the saved rows from DEPLOY_SNAPSHOT. Prints one
## `deploy-change <change> <kind> <what>` row for each added or removed row.
##

function printChange(changeWord, savedLine, lineFields){
	split(savedLine, lineFields, "\t")
	if (lineFields[1] == "deploy-host") {
		changeWhat = "host " lineFields[2]
	} else if (lineFields[1] == "deploy-folder") {
		changeWhat = "folder " lineFields[2] " -> " lineFields[3] " (from " lineFields[4] ")"
	} else if (lineFields[1] == "deploy-step") {
		changeWhat = "step " lineFields[2] " (from " lineFields[3] ")"
	} else if (lineFields[1] == "deploy-setting") {
		changeWhat = "setting " lineFields[2] " " lineFields[3] " (from " lineFields[4] ")"
	} else {
		return
	}
	changeKind = lineFields[1]
	sub(/^deploy-/, "", changeKind)
	changeRows[++changeCount] = "deploy-change\t" changeWord "\t" changeKind "\t" changeWhat
}

BEGIN {
	FS = "\t"
	while ((getline savedLine < ENVIRON["DEPLOY_SNAPSHOT"]) > 0) {
		if (savedLine !~ /^deploy-(host|folder|step|setting)\t/) continue
		if (!(savedLine in savedCounts)) savedOrder[++savedOrderCount] = savedLine
		savedCounts[savedLine]++
	}
	changeCount = 0
}

$1 == "deploy-host" || $1 == "deploy-folder" || $1 == "deploy-step" || $1 == "deploy-setting" {
	if (!($0 in currentCounts)) currentOrder[++currentOrderCount] = $0
	currentCounts[$0]++
}

END {
	for (lineAt = 1; lineAt <= savedOrderCount; lineAt++) {
		savedLine = savedOrder[lineAt]
		for (goneCount = 0; goneCount < savedCounts[savedLine] - currentCounts[savedLine]; goneCount++) {
			printChange("removed", savedLine)
		}
	}
	for (lineAt = 1; lineAt <= currentOrderCount; lineAt++) {
		currentLine = currentOrder[lineAt]
		for (newCount = 0; newCount < currentCounts[currentLine] - savedCounts[currentLine]; newCount++) {
			printChange("added", currentLine)
		}
	}
	for (changeAt = 1; changeAt <= changeCount; changeAt++) print changeRows[changeAt]
}
