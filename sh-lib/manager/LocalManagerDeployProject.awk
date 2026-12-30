##
## LocalManagerDeployProject.awk -- the rows of --manager-deploy-project-read, from the merged provides of one project:
## a line `<project> <declaring project> <what it provides>`, in the build sequence. DEPLOY_PROJECT names the project.
## Prints `deploy-host`, `deploy-folder`, `deploy-step` and `deploy-setting` rows, TAB-separated.
## A setting is given by its name alone: some values are secret, and nothing here says which.
## Exit 3 where the index does not hold the project.
##

## The text up to the first colon of what is left, which is then taken off.
function takeWord( wordEnd, wordText){
	wordEnd = index(restText, ":")
	wordText = wordEnd ? substr(restText, 1, wordEnd - 1) : restText
	restText = wordEnd ? substr(restText, wordEnd + 1) : ""
	return wordText
}

BEGIN { OFS = "\t" ; ownProject = ENVIRON["DEPLOY_PROJECT"] ; }

## every project provides its own name
$2 == ownProject && $3 == ownProject { isKnown = 1 ; next ; }

{ restText = $3 ; kindText = takeWord() ; }

kindText == "deploy-ssh-target" && $2 == ownProject && restText != "" { print "deploy-host", restText ; next ; }

kindText != "image-install" || seenRow[$2, $3]++ { next ; }

{ kindText = takeWord() ; }

kindText == "deploy-sync-files" { folderPath = takeWord() ; print "deploy-folder", folderPath, restText, $2 ; }
kindText == "context-variable" { settingName = takeWord() ; print "deploy-setting", settingName, takeWord(), $2 ; }
kindText == "exec-update-before" { print "deploy-step", restText, $2 ; }
kindText == "exec-update-after" { laterSteps[++laterCount] = restText OFS $2 ; }

## the installer runs the later steps from the last declared to the first
END {
	for (; laterCount > 0; laterCount--) print "deploy-step", laterSteps[laterCount]
	if (!isKnown) exit 3
}
