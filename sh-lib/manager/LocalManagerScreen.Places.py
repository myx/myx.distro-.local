##
## LocalManagerScreen.Places.py -- the root Locations (Places): the places, their commands, and a path by the name of its location.
## A part of the manager screen (LocalManagerScreen.py of this package, sh-lib/manager): that file executes it, in its own namespace, just ahead of the part it is named under in the row `AgentsManagerScreen.Tokens.py` of `myx.distro-agents`; plain text of the screen, never run by itself.
##

## How a command of a workspace runs, as its declaration says, in words: in the facts of the left pane and in the dialog that asks first.
PLACE_COMMAND_RUNS = {
    "output": ("unattended, in a window that follows what it writes",
               "It runs at once and unattended, in that workspace, in a window that follows what it writes. Run starts it; Cancel and Esc do nothing."),
    "terminal": ("with the whole terminal, as a console",
                 "It runs in that workspace with the whole terminal, as a console; the screen comes back when it ends. Run starts it; Cancel and Esc do nothing."),
}


## What `--manager-place-command-list` printed, as rows, in the order they come: `command` rows of TAB-separated fields, the name (its whitespace `_`), the package that declares it and how it runs; each is an item that opens a dialog, by its name, its emoji part of it.
def parsePlaceCommandRows(parseCommandText):
    parseCommandRows = []
    parseCommandHere = False
    parseCommandSessions = ""
    parseCommandMembers = []
    for parseCommandLine in parseCommandText.split("\n"):
        parseCommandFields = parseCommandLine.split("\t")
        if parseCommandFields[0] == "here":
            parseCommandHere = len(parseCommandFields) > 1 and parseCommandFields[1] == "yes"
        elif parseCommandFields[0] == "sessions":
            parseCommandSessions = parseCommandFields[1] if len(parseCommandFields) > 1 else ""
        elif parseCommandFields[0] == "member" and len(parseCommandFields) >= 6:
            parseCommandMembers.append(parseCommandFields)
        elif parseCommandFields[0] == "command" and len(parseCommandFields) >= 4:
            parseCommandCommand = {"name": parseCommandFields[1], "label": unspaced(parseCommandFields[1]), "package": parseCommandFields[2], "runs": parseCommandFields[3]}
            parseCommandRow = newRow(parseCommandFields[1], parseCommandCommand["label"], "place-command", False, parseCommandFields)
            parseCommandRow["placeCommand"] = parseCommandCommand
            parseCommandRows.append(parseCommandRow)
    ## after the commands, the sessions that name this workspace and the members that belong to it; each leads on (goLink) where this is the workspace the console runs in, since only there is the session or the member one this console holds
    if parseCommandSessions not in ("", "-"):
        parseCommandHead = newRow("place:sessions", "Sessions", "place-heading", False)
        parseCommandHead["look"] = BOLD
        parseCommandHead["tail"] = parseCommandSessions
        parseCommandHead["placeFact"] = [("sessions", "%s recorded" % parseCommandSessions)] + ([("enter", "opens Activity")] if parseCommandHere else [("held", "by the console of that workspace")])
        if parseCommandHere:
            parseCommandHead["link"] = "@activity"
        parseCommandRows.append(parseCommandHead)
    if parseCommandMembers:
        parseCommandHead = newRow("place:members", "Members", "place-heading", False)
        parseCommandHead["look"] = BOLD
        parseCommandHead["tail"] = str(len(parseCommandMembers))
        parseCommandHead["placeFact"] = [("members", "%d belong to it" % len(parseCommandMembers))]
        parseCommandRows.append(parseCommandHead)
        for parseCommandFields in parseCommandMembers:
            parseCommandOne = newRow("member:%s" % parseCommandFields[1], parseCommandFields[1], "place-member", False)
            parseCommandOne["indent"] = 2
            parseCommandOne["tail"] = absent(parseCommandFields[4])
            parseCommandOne["placeFact"] = [("kind", absent(parseCommandFields[2])), ("set up", absent(parseCommandFields[4])), ("folder", absent(parseCommandFields[5]))] + ([("enter", "opens its folder in Team Members")] if parseCommandHere else [])
            if parseCommandHere:
                parseCommandOne["link"] = "@team/%s" % parseCommandFields[1]
            parseCommandRows.append(parseCommandOne)
    return parseCommandRows


