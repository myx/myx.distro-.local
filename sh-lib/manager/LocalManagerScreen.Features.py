##
## LocalManagerScreen.Features.py -- the optional features of the tool family (`setup.feature-*`: local AI and LanceDB) in `Optional Features` and in `Local AI` (a folder of `This Machine`): list, install, update, uninstall and use a part.
## A part of the manager screen (LocalManagerScreen.py of this package), executed in its own namespace after `myx.distro-agents`; never run by itself.
## It renders and decides nothing: the list, the plan of a part (the operation without `--yes`) and the uses come from `--manager-feature-*`; the screen reads no file of a feature and keeps no table of its parts.
##
## The fields of a `feature` or `part` row, after its first.
FEATURE_FIELDS = ("feature", "part", "state", "disk", "memory", "running", "install", "update", "uninstall", "detail")
## How a state reads on the screen.
FEATURE_STATE_WORDS = {"not-installed": "not installed", "unsupported": "not supported here"}
## The commands a row may be offered, in the order they are shown.
FEATURE_COMMANDS = ("install", "update", "uninstall")
## The reads the plan of a command and the dialogs of a use are held by.
FEATURE_PLAN_READ = "full:feature-part"

CALLS["feature-ask"] = ["--manager-feature-ask", "{id}"]
CALLS["feature-preset"] = ["--manager-feature-preset", "{id}"]
CALLS["feature-stt"] = ["--manager-feature-stt-test"]
PLAN_FORMS["feature-plan"] = formRow("feature-plan", lambda planFormText: planFormText, "reading-dialog")


## What an installed part is offered besides its commands, by what the tooling says it is (`part=chat`, `part=stt` in its detail).
def featureDetail(detailHeld, detailName):
    for detailItem in unspaced(detailHeld["detail"]).split(","):
        detailKey, detailEquals, detailValue = detailItem.partition("=")
        if detailEquals and detailKey.strip() == detailName:
            return detailValue.strip()
    return ""


FEATURE_USES = {"chat": (("ask", "Ask a prompt"), ("preset", "Make a local preset")), "stt": (("voice", "Voice test"),)}


## The rows `--manager-feature-list` printed, in its order: a feature with its parts under it, each with the commands the tooling gives it and, under an installed part, its uses; `only` keeps one feature.
def parseFeatureLevels(readKey, parseLevel, parseText, parseOnly=None, parseUses=False):
    parseRows = []
    for parsePrinted in parseText.split("\n"):
        parseFields = parsePrinted.split("\t")
        if parseFields[0] not in ("feature", "part") or len(parseFields) <= len(FEATURE_FIELDS):
            continue
        parseHeld = dict(zip(FEATURE_FIELDS, parseFields[1:]))
        if parseOnly is not None and parseHeld["feature"] != parseOnly:
            continue
        parseIsPart = parseFields[0] == "part"
        parseRow = newRow(parseHeld["feature"] + ("/" + parseHeld["part"] if parseIsPart else ""), parseHeld["part"] if parseIsPart else parseHeld["feature"], "feature-part" if parseIsPart else "feature", False, parseFields)
        parseRow["feature"] = parseHeld
        parseRow["isPart"] = parseIsPart
        parseRow["indent"] = 1 if parseIsPart else 0
        parseRow["tail"] = FEATURE_STATE_WORDS.get(parseHeld["state"], parseHeld["state"]) + (", " + shortBytes(parseHeld["disk"]) if parseHeld["disk"] not in ("0", "-") else "")
        ## the look of a state: an installed part plain bold, a broken one bad, any other dim
        parseRow["look"] = BOLD if parseHeld["state"] == "installed" else (LEVEL_BAD if parseHeld["state"] == "broken" else DIM)
        parseRows.append(parseRow)
        for parseWhat in FEATURE_COMMANDS:
            ## the command as the tooling printed it: its words are its own, and an underscore in one (q4_k_m) is no space
            parseWords = parseHeld[parseWhat].split()
            if "--manager-feature-part" not in parseWords or len(parseWords) < parseWords.index("--manager-feature-part") + 4:
                continue
            parseAt = parseWords.index("--manager-feature-part")
            parseCommand = newRow("%s:%s" % (parseRow["id"], parseWhat), parseWhat.capitalize() + (" " + parseHeld["part"] if parseIsPart else ""), "feature-command", False, parseFields)
            parseCommand["indent"] = 2
            parseCommand["featureCommand"] = {"what": parseWhat, "words": parseWords[parseAt:parseAt + 4], "feature": parseWords[parseAt + 2], "part": parseWords[parseAt + 3], "state": parseHeld["state"]}
            parseRows.append(parseCommand)
            ## the first command the tooling offers the row, apart from a command row's `featureCommand`, so the feature or part keeps its own facts in the left pane
            parseRow.setdefault("offeredCommand", parseCommand["featureCommand"])
        if parseUses and parseIsPart and parseHeld["state"] == "installed":
            for parseUse, parseLabel in FEATURE_USES.get(featureDetail(parseHeld, "part"), ()):
                parseUseRow = newRow("%s:%s" % (parseRow["id"], parseUse), parseLabel, "feature-use", False, parseFields)
                parseUseRow["indent"] = 2
                parseUseRow["featureUse"] = {"use": parseUse, "part": parseHeld["part"], "model": parseHeld["part"]}
                parseRows.append(parseUseRow)
    return {parseLevel: parseRows}


