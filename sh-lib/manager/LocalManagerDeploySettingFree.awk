## LocalManagerDeploySettingFree.awk -- which settings of a deploy project --manager-deploy-setting-set takes, for LocalTools.ManagerDeploy.include.
## Takes the rows of the project read, and SETTING_FILE, the digest of its project.inf. Gives `deploy-setting-free <setting>` a setting, in the
## order they are applied, then `deploy-setting-file <digest>` where there is one.
BEGIN { FS = "\t" ; }
$1 != "deploy-setting" { next ; }
## a list, a value from a file and a declared one are changed in the source alone
$3 !~ /^(create|change|re-set|define|upsert|delete)$/ { isTaken[$2] ; }
!seenName[$2]++ { settingNames[++settingCount] = $2 ; }
END {
	for ( settingIndex = 1 ; settingIndex <= settingCount ; settingIndex++ ) {
		if ( settingNames[settingIndex] in isTaken ) { continue ; }
		print "deploy-setting-free\t" settingNames[settingIndex] ;
		isAnyFree = 1 ;
	}
	if ( isAnyFree ) { print "deploy-setting-file\t" ENVIRON["SETTING_FILE"] ; }
}