## The selected command of a workspace, for the left pane: its name as its head, the package that declares it, and how it runs.
def placeCommandLines(linesCommand, linesWidth):
    return [looked(linesCommand["label"], BOLD)] + factLines([
        ("package", linesCommand["package"]),
        ("runs", PLACE_COMMAND_RUNS.get(linesCommand["runs"], (linesCommand["runs"],))[0]),
    ], linesWidth)


## Enter on a command of a workspace: asked first, by what will run, in which workspace and how; the screen writes no command of its own, the tooling runs the declared one.
def askPlaceCommand(askCommandState, askCommandRow):
    askCommandCommand = askCommandRow.get("placeCommand") if askCommandRow else None
    if askCommandCommand is None:
        return ""
    ## a command of the workspace the console runs in (`Workspace (System)`) has no location to name: it runs in that workspace's own root
    askCommandHere = bool(askCommandCommand.get("here"))
    askCommandWhere = (os.path.basename((askCommandState.workspace or "").rstrip("/")) or "this workspace") if askCommandHere else askCommandState.path[-1]
    openDialog(askCommandState, "placecommand", {"about": {"lines": [
        ("runs", askCommandCommand["label"]), ("workspace", askCommandWhere), ("package", askCommandCommand["package"]),
        PLACE_COMMAND_RUNS.get(askCommandCommand["runs"], ("", ""))[1]]}},
        about={"id": askCommandRow["id"], "label": askCommandCommand["label"], "place": "" if askCommandHere else askCommandState.path[-1], "runs": askCommandCommand["runs"]},
        title="Run: %s" % askCommandCommand["label"])
    return ""


ACTION_HANDLERS["placecommand"] = askPlaceCommand
ACTION_FITS["placecommand"] = lambda fitPlacecommandState, fitPlacecommandRow: bool(fitPlacecommandRow and fitPlacecommandRow.get("placeCommand"))


## Run: one that runs with the whole terminal is started so at the end of this turn of the screen (runChild), by the dispatcher, from this workspace; any other in the big output dialog.
def submitPlaceCommand(submitCommandState, submitCommandDialog, submitCommandButton):
    closeDialog(submitCommandState)
    submitCommandAbout = submitCommandDialog["about"]
    submitCommandWords = ["--manager-place-command-run", submitCommandAbout["place"], submitCommandAbout["id"]] if submitCommandAbout["place"] else ["--manager-workspace-command-run", submitCommandAbout["id"]]
    if submitCommandAbout["runs"] == "terminal":
        submitCommandState.answer = None
        submitCommandState.child = {"label": submitCommandAbout["label"], "said": "command", "words": submitCommandWords, "directory": submitCommandState.workspace or None, "tools": True}
        return None
    runFollowed(submitCommandState, submitCommandAbout["label"], submitCommandWords)
    return None


DIALOG_HANDLERS["placecommand"] = submitPlaceCommand

## The columns of the table of the locations after the mark of the one the console runs in, and what of a location stands in each: its key always shows, those after it show in this order while the pane has room.
PLACE_COLUMNS = (
    ("PLACE", lambda columnPlacePlace: columnPlacePlace["key"]),
    ("KIND", lambda columnKindPlace: columnKindPlace["kind"]),
    ("CEILING", lambda columnCeilingPlace: absent(columnCeilingPlace["ceiling"])),
    ("STATE", lambda columnStatePlace: columnStatePlace["state"]),
    ("SESSIONS", lambda columnSessionsPlace: absent(columnSessionsPlace["sessions"])),
)