ROW_FORMS["features"] = {"parse": parseFeatureLevels}
ROW_FORMS["features-ai"] = {"parse": lambda readKey, aiFormLevel, aiFormText: parseFeatureLevels(readKey, aiFormLevel, aiFormText, "setup.feature-local-ai", True)}


## The folder as a table, for the left pane: every feature and part, its state in its colour, its size on disk and what it takes in memory, and whether it runs.
def featuresSummary(summaryState, summaryPath, summaryRow, summaryForm):
    summaryRows = summaryState.rows.get(levelKey(summaryPath))
    if summaryRows is None:
        return None
    summaryHeld = [summaryOne for summaryOne in summaryRows if summaryOne.get("feature")]
    if not summaryHeld:
        return [looked("The operation listed no feature.", BOLD)]
    return tableSummaryLines(summaryState, ("FEATURE", "STATE", "DISK", "MEMORY", "RUNS"),
                             [[(summaryOne["feature"]["part"] if summaryOne["isPart"] else summaryOne["feature"]["feature"]), FEATURE_STATE_WORDS.get(summaryOne["feature"]["state"], summaryOne["feature"]["state"]),
                               shortBytes(summaryOne["feature"]["disk"]), shortBytes(summaryOne["feature"]["memory"]), summaryOne["feature"]["running"]] for summaryOne in summaryHeld],
                             ("key", "enum", "text", "text", "enum"),
                             looks=[[BOLD, BOLD if summaryOne["feature"]["state"] == "installed" else (LEVEL_BAD if summaryOne["feature"]["state"] == "broken" else DIM), None, None, None] for summaryOne in summaryHeld])


FEATURE_RUNS = {
    "install": "It installs the part: the plan is shown first, what it needs and the space it takes, and nothing is done until Run is pressed there.",
    "update": "It takes the part out and installs it again: the plan is shown first, and nothing is done until Run is pressed there.",
    "uninstall": "It removes the part: the plan is shown first, and nothing is done until Run is pressed there.",
}
FEATURE_USES_SAY = {
    "ask": "A free prompt to this model, through the chat server it runs. No secret belongs in a prompt.",
    "preset": "A preset of the `local` CLI service made from this model, in one step.",
    "voice": "A speech-to-text test: a voice file read to text, or one second of silence.",
}


