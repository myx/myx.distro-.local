## LocalManagerDeploySourceChanged.awk -- the target projects with source that differs from what was ingested.
## Reads the itemised source scan on standard input and the target project names from DEPLOY_TARGET_PROJECTS.
## Prints `deploy-source-changed <project>` for each project that has at least one changed file.
##

BEGIN {
	projectCount = split(ENVIRON["DEPLOY_TARGET_PROJECTS"], projectNames, "\n")
	for (projectAt = 1; projectAt <= projectCount; projectAt++) {
		if (projectNames[projectAt] != "") projectKnown[projectNames[projectAt]] = 1
	}
}

substr($1, 2, 1) == "f" {
	scanLine = $0
	sub(/^[^ ]+ +/, "", scanLine)
	partCount = split(scanLine, partNames, "/")
	partPrefix = partNames[1]
	matchedProject = ""
	for (partAt = 2; partAt <= partCount; partAt++) {
		partPrefix = partPrefix "/" partNames[partAt]
		if (partPrefix in projectKnown) matchedProject = partPrefix
	}
	if (matchedProject != "" && !(matchedProject in projectSeen)) {
		projectSeen[matchedProject] = 1
		projectOrder[++projectOrderCount] = matchedProject
	}
}

END {
	for (projectAt = 1; projectAt <= projectOrderCount; projectAt++) {
		print "deploy-source-changed\t" projectOrder[projectAt]
	}
}
