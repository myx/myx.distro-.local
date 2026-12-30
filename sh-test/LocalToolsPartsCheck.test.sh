#!/usr/bin/env bash
## Offline check of what the base does for the parts of projects, at an origin that holds this package alone: the log of the writes, the answer on access, and the approval of a project.
## The people, the tiers and the word for a group come from the caller, here with names of no layer that exists.
[ -z "${LC_ALL:-}" ] || { LANG="$LC_ALL" ; export LANG ; unset LC_ALL ; } ; LC_COLLATE=C ; export LC_COLLATE
set -u

rigHere="$( cd "$( dirname "$0" )" && pwd -P )" || exit 1
rigWork="$( mktemp -d "$MMDAPP/.local/temp/local-tools-parts-check.XXXXXX" )" || exit 1
trap 'rm -rf -- "$rigWork"' EXIT
mkdir -p "$rigWork/origin/myx" "$rigWork/ws/.local" "$rigWork/ws/source/farm/one/data" "$rigWork/ws/source/farm/one/lamp-part" "$rigWork/ws/source/farm/two" "$rigWork/ws/source/farm/three" || exit 1
rsync -rtLO --exclude=.git "${rigHere%/sh-test}/" "$rigWork/origin/myx/myx.distro-.local/" || exit 1

rigPass=0
rigFail=0
rigCheck(){ ## what is asserted, got, want
	if [ "$2" = "$3" ] ; then
		rigPass=$(( rigPass + 1 ))
		printf '  PASS  %s\n' "$1"
	else
		rigFail=$(( rigFail + 1 ))
		printf '  FAIL  %s\n        expected: %s\n        actual:   %s\n' "$1" "$3" "$2"
	fi
}
rigBase(){ ## include, function or `eval` with its text, its words: what it says, with the reasons after, and its status
	env -i PATH="$PATH" MMDAPP="$rigWork/ws" MDLT_ORIGIN="$rigWork/origin" ${rigRole:+ACCESS_ROLE="$rigRole"} bash -c 'set -u ; . "$MDLT_ORIGIN/myx/myx.distro-.local/sh-lib/parts/LocalTools.$1.include" || exit 9 ; shift ; if [ "$1" = eval ] ; then rigText="$2" ; shift 2 ; eval "$rigText" ; else "$@" ; fi' rig "$@" 2>&1
	printf 'rc %s' "$?"
}

echo "-- 1. the log of the writes --"
rigCheck 'a write is one row, and an empty field is a hyphen' "$( rigBase PartsLog LocalToolsPartsLog asked 2026-01-02T03:04:05Z ada "" lamp set "" $'two\twords' )" 'rc 0'
rigCheck 'it stands in the folder of the base, in the file of its month' "$( cat "$rigWork/ws/.local/parts/writes.2026-01.log" 2>&1 )" $'2026-01-02T03:04:05Z\t2026-01-02T03:04:05Z\tasked\tada\t-\tlamp\tset\t-\ttwo words'

rigBase PartsLog LocalToolsPartsLog done 2026-01-02T03:04:05Z ada "" lamp set "" "" > /dev/null
rigCheck 'a row of what is done has the moment it ended, in the file of that month, and the start beside it' "$( awk -F '\t' '{ print ( $1 > $2 ) ( FILENAME ~ "writes\\." substr( $1, 1, 7 ) "\\.log$" ) " " $2 " " $3 ; }' "$rigWork/ws/.local/parts/writes.$( date -u +%Y-%m ).log" 2>&1 )" '11 2026-01-02T03:04:05Z done'