## The row selected, for the left pane: a feature or a part by its facts; a command by what it runs; a use by what it does.
def featuresFocus(focusState, focusRow):
    if focusRow.get("featureCommand"):
        focusCommand = focusRow["featureCommand"]
        return [looked("%s %s" % (focusCommand["what"].capitalize(), focusCommand["part"]), BOLD)] + factLines([
            ("runs", "DistroAgentsTools.fn.sh " + " ".join(focusCommand["words"])),
        ], focusState.viewWidth) + [""] + wrapToCells(FEATURE_RUNS[focusCommand["what"]], max(10, focusState.viewWidth - 1))
    if focusRow.get("featureUse"):
        focusUse = focusRow["featureUse"]
        return [looked(focusRow["label"], BOLD)] + factLines([("model" if focusUse["use"] != "voice" else "part", focusUse["part"])], focusState.viewWidth) + [""] + wrapToCells(FEATURE_USES_SAY[focusUse["use"]], max(10, focusState.viewWidth - 1))
    if focusRow.get("feature"):
        focusHeld = focusRow["feature"]
        return [looked(focusRow["label"], BOLD)] + factLines([("feature", focusHeld["feature"]), ("part", "" if focusHeld["part"] == "-" else focusHeld["part"]),
                                                         ("state", FEATURE_STATE_WORDS.get(focusHeld["state"], focusHeld["state"]), BOLD if focusHeld["state"] == "installed" else (LEVEL_BAD if focusHeld["state"] == "broken" else DIM)),
                                                         ("on disk", shortBytes(focusHeld["disk"])), ("in memory", ("about " + shortBytes(focusHeld["memory"])) if focusHeld["memory"] not in ("0", "-") else "-"),
                                                         ("runs", {"yes": "yes", "no": "no"}.get(focusHeld["running"], "")),
                                                         ("detail", unspaced(focusHeld["detail"]))], focusState.viewWidth)
    return None


DIALOGS["feature-part"] = {"title": "Run", "feeds": "feature", "reads": ("full:{kind}",),
                           "controls": ({"name": "about", "kind": "text"},),
                           "buttons": (("run", "Run"), ("cancel", "Cancel"))}
readingDialogs("feature-part")


## Enter on a command of a part, or on a feature or a part that is offered one: its dialog opens and asks for that command's plan.
def askFeature(askState, askRow):
    askCommand = (askRow.get("featureCommand") or askRow.get("offeredCommand")) if askRow else None
    if askCommand is None:
        return ""
    askState.answer = None
    askState.plans.pop(FEATURE_PLAN_READ, None)
    askState.forced.add(FEATURE_PLAN_READ)
    openDialog(askState, "feature-part", {"about": {"lines": [("runs", "%s %s of %s" % (askCommand["what"], askCommand["part"], askCommand["feature"])), "The plan is being read; nothing is changed by reading it."]}},
               {"command": askCommand, "target": {"kind": "feature-part", "id": askCommand["part"], "level": "", "read": ["--manager-feature-part"] + askCommand["words"][1:]},
                "plan": None, "viewKey": viewKeyOf(askState)}, "%s %s" % (askCommand["what"].capitalize(), askCommand["part"]))
    return ""


## At every turn while the dialog is open: once the plan has answered, its facts stand in the dialog, or why it could not be made.
def fillFeature(fillState, fillDialog):
    fillAbout = fillDialog["about"]
    if fillAbout["plan"] is not None:
        return
    fillPlan = fillState.plans.get(FEATURE_PLAN_READ)
    fillCommand = fillAbout["command"]
    if fillPlan is None or fillPlan["words"] != readWords(READS[FEATURE_PLAN_READ], fillState, {"id": fillCommand["part"], "_operation": ["--manager-feature-part"] + fillCommand["words"][1:]}, False):
        return
    fillState.plans.pop(FEATURE_PLAN_READ, None)
    ## The facts of the plan printed without `--yes`: what is fetched and freed, space, memory, and whether it is blocked and why; a `need` row is what the work touches.
    fillFacts, fillNeeds, fillBlocked = [], [], ""
    for fillPrinted in fillPlan["rows"].split("\n"):
        fillFields = fillPrinted.split("\t")
        if fillFields[0] == "plan" and len(fillFields) >= 11:
            fillHeld = dict(zip(("action", "feature", "part", "download", "reclaim", "free", "ramNeed", "ram", "blocked", "why"), fillFields[1:]))
            fillFacts = [("download", shortBytes(fillHeld["download"])), ("freed", shortBytes(fillHeld["reclaim"])), ("free space", shortBytes(fillHeld["free"])),
                     ("memory it wants", shortBytes(fillHeld["ramNeed"])), ("memory of the host", shortBytes(fillHeld["ram"]))]
            if fillHeld["blocked"] == "yes":
                fillBlocked = unspaced(fillHeld["why"]) or "the plan is blocked"
        elif fillFields[0] == "need" and len(fillFields) >= 2:
            fillNeeds.append(unspaced(fillFields[1]))
    fillLines = [("runs", "%s %s of %s" % (fillCommand["what"], fillCommand["part"], fillCommand["feature"]))]
    if not fillFacts:
        fillAbout["plan"] = {"blocked": fillPlan["error"] or "the operation printed no plan"}
        fillLines.append("No plan could be made: %s" % fillAbout["plan"]["blocked"])
    else:
        fillAbout["plan"] = {"blocked": fillBlocked}
        fillLines.extend(fillFacts)
        if fillNeeds:
            fillLines.append(("needs", ", ".join(fillNeeds)))
        fillLines.append("Blocked: %s. Run does nothing." % fillBlocked if fillBlocked else "Run does it, in a window that follows what it writes. Cancel and Esc change nothing.")
    dialogControl(fillDialog, "about")["lines"] = fillLines