## What `--manager-place-list` printed, as rows: `place` rows of TAB-separated fields, in the order they come, shown as a table each by its key, which is what its read is asked by; the one the console runs in stands out, one that is not present shows plainer, and a workspace that is there is a folder of its commands (parsePlaceCommandRows); a line of another name or one too short is left out.
def parsePlaceRows(parsePlaceText):
    parsePlaceRows = []
    for parsePlaceLine in parsePlaceText.split("\n"):
        parsePlaceFields = parsePlaceLine.split("\t")
        if parsePlaceFields[0] != "place" or len(parsePlaceFields) <= len(PLACES["fields"]):
            continue
        parsePlacePlace = dict(zip(PLACES["fields"], parsePlaceFields[1:]))
        parsePlaceRow = newRow(parsePlacePlace["key"], parsePlacePlace["key"], "record", parsePlacePlace["kind"] == PLACES["workspace"] and parsePlacePlace["state"] == PLACES["present"], parsePlaceFields)
        parsePlaceRow["place"] = parsePlacePlace
        if parsePlacePlace["here"] == PLACES["here"]:
            parsePlaceRow["look"] = BOLD
        if parsePlacePlace["state"] != PLACES["present"]:
            parsePlaceRow["look"] = DIM
        parsePlaceRows.append(parsePlaceRow)
    ## workspaces first, directories second, alphabetical within each group, so the rows an operator walks and the table they read are one order, not two
    parsePlaceRows.sort(key=lambda parsePlaceRow: (parsePlaceRow["place"]["kind"] == "directory", parsePlaceRow["place"]["key"]))
    ## The rows of the locations as one table, in the manner of the members' table and by its rule, drawn by listTableLines: under a header, the mark of the location the console runs in, in the place an icon has there, then the key of each and a word for each column, an absent one `-`.
    gridPlaces = [gridRow["place"] for gridRow in parsePlaceRows]
    gridWords = [[gridColumn[1](gridPlace) or "-" for gridColumn in PLACE_COLUMNS] for gridPlace in gridPlaces]
    gridMarks = [MARKS["on"] if gridPlace["here"] == PLACES["here"] else "" for gridPlace in gridPlaces]
    gridLooks = [[None, FOLDER if gridPlace["kind"] == "directory" else None, None, None, None] for gridPlace in gridPlaces]
    gridTable = {"heads": [gridColumn[0] for gridColumn in PLACE_COLUMNS], "kinds": None, "cut": TABLE_CAP}
    for gridRow, gridMark, gridLine, cellLooks in zip(parsePlaceRows, gridMarks, gridWords, gridLooks):
        gridRow["table"] = gridTable
        gridRow["cells"] = [gridMark] + gridLine
        ## the looks of its cells, which the list draws its table by (Draw.py: tableLooks): a directory's type in the colour of a folder
        gridRow["tableLooks"] = cellLooks
    return parsePlaceRows


## What `--manager-place-read` printed of one location, after its own row: `info` rows (a name and its value), `stands` rows (what stands in it, each with its name and its path) and, of a workspace, `member` rows, the members that belong to it (PLACES); a read of before prints no `member` row.
def parsePlaceRead(parseReadText):
    parseReadInfo = {"info": [], "stands": [], "members": []}
    for parseReadLine in parseReadText.split("\n"):
        parseReadFields = parseReadLine.split("\t")
        if parseReadFields[0] == "info" and len(parseReadFields) >= 3:
            parseReadInfo["info"].append((parseReadFields[1], absent(parseReadFields[2])))
        elif parseReadFields[0] == "stands" and len(parseReadFields) >= 4:
            parseReadInfo["stands"].append((parseReadFields[1], absent(parseReadFields[2]), parseReadFields[3]))
        elif parseReadFields[0] == "member" and len(parseReadFields) > len(PLACES["member"]):
            parseReadInfo["members"].append(dict(zip(PLACES["member"], parseReadFields[1:])))
    return parseReadInfo


## A path as it stands under a folder: what follows that folder in it, `.` for the folder itself, or None where it does not lie under it.
def pathUnder(underPath, underFolder):
    underFolder = underFolder.rstrip("/")
    if not underFolder or underFolder == "-":
        return None
    if underPath.rstrip("/") == underFolder:
        return "."
    return underPath[len(underFolder) + 1:] if underPath.startswith(underFolder + "/") else None


