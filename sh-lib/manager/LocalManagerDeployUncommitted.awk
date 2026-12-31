## LocalManagerDeployUncommitted.awk -- the source files of a project that differ from its last commit.
## Reads `git status --porcelain --no-renames` of the folder of the project on standard input, and its place in the
## checkout, with a slash at its end, from DEPLOY_GIT_PREFIX. Prints `deploy-uncommitted added|changed|removed <path>`
## for each, in the order git gives them. Use it with `-c core.quotePath=false`, so a name keeps its letters.
##

{
	fileState = substr($0, 1, 2)
	filePath = substr($0, 4)
	## git puts a name that holds a blank between quotes
	if (filePath ~ /^".*"$/) filePath = substr(filePath, 2, length(filePath) - 2)
	print "deploy-uncommitted\t" (index(fileState, "D") ? "removed" : fileState ~ /[?A]/ ? "added" : "changed") "\t" substr(filePath, length(ENVIRON["DEPLOY_GIT_PREFIX"]) + 1)
}