## Run: only with a plan that was shown and is not blocked; the operation with `--yes` runs in the big output dialog, which follows what it writes.
def submitFeature(submitState, submitDialog, submitButton):
    submitAbout = submitDialog["about"]
    if submitAbout["plan"] is None:
        return "the plan is being read: Run waits for it"
    if submitAbout["plan"]["blocked"]:
        return "the plan is blocked: %s" % submitAbout["plan"]["blocked"]
    submitCommand = submitAbout["command"]
    closeDialog(submitState)
    runFollowed(submitState, "%s %s" % (submitCommand["what"].capitalize(), submitCommand["part"]), ["--manager-feature-part"] + submitCommand["words"][1:] + ["--yes"])
    return None


DIALOG_HANDLERS["feature-part"] = submitFeature
DIALOG_FILLS["feature-part"] = fillFeature
ACTION_HANDLERS["feature"] = askFeature
ACTION_FITS["feature"] = lambda fitFeatureState, fitFeatureRow: bool(fitFeatureRow and (fitFeatureRow.get("featureCommand") or fitFeatureRow.get("offeredCommand")))


DIALOGS["feature-ask"] = {"title": "Ask", "feeds": "featureuse", "first": "prompt",
                          "controls": ({"name": "about", "kind": "text"},
                                       {"name": "prompt", "kind": "area", "label": "Prompt", "required": "nothing is asked: the prompt is empty"}),
                          "buttons": (("ask", "Ask"), ("cancel", "Cancel"))}
DIALOGS["feature-voice"] = {"title": "Voice test", "feeds": "featureuse", "first": "file",
                            "controls": ({"name": "about", "kind": "text"},
                                         {"name": "file", "kind": "input", "label": "A voice file (.wav), or none for one second of silence"}),
                            "buttons": (("test", "Test"), ("cancel", "Cancel"))}
DIALOGS["feature-preset"] = {"title": "Make a local preset", "feeds": "featureuse", "first": "name",
                             "controls": ({"name": "about", "kind": "text"},
                                          {"name": "name", "kind": "input", "label": "Name of the preset, or none for `local`"}),
                             "buttons": (("make", "Make"), ("cancel", "Cancel"))}


## Enter on a use: its dialog, with what it does.
def askFeatureUse(askUseState, askUseRow):
    askUseUse = askUseRow.get("featureUse") if askUseRow else None
    if askUseUse is None:
        return ""
    askUseState.answer = None
    openDialog(askUseState, {"ask": "feature-ask", "voice": "feature-voice", "preset": "feature-preset"}[askUseUse["use"]],
               {"about": {"lines": [("part", askUseUse["part"]), FEATURE_USES_SAY[askUseUse["use"]]]}}, {"use": askUseUse, "viewKey": viewKeyOf(askUseState)}, askUseRow["label"])
    return ""