## The selected location for the left pane, from its row: its label and key as its head with the mark of the one the console runs in, then its kind, its path as it is, its state in its colour, its ceiling and how many sessions name it; once the read of that one location has come (info), what declares it, what stands in it as a table of what, its name and where (the path of each as it stands under the path of the location, which is said once at the top, and a thing that does not lie under it by the rule of the locations where it lies in another one, placedLine, else as it is) and the members that belong to it as one table (those whose folder lies in the location first: icon and name, kind, how it is set up, in the colour of what to look at for one that no registry names, and its folder, under the location's path where it lies there, else by the rule of the locations or as it is); each table is one of the left pane (paneTable). This is the summary of a location: no other path in it is shown by a location's name.
def placesFocus(detailState, detailFocusRow):
    detailPlace, detailWidth, detailInfo = detailFocusRow.get("place"), detailState.viewWidth, detailState.view["info"]
    if not detailPlace:
        return None
    detailLabel = unspaced(detailPlace["label"]) or detailPlace["key"]
    detailLines = [looked(" ".join(detailWord for detailWord in (MARKS["on"] if detailPlace["here"] == PLACES["here"] else "", detailLabel,
                                                "(%s)" % detailPlace["key"] if detailLabel != detailPlace["key"] else "") if detailWord), BOLD)]
    detailLines.extend(factLines([
        ("kind", detailPlace["kind"]),
        ("path", absent(detailPlace["path"])),
        ("state", detailPlace["state"], stateLook(detailPlace["state"]) or LEVEL_WARN),
        ("ceiling", absent(detailPlace["ceiling"])),
        ("sessions", "%s name it" % detailPlace["sessions"] if absent(detailPlace["sessions"]) else ""),
    ] + (list(detailInfo["info"]) if isinstance(detailInfo, dict) and "info" in detailInfo else []), detailWidth))
    if not isinstance(detailInfo, dict) or "stands" not in detailInfo:
        return detailLines
    if detailInfo["stands"]:
        detailHead, detailBlocks = paneTable(("WHAT", "NAME", "WHERE"), [
            [detailWhat, detailName or "-", pathUnder(detailPath, detailPlace["path"]) or placedLine(detailState, detailPath)[0]] for detailWhat, detailName, detailPath in sorted(
                detailInfo["stands"], key=lambda detailStands: pathUnder(detailStands[2], detailPlace["path"]) is None)],
            max(10, detailWidth - 1), wrap=detailState.wrap, kinds=("enum", "text", "key"), indent="  ")
        detailLines.extend(headingLines("What stands in it") + detailHead + [detailLine for detailBlock in detailBlocks for detailLine in detailBlock])
    detailMembers = sorted(detailInfo.get("members") or [], key=lambda detailMember: pathUnder(detailMember["folder"], detailPlace["path"]) is None)
    if detailMembers:
        detailIcons = dict((detailRow["member"]["name"], detailRow["member"]["icon"]) for detailRow in pluginRows(detailState, "team") if detailRow.get("member"))
        detailHead, detailBlocks = paneTable(("MEMBER", "KIND", "SETUP", "FOLDER"), [
            [detailMember["name"], detailMember["kind"] or "-", detailMember["setup"] or "-", pathUnder(detailMember["folder"], detailPlace["path"]) or placedLine(detailState, detailMember["folder"])[0]]
            for detailMember in detailMembers], max(10, detailWidth - 1), [detailIcons.get(detailMember["name"], "") for detailMember in detailMembers], detailState.wrap,
            ("key", "enum", "enum", "text"), "  ", looks=[[None, None, stateLook(detailMember["setup"]), None] for detailMember in detailMembers])
        detailLines.extend(headingLines("Its members") + detailHead + [detailLine for detailBlock in detailBlocks for detailLine in detailBlock])
    return detailLines