echo "-- 2. the answer on access --"
printf 'feature\tlamp\tlevel-c\tlevel-d\tLamp\tThe lamp\nfeature\tdim\tnobody\tlevel-d\tDim\tDims it\nrole:night\ttitle\tNight\nrole:night\trequires\tfeature:dim\n' > "$rigWork/ws/source/farm/one/data/access.list"
printf 'feature\tdoor\tnobody\tlevel-d\tDoor\tThe door\nuser:ada\trequires\tfeature:door, feature:dim\n' > "$rigWork/ws/source/farm/two/access.list"
printf 'feature\tglow\tlevel-c\tlevel-d\tGlow\tA part has it\n' > "$rigWork/ws/source/farm/one/lamp-part/part.list"
printf 'feature\tgate\tlevel-c\tlevel-d\tGate\tNobody approved it\n' > "$rigWork/ws/source/farm/three/access.list"
rigPeople="tiers"$'\t'"level-a level-b level-c level-d level-e"$'\n'"groups"$'\t'"crew"$'\n'"person"$'\t'"ada"$'\t'"level-c"$'\t'"blue=level-d"$'\t'"role:night"$'\n'"group"$'\t'"farm/one"$'\t'"blue"
rigDeclared='farm/one access:data/access.list
farm/one part:lamp:lamp-part
farm/one crew:blue
farm/two access:access.list
farm/three access:access.list
farm/one access:../two/access.list'
rigProjects=$'farm/two\tapproved\tx\nfarm/three\twaiting\tx'
rigAsk(){ ## what follows the projects; the rows of the kinds held, role, feature and hides on one line, with every reason
	rigBase PartsAccess LocalToolsPartsAccess "$rigPeople" "$rigDeclared" "$rigProjects" "$@" | awk -F '\t' '/^(held|role|feature)\t/ { print $1 " " $2 " " $3 ; next ; } /^(access: |rc )/' | tr '\n' '|'
}
rigWant='held farm/one level-d|held farm/two level-c|role night Night|feature lamp open|feature dim open|feature glow open|feature door hidden|'
rigCheck 'the person, the roles and the features by the words of the caller, and an approved project opens nothing for a person' "$( rigAsk )" "access: farm/one: ../two/access.list names no file of its project: passed over|access: farm/two: the row user:ada requires: passed over|${rigWant}rc 0|"
rigRole=crew:blue
rigCheck 'one group alone, by the word of the caller' "$( rigAsk | tr '|' '\n' | grep -E '^(held|rc) ' | tr '\n' '|' )" 'held farm/one level-d|held farm/two -|rc 0|'
rigRole=""
printf 'role:night\twithout\tfeature:dim\n' > "$rigWork/ws/over.list"
rigCheck 'a list that lies over them counts last' "$( rigAsk rig settings "$rigWork/ws/over.list" | tr '|' '\n' | grep '^feature dim' )" 'feature dim hidden'
rm -f "$rigWork/ws/source/farm/one/data/access.list" "$rigWork/ws/source/farm/two/access.list"
rigCheck 'a file that is gone counts as it was last read, and one of an approved project does not' "$( rigAsk | tr '|' '\n' | grep -E 'cannot be read|^feature' | tr '\n' '|' )" 'access: farm/one: data/access.list cannot be read: its last good rows count|access: farm/two: access.list cannot be read: passed over|feature lamp open|feature dim open|feature glow open|'
rigCheck 'the base makes no folder but its own' "$( ls -A "$rigWork/ws/.local" )" parts