## Ask, Test or Make: the operation is asked once; a prompt goes on its standard input and never among its words.
def submitFeatureUse(submitUseState, submitUseDialog, submitUseButton):
    submitUseAbout = submitUseDialog["about"]
    submitUseUse = submitUseAbout["use"]
    if submitUseUse["use"] == "ask":
        askCall(submitUseState, "feature-use", submitUseUse["model"], callWords("feature-ask", submitUseUse["model"]), dialogValue(submitUseDialog, "prompt").rstrip("\n") + "\n", {"viewKey": submitUseAbout["viewKey"], "use": "ask", "model": submitUseUse["model"]})
    elif submitUseUse["use"] == "voice":
        submitUseName = dialogValue(submitUseDialog, "file").strip()
        askCall(submitUseState, "feature-use", "stt", callWords("feature-stt") + ([submitUseName] if submitUseName else []), None, {"viewKey": submitUseAbout["viewKey"], "use": "voice", "model": submitUseUse["model"]})
    else:
        submitUseName = dialogValue(submitUseDialog, "name").strip()
        askCall(submitUseState, "feature-use", submitUseUse["model"], callWords("feature-preset", submitUseUse["model"]) + (["--name", submitUseName] if submitUseName else []), None,
                {"viewKey": submitUseAbout["viewKey"], "use": "preset", "model": submitUseUse["model"]})
    submitUseState.notice = "%s asked of the tooling: %s" % (submitUseUse["use"], submitUseUse["model"])
    submitUseState.noticeOf = None
    return None


DIALOG_HANDLERS["feature-ask"] = submitFeatureUse
DIALOG_HANDLERS["feature-voice"] = submitFeatureUse
DIALOG_HANDLERS["feature-preset"] = submitFeatureUse
ACTION_HANDLERS["featureuse"] = askFeatureUse
ACTION_FITS["featureuse"] = lambda fitUseState, fitUseRow: bool(fitUseRow and fitUseRow.get("featureUse"))


## What the operation printed of a use, for the left pane and the bottom line: the model's reply, the voice file's words, or the preset it made.
def featureUseAnswer(answerText, answerAbout, answerWidth):
    answerUse = answerAbout.get("use", "")
    answerSaid = [answerLine for answerLine in answerText.splitlines() if answerLine.strip()]
    if answerUse == "preset":
        for answerPrinted in answerSaid:
            answerFields = answerPrinted.split("\t")
            if answerFields[0] == "created" and len(answerFields) >= 3:
                return "the preset", fieldLines([("preset", answerFields[1]), ("model", answerFields[2])], answerWidth), "made the preset %s from %s" % (answerFields[1], answerFields[2])
        return "the preset", answerSaid, "the operation printed no row of a preset"
    answerLines = []
    for answerLine in answerText.splitlines():
        answerLines.extend(wrapToCells(answerLine, max(10, answerWidth - 1)) if answerLine.strip() else [""])
    return {"ask": "the answer of %s" % answerAbout.get("model", ""), "voice": "the voice test"}.get(answerUse, "the use"), answerLines or ["the operation printed nothing"], (answerSaid[0] if answerSaid else "the operation printed nothing")[:120]


ACTION_ANSWERS["feature-use"] = featureUseAnswer


## The model list: the installed parts `--manager-feature-list` says are chat models (`part=chat`); the preset is made by `--manager-feature-preset <model> [--name <preset>]`.
FEATURE_MODELS_READ = "full:feature-models"
DIALOGS["preset-local"] = {"title": "New local preset", "feeds": "featureuse", "reads": ("full:{kind}",), "first": "model",
                           "controls": ({"name": "about", "kind": "text"},
                                        {"name": "model", "kind": "list", "label": "Model", "required": "nothing is made: no installed model is chosen"},
                                        {"name": "name", "kind": "input", "label": "Name of the preset, or none for `local`"}),
                           "buttons": (("make", "Make"), ("cancel", "Cancel"))}
readingDialogs("preset-local")


def openLocalPreset(openState):
    openState.answer = None
    openState.plans.pop(FEATURE_MODELS_READ, None)
    openState.forced.add(FEATURE_MODELS_READ)
    openDialog(openState, "preset-local", {"about": {"lines": ["The chat models installed on this machine are being read."]},
                                       "model": {"options": [("", "reading the installed models")], "value": ""}},
               {"target": {"kind": "feature-models", "id": "models", "level": "", "read": ["--manager-feature-list"]}, "filled": False, "viewKey": viewKeyOf(openState)}, "New local preset")
    return ""