## What `Locations (Places)` holds, for the left pane while the section itself or the row that goes up is selected: as its caption how many there are, kind by kind as the operation names the kinds, which one the console runs in and how many are not present, then every location of the list, in its order, as a table (tableSummaryLines): the mark of the one the console runs in, its key, kind, its state in its colour, its path, how many sessions name it and its ceiling; None until its read has answered.
def placesSummary(summaryState, summaryPath, summaryRow, summaryForm):
    summaryRows = summaryState.rows.get(levelKey(summaryPath))
    if summaryRows is None:
        return None
    summaryPlaces = [summaryHeld["place"] for summaryHeld in summaryRows if summaryHeld.get("place")]
    if not summaryPlaces:
        return [looked("No location is known here: the operation listed none.", BOLD)]
    return tableSummaryLines(summaryState, ("PLACE", "KIND", "STATE", "PATH", "SESSIONS", "CEILING"),
                             [[summaryPlace["key"], summaryPlace["kind"] or "-", summaryPlace["state"] or "-", absent(summaryPlace["path"]) or "-",
                               absent(summaryPlace["sessions"]) or "-", absent(summaryPlace["ceiling"]) or "-"] for summaryPlace in summaryPlaces],
                             ("key", "enum", "enum", "key", "text", "enum"),
                             icons=[MARKS["on"] if summaryPlace["here"] == PLACES["here"] else "" for summaryPlace in summaryPlaces],
                             looks=[[None, None, stateLook(summaryPlace["state"]) or LEVEL_WARN, None, None, None] for summaryPlace in summaryPlaces])


## The locations that have a path, for the rule of the locations: the key of each by its path, and the pattern that finds the path of one in a text, the longest first, where it is a path of its own there (nothing of a longer name stands ahead of it or after it); taken from the rows of the locations when those have changed, and where two share a path the first in the list has it.
def placesKnown(knownState):
    knownRows = knownState.rows.get(pluginLevel("places"))
    if knownState.placed is None or knownState.placed[0] is not knownRows:
        knownPaths = {}
        for knownRow in knownRows or ():
            knownPath = knownRow["place"]["path"].rstrip("/") if knownRow.get("place") else ""
            if knownPath.startswith("/") and len(knownPath) > 1:
                knownPaths.setdefault(knownPath, knownRow["place"]["key"])
        knownPattern = None
        if knownPaths:
            knownPattern = re.compile("(?<![\\w./~+@-])(?:%s)(?=/|$|[^\\w.~+@-])" % "|".join(
                re.escape(knownPath) for knownPath in sorted(knownPaths, key=len, reverse=True)))
        knownState.placed = (knownRows, knownPaths, knownPattern)
    return knownState.placed[1], knownState.placed[2]


## A text by the rule of the locations: each path in it that lies in a location stands as the key of that location, a colon and what follows it there, and the location itself as its key alone; gives the text, and where each key stands in it: the cell it starts at, how many cells it takes, and the look of a folder.
def placedLine(placedState, placedText):
    placedPaths, placedPattern = placesKnown(placedState)
    if placedPattern is None or "/" not in placedText:
        return placedText, []
    placedParts = []
    placedSpans = []
    placedAt = 0
    placedWidth = 0
    for placedMatch in placedPattern.finditer(placedText):
        placedKey = placedPaths[placedMatch.group(0)]
        placedWidth += textWidth(placedText[placedAt:placedMatch.start()])
        placedSpans.append((placedWidth, textWidth(placedKey), FOLDER))
        placedWidth += textWidth(placedKey)
        placedParts.append(placedText[placedAt:placedMatch.start()] + placedKey)
        placedAt = placedMatch.end()
        if placedText[placedAt:placedAt + 1] == "/":
            ## what follows the location's path in it stands after a colon, in the place of its slash
            placedParts.append(":")
            placedWidth += 1
            placedAt += 1
    return ("".join(placedParts) + placedText[placedAt:], placedSpans) if placedSpans else (placedText, [])


## Whether what the left window shows now takes the rule of the locations: not a view of real paths (PLACED), and not the raw mode of a log.
@onShownLevel
def placedShown(shownState):
    shownRow = selectedRow(shownState)
    if shownRow is None or (logShown(shownState, shownRow) and rawShown(shownState)) or (markdownShown(shownState, shownRow) and textRawShown(shownState)):
        return False
    shownRoot, shownBelow = pluginAt(shownState.path if shownState.path else [shownRow["id"]] if shownRow["kind"] == "section" else [])
    if shownRoot in PLACED["real"]:
        shownUnder = PLACED["real"][shownRoot]
        if shownUnder is None or any(shownWord in shownUnder for shownWord in shownBelow + [shownRow["id"]]):
            return False
    return True


