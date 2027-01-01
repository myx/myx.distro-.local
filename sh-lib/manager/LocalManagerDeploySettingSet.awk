##
## LocalManagerDeploySettingSet.awk -- a project.inf with one setting of the deploy given a new value: its input is the file, SETTING_NAME and SETTING_VALUE say which and what.
## The one line that sets it takes the value where it stands, and says `define` where its word would not set it always.
## With no such line a new one goes before the first setting of the project, else first into its `Provides:`.
## Prints the whole file. Exit 4 where the setting stands in the file in a form that only a person can change, 5 where there is no place for a new line.
##

BEGIN { settingMark = "image-install:context-variable:" ENVIRON["SETTING_NAME"] ":" ; }

{ fileLines[NR] = $0 ; }

/^[[:space:]]*#/ { next ; }

index($0, settingMark) {
	if (++ownCount > 1 || index($1, settingMark) != 1 || NF > 2 || (NF == 2 && $2 != "\\") || $0 !~ /^[[:space:]]/) { formStatus = 4 ; }
	ownLine = NR
	settingWord = substr($1, length(settingMark) + 1)
	sub(/:.*/, "", settingWord)
	if (settingWord != "re-set" && settingWord != "upsert") { settingWord = "define" ; }
	lineEnd = (NF == 2) ? " \\" : ""
	next
}

!firstSetting && /^[[:space:]]+image-install:context-variable:/ { firstSetting = NR ; }
!listHead && /^Provides:[[:space:]]*\\$/ { listHead = NR ; }

END {
	if (formStatus) { exit formStatus ; }
	if (!ownLine && !firstSetting && !listHead) { exit 5 ; }
	for (lineNumber = 1; lineNumber <= NR; lineNumber++) {
		if (lineNumber == ownLine) {
			match(fileLines[lineNumber], /^[[:space:]]+/)
			print substr(fileLines[lineNumber], 1, RLENGTH) settingMark settingWord ":" ENVIRON["SETTING_VALUE"] lineEnd
			continue
		}
		if (!ownLine && lineNumber == firstSetting) { print "\t" settingMark "define:" ENVIRON["SETTING_VALUE"] " \\" ; }
		print fileLines[lineNumber]
		if (!ownLine && !firstSetting && lineNumber == listHead) { print "\t" settingMark "define:" ENVIRON["SETTING_VALUE"] " \\" ; }
	}
}