## At every turn while the dialog is open: once the list has come, the installed chat models stand in the select, none chosen, or why there are none.
def fillLocalPreset(fillPresetState, fillPresetDialog):
    fillPresetAbout = fillPresetDialog["about"]
    if fillPresetAbout["filled"]:
        return
    fillPresetPlan = fillPresetState.plans.get(FEATURE_MODELS_READ)
    if fillPresetPlan is None or fillPresetPlan["words"] != readWords(READS[FEATURE_MODELS_READ], fillPresetState, {"_operation": fillPresetAbout["target"]["read"]}, False):
        return
    fillPresetState.plans.pop(FEATURE_MODELS_READ, None)
    fillPresetAbout["filled"] = True
    fillPresetModels = []
    for fillPresetPrinted in fillPresetPlan["rows"].split("\n"):
        fillPresetFields = fillPresetPrinted.split("\t")
        if fillPresetFields[0] != "part" or len(fillPresetFields) <= len(FEATURE_FIELDS):
            continue
        fillPresetHeld = dict(zip(FEATURE_FIELDS, fillPresetFields[1:]))
        if fillPresetHeld["state"] == "installed" and featureDetail(fillPresetHeld, "part") == "chat":
            fillPresetModels.append(fillPresetHeld["part"])
    fillPresetControl = dialogControl(fillPresetDialog, "model")
    fillPresetControl["options"] = [SLOT_CHOOSE_FIRST] + [(fillPresetOne, fillPresetOne) for fillPresetOne in fillPresetModels]
    fillPresetControl["value"], fillPresetControl["at"] = "", 0
    dialogControl(fillPresetDialog, "about")["lines"] = (["One of the chat models installed on this machine; the preset speaks to it through the `local` CLI service."] if fillPresetModels else
                                               ["No chat model is installed: %s" % (fillPresetPlan["error"] or "install one in Optional Features first")])


def submitLocalPreset(submitPresetState, submitPresetDialog, submitPresetButton):
    submitPresetModel = dialogValue(submitPresetDialog, "model")
    submitPresetName = dialogValue(submitPresetDialog, "name").strip()
    askCall(submitPresetState, "feature-use", submitPresetModel, callWords("feature-preset", submitPresetModel) + (["--name", submitPresetName] if submitPresetName else []), None,
            {"viewKey": submitPresetDialog["about"]["viewKey"], "use": "preset", "model": submitPresetModel})
    submitPresetState.notice = "preset asked of the tooling: %s" % submitPresetModel
    submitPresetState.noticeOf = None
    return None


DIALOG_HANDLERS["preset-local"] = submitLocalPreset
DIALOG_FILLS["preset-local"] = fillLocalPreset
registerCliForm("local", "a local preset: one of the chat models installed on this machine", openLocalPreset)


## `--manager-feature-models [--profile <p>] [--all]` prints the plan without `--yes` and installs the missing parts with it; the dialog runs it with `--yes` only for the choices whose plan was shown and is not blocked.
FEATURE_SET_READ = "full:feature-set"
FEATURE_SET_PROFILES = (("", "the profile of this host"), ("shared-cpu", "shared-cpu"), ("big-cpu", "big-cpu"), ("gpu", "gpu"))
FEATURE_SET_ALL = ("all", "all the chat models of the list, in place of the one of the profile")
DIALOGS["feature-set"] = {"title": "Install the agreed set", "feeds": "featureset", "reads": ("full:{kind}",), "first": "profile",
                          "controls": ({"name": "about", "kind": "text"},
                                       {"name": "profile", "kind": "radios", "label": "Profile"},
                                       {"name": "all", "kind": "checks", "label": "Models"}),
                          "buttons": (("run", "Install"), ("plan", "Show the plan"), ("cancel", "Cancel"))}
readingDialogs("feature-set")