echo "-- 3. the approval of a project --"
mkdir -p "$rigWork/ws/source/farm/own" "$rigWork/ws/source/farm/link" "$rigWork/ws/source/farm/way"
printf 'feature\tdoor\tnobody\tlevel-d\tDoor\tThe door\n' > "$rigWork/ws/source/farm/two/access.list"
printf 'feature\tyard\tnobody\tlevel-d\tYard\tThe yard\n' > "$rigWork/ws/source/farm/own/yard.list"
cp "$rigWork/ws/source/farm/own/yard.list" "$rigWork/ws/source/farm/two/yard.list"
ln -s ../two/access.list "$rigWork/ws/source/farm/link/access.list" ; ln -s ../two "$rigWork/ws/source/farm/way/data"
rigDeclared='myx/myx.base access:access.list
farm/own access:yard.list
farm/two access:access.list
farm/two part:lamp:lamp-part
farm/two product:blue
farm/two access:../own/yard.list
farm/link access:access.list
farm/way access:data/access.list'
rigStates(){ ## the approvals; the rows of the projects that need one on one line, their digest as its length, then what is said
	rigBase PartsProjects eval 'LocalToolsPartsProjects rigRows "$1" " farm/own " "$2" say || exit ; printf %s "$rigRows"' "$rigDeclared" "$1" 2>&1
}
rigShort(){ awk -F '\t' '/^farm/ { print $1 " " $2 " " ( $3 ~ /^[0-9a-f]+$/ ? length( $3 ) : $3 ) " " $4 ; next ; } { print }' | tr '\n' '|' ; }
rigCheck 'the family and a trusted project need none, any other waits and is said, and a link, in the folder or on the way to it, is none to approve' "$( rigStates "" | rigShort )" 'access: farm/two: waits for the approval of the owner: passed over|access: farm/link: waits for the approval of the owner: passed over|access: farm/way: waits for the approval of the owner: passed over|farm/two waiting 64 |farm/link waiting no digest: access.list is a link |farm/way waiting no digest: data is a link |rc 0|'
rigDigest="$( rigStates "" | awk -F '\t' '$1 == "farm/two" { print $3 }' )"
rigApproved="farm/two"$'\t'"$rigDigest"$'\t'"ada"$'\t'"2026-01-02 03:04 +0000"
rigCheck 'approved for this digest, by whom' "$( rigStates "$rigApproved" | rigShort )" 'access: farm/link: waits for the approval of the owner: passed over|access: farm/way: waits for the approval of the owner: passed over|farm/two approved 64 ada|farm/link waiting no digest: access.list is a link |farm/way waiting no digest: data is a link |rc 0|'
rigAskRows(){ rigBase PartsDeclares LocalToolsPartsDeclares farm/two "$rigDeclared" "$1" | tr '\t\n' ' |' ; }
rigCheck 'what it declares is new' "$( rigAskRows "" )" 'new feature door nobody level-d Door The door|rc 0'
printf 'feature\tdoor\tnobody\tlevel-d\tDoor\tThe door\nfeature\told\tnobody\tlevel-d\tOld\tGone\n' > "$rigWork/ws/kept.list"
mkdir "$rigWork/ws/source/farm/two/lamp-part" ; printf 'part\tlamp\tbulb\ncall\tset\twrite\tlevel-c\nabout\tset\tSets it\n' > "$rigWork/ws/source/farm/two/lamp-part/part.list"
rigCheck 'and against what was approved it is kept, new or gone' "$( rigAskRows "$rigWork/ws/kept.list" )" 'kept feature door nobody level-d Door The door|new part lamp lamp |new call lamp set write level-c Sets it|gone feature old nobody level-d Old Gone|rc 0'
rigCheck 'a file more in the folder of a part, and it is changed' "$( rigStates "$rigApproved" | rigShort | tr '|' '\n' | grep '^farm/two' )" 'farm/two changed 64 ada'
ln -s part.list "$rigWork/ws/source/farm/two/lamp-part/again.list"
rigCheck 'a link in the folder of a part is none to approve' "$( rigStates "$rigApproved" | rigShort | tr '|' '\n' | grep '^farm/two' )" 'farm/two changed no digest: lamp-part/again.list is a link ada'
mkdir "$rigWork/bin" && printf '#!/bin/sh\nexit 1\n' > "$rigWork/bin/python3" && chmod +x "$rigWork/bin/python3"
rigCheck 'where no digest can be made the answer is a fault, and no project counts' "$( PATH="$rigWork/bin:$PATH" rigStates "$rigApproved" )" 'rc 1'

[ "$rigFail" -eq 0 ] || { printf '⛔ LOCAL TOOLS PARTS CHECK FAILED: %d of %d\n' "$rigFail" "$(( rigPass + rigFail ))" ; exit 1 ; }
printf 'LOCAL_TOOLS_PARTS: OK (%d checks, offline)\n' "$rigPass"