## The paragraphs of a text of a dialog by the rule of the locations: a paragraph that holds a path inside a location shows that path by the key of the location, and each such path stands under it as it is, whole, as a line of its own.
def placedParagraphs(paraState, paraParagraphs):
    paraPaths, paraPattern = placesKnown(paraState)
    if paraPattern is None:
        return list(paraParagraphs)
    paraShown = []
    for paraParagraph in paraParagraphs:
        paraPaired = isinstance(paraParagraph, tuple)
        paraText = paraParagraph[1] if paraPaired else paraParagraph
        paraReal = []
        for paraMatch in paraPattern.finditer(paraText):
            paraEnd = paraMatch.end()
            while paraEnd < len(paraText) and not paraText[paraEnd].isspace():
                paraEnd += 1
            paraPath = paraText[paraMatch.start():paraEnd].rstrip(".,;:!?)]}'\"")
            if paraPath not in paraReal:
                paraReal.append(paraPath)
        if not paraReal:
            paraShown.append(paraParagraph)
            continue
        paraPlaced = placedLine(paraState, paraText)[0]
        paraShown.append((paraParagraph[0], paraPlaced) if paraPaired else paraPlaced)
        paraShown.extend(("", paraPath) if paraPaired else "  " + paraPath for paraPath in paraReal)
    return paraShown


## What the left pane shows of a command of a workspace.
def placeCommandsFocus(commandsFocusState, commandsFocusRow):
    if commandsFocusRow.get("placeFact"):
        return [looked(commandsFocusRow["label"], BOLD)] + factLines(commandsFocusRow["placeFact"], commandsFocusState.viewWidth)
    return placeCommandLines(commandsFocusRow["placeCommand"], commandsFocusState.viewWidth) if commandsFocusRow.get("placeCommand") else None


registerPlugin({
    "name": "places",
    "apps": ("agents", "local", "source", "deploy", "remote"),
    "root": {"id": "places", "label": "Locations (Places)", "go": "Loc~a~tions (Places)", "group": "places"},
    "focus": {"places": "placesFocus", "places/*": "placeCommandsFocus"},
    "summaries": {
        "places": {"lines": "placesSummary"},
    },
    "reads": {
        ## The locations the tooling knows by a name, one row each, read whatever is shown as a kind of its own, since a path inside one of them stands by its name in the other views (PLACED): once when the screen starts, again on the period and when a read is asked for only while `Locations (Places)` is the list shown.
        "list:places": {"operation": ["--manager-place-list"], "rows": "places", "kind": "places", "always": True, "seldom": True},
        ## One location, whole: its row, what declares it, and what stands in it.
        "view:places:record": {"operation": ["--manager-place-read", "{id}"], "rows": "place-read", "needs": "place"},
        ## The commands of a workspace among them, those its editor's palette gets, as the declarations of this console's packages give them; read on entering it and when it is asked for, not on the period.
        "list:places/*": {"operation": ["--manager-place-command-list", "{level}"], "rows": "place-commands", "once": True},
    },
    "commands": (
        {"name": "placecommand", "keys": ("ENTER",), "menu": ("view", 3), "label": "R~u~n the command", "status": "Run",
         "views": ("places/*",), "for": "a command of a workspace", "on": ("places/*:place-command",), "only": True, "enters": True, "says": "run", "does": ("action", "placecommand")},
        {"name": "placelink", "keys": ("ENTER",), "menu": ("view", 3), "label": "~O~pen what it names", "status": "Open",
         "views": ("places/*",), "for": "a session or a member of this workspace", "on": ("places/*:place-heading", "places/*:place-member"), "only": True, "enters": True, "says": "open", "does": ("action", "golink")},
    ),
})


## The levels of the `places` and `place-commands` reads, registered with the list so the list asks the form rather than naming a parser.
ROW_FORMS["places"] = {"parse": lambda readKey, formPlacesLevel, formPlacesText: {formPlacesLevel: parsePlaceRows(formPlacesText)}}
ROW_FORMS["place-commands"] = {"parse": lambda readKey, formPlaceCommandsLevel, formPlaceCommandsText: {formPlaceCommandsLevel: parsePlaceCommandRows(formPlaceCommandsText)}}