## Opens the dialog on the host's own profile, and asks for the plan of that choice.
def askFeatureSet(askSetState, askSetRow):
    askSetState.answer = None
    askSetState.plans.pop(FEATURE_SET_READ, None)
    askSetState.forced.add(FEATURE_SET_READ)
    openDialog(askSetState, "feature-set", {"about": {"lines": ["The plan is being read; nothing is installed by reading it."]},
                                      "profile": {"options": list(FEATURE_SET_PROFILES), "value": ""}, "all": {"options": [FEATURE_SET_ALL]}},
               {"target": {"kind": "feature-set", "id": "set", "level": "", "read": ["--manager-feature-models"]}, "plan": None, "asked": ("", False), "viewKey": viewKeyOf(askSetState)}, "Install the agreed set")
    return ""


## At every turn while the dialog is open: once the plan for the choice asked has answered, it stands in the dialog, or why it could not be made.
def fillFeatureSet(fillSetState, fillSetDialog):
    fillSetAbout = fillSetDialog["about"]
    if fillSetAbout["plan"] is not None:
        return
    fillSetPlan = fillSetState.plans.get(FEATURE_SET_READ)
    if fillSetPlan is None or fillSetPlan["words"] != readWords(READS[FEATURE_SET_READ], fillSetState, {"_operation": fillSetAbout["target"]["read"]}, False):
        return
    fillSetState.plans.pop(FEATURE_SET_READ, None)
    ## The plan printed without `--yes` as dialog lines: the set and its profile, each part with its state and fetch, and the total against the free space.
    fillSetLines, fillSetBlocked, fillSetSeen = [], False, False
    for fillSetPrinted in fillSetPlan["rows"].split("\n"):
        fillSetFields = fillSetPrinted.split("\t")
        if fillSetFields[0] == "set" and len(fillSetFields) >= 4:
            fillSetLines.append(("set", "%s parts, by %s" % (fillSetFields[2], "the profile %s" % fillSetFields[1] if fillSetFields[3] == "profile" else "all the chat models")))
        elif fillSetFields[0] == "model" and len(fillSetFields) >= 7:
            fillSetLines.append((fillSetFields[3], "%s, %s, %s%s" % (fillSetFields[2], FEATURE_STATE_WORDS.get(fillSetFields[4], fillSetFields[4]), shortBytes(fillSetFields[5]) if fillSetFields[5] != "-" else "size not said", " (default)" if fillSetFields[6] == "yes" else "")))
        elif fillSetFields[0] == "total" and len(fillSetFields) >= 4:
            fillSetSeen = True
            fillSetBlocked = fillSetFields[3] == "yes"
            fillSetLines.append(("to fetch", shortBytes(fillSetFields[1])))
            fillSetLines.append(("free space", shortBytes(fillSetFields[2])))
            fillSetLines.append(("blocked", "yes: it does not fit, nothing can be installed" if fillSetBlocked else "no"))
    if not fillSetSeen:
        fillSetAbout["plan"] = {"blocked": True, "choice": fillSetAbout["asked"]}
        fillSetLines = ["No plan could be made: %s" % (fillSetPlan["error"] or "the operation printed no total")]
    else:
        fillSetAbout["plan"] = {"blocked": fillSetBlocked, "choice": fillSetAbout["asked"]}
        if fillSetPlan["error"] and fillSetBlocked:
            fillSetLines.append("the operation says: %s" % fillSetPlan["error"])
        fillSetLines.append("Install runs it, in a window that follows what it writes. Show the plan asks again for other choices." if not fillSetBlocked else "Blocked: Install does nothing.")
    dialogControl(fillSetDialog, "about")["lines"] = fillSetLines


## Show the plan asks again for the choices that stand; Install runs the plan shown, only if it is for those choices and is not blocked.
def submitFeatureSet(submitSetState, submitSetDialog, submitSetButton):
    submitSetAbout = submitSetDialog["about"]
    submitSetChoice = (dialogValue(submitSetDialog, "profile"), "all" in dialogValue(submitSetDialog, "all"))
    if submitSetButton == "plan":
        submitSetAbout["target"]["read"] = ["--manager-feature-models"] + (["--profile", submitSetChoice[0]] if submitSetChoice[0] else []) + (["--all"] if submitSetChoice[1] else [])
        submitSetAbout["plan"], submitSetAbout["asked"] = None, submitSetChoice
        submitSetState.plans.pop(FEATURE_SET_READ, None)
        submitSetState.forced.add(FEATURE_SET_READ)
        dialogControl(submitSetDialog, "about")["lines"] = ["The plan is being read; nothing is installed by reading it."]
        return "the plan for these choices is being read"
    if submitSetAbout["plan"] is None:
        return "the plan is being read: Install waits for it"
    if submitSetAbout["plan"]["choice"] != submitSetChoice:
        return "the plan shown is for other choices: press Show the plan"
    if submitSetAbout["plan"]["blocked"]:
        return "the plan is blocked: nothing can be installed"
    closeDialog(submitSetState)
    runFollowed(submitSetState, "Install the agreed set", ["--manager-feature-models"] + (["--profile", submitSetChoice[0]] if submitSetChoice[0] else []) + (["--all"] if submitSetChoice[1] else []) + ["--yes"])
    return None


DIALOG_HANDLERS["feature-set"] = submitFeatureSet
DIALOG_FILLS["feature-set"] = fillFeatureSet
ACTION_HANDLERS["featureset"] = askFeatureSet
ACTION_FITS["featureset"] = lambda fitSetState, fitSetRow: fitSetRow is not None


registerPlugin({
    "name": "features",
    "apps": ("agents", "local"),
    ## A root of its own, in the setup group, so a user looking for an install finds it; what a plugin's declarations say is below its root.
    "root": {"id": "features", "label": "Optional Features", "go": "Optional ~F~eatures", "group": "setup"},
    "focus": {"features": "featuresFocus"},
    "summaries": {"features": {"lines": "featuresSummary"}},
    "reads": {
        ## The optional features and their parts, as their own check fragments say: read on entering it and when it is asked for, not on the period.
        "list:features": {"operation": ["--manager-feature-list"], "rows": "features", "once": True},
        ## The plan of one command of a part, for the dialog that asks first: read once, when that dialog is open.
        FEATURE_PLAN_READ: {"operation": ["--manager-feature-part"], "rows": "feature-plan", "kind": "plan", "demand": True},
        FEATURE_SET_READ: {"operation": ["--manager-feature-models"], "rows": "feature-plan", "kind": "plan", "demand": True},
        FEATURE_MODELS_READ: {"operation": ["--manager-feature-list"], "rows": "feature-plan", "kind": "plan", "demand": True},
    },
    "commands": (
        {"name": "feature", "keys": ("ENTER",), "menu": ("view", 3), "label": "R~u~n the command", "status": "Run",
         "views": ("features", "@local-ai"), "for": "a command of a part, or a feature or part that is offered one",
         "on": ("features:feature-command", "features:feature", "features:feature-part",
                "@local-ai:feature-command", "@local-ai:feature", "@local-ai:feature-part"), "only": True, "enters": True, "says": "run",
         "does": ("action", "feature")},
        {"name": "featureset", "keys": ("i",), "menu": ("view", 3), "label": "~I~nstall the agreed set", "status": "Install", "window": "list",
         "views": ("features", "@local-ai"), "for": "the agreed set of models", "on": ("features:feature", "features:feature-part", "features:feature-command", "features:up",
                                                                                    "@local-ai:feature", "@local-ai:feature-part", "@local-ai:feature-command", "@local-ai:feature-use", "@local-ai:up"),
         "only": True, "says": "install", "does": ("action", "featureset")},
    ),
})

registerPlugin({
    "name": "local-ai",
    "apps": ("agents",),
    "mount": "machine",
    "root": {"id": "local-ai", "label": "Local AI"},
    "focus": {"local-ai": "featuresFocus"},
    "summaries": {"local-ai": {"lines": "featuresSummary"}},
    "reads": {
        ## The parts of the local AI, as its own check fragment says: read on entering it and when it is asked for, not on the period.
        "list:local-ai": {"operation": ["--manager-feature-list"], "rows": "features-ai", "once": True},
    },
    "commands": (
        {"name": "featureuse", "keys": ("ENTER",), "menu": ("view", 3), "label": "~U~se the part", "status": "Use",
         "views": ("local-ai",), "for": "a use of a part of the local AI", "on": ("local-ai:feature-use",), "only": True, "enters": True, "says": "use",
         "does": ("action", "featureuse")},
    ),
})
