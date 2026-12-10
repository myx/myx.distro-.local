##
## LocalManagerScreen.Scopes.py -- the folder `Scope Settings` of the root Settings: every scope of settings of this workspace, each a folder of its variables, to see, edit, clear and delete.
## A part of the manager screen (LocalManagerScreen.py): executed in its namespace after `myx.distro-agents`; plain text, never run by itself.
## A plugin mounted on `Settings` whose operations are `--manager-scope-*` (LocalTools.ManagerScope.include): it draws what they print and writes no file; a credential shows in its one form.
##

## The fields of a `scope` row (after its first) and of a `key` row.
SCOPE_FIELDS = ("id", "label", "keys", "clear", "delete", "file")
SCOPE_KEY_FIELDS = ("name", "state", "value", "type", "description", "kind", "takes")
## The read that gives one value whole, and what the forms say meanwhile.
SCOPE_VALUE_READ = "full:scope-value"
SCOPE_SAYS = {
    "form": "Its value is shown in the form of a credential: its first quarter, then * for the rest. Reveal (Ctrl-R) shows it whole until this closes.",
    "reading": "its value is being read",
    "failed": "its value could not be read: %s",
    "wait": "nothing is saved yet: its value is still being read",
    "unset": "The variable is taken out of the file of its scope; the other variables stay. It is the setting reader of the scope that takes it out.",
    "clear": "Every variable of the scope is taken out of its file, one by one; the file and the other scopes stay.",
    "reset": "Every variable of the scope that a declaration gives a default is taken out of its file, so it reads that default again; the file and the other scopes stay. A scope holding a variable that declares no default is refused whole.",
    "delete": "The scope is deleted: its file is removed, and every variable of it with it.",
}
## The dialogs: a variable edited, a credential edited, a variable taken out, a scope cleared, a scope deleted.
DIALOGS["scope-edit"] = {"title": "Edit", "feeds": "scopeedit", "first": "words", "reads": ("full:{kind}",),
                         "controls": ({"name": "about", "kind": "text"},
                                      {"name": "words", "kind": "input", "label": "Its value"}),
                         "buttons": (("ok", "OK"), ("cancel", "Cancel"))}
DIALOGS["scope-credential"] = {"title": "Edit", "feeds": "scopeedit", "first": "words", "reads": ("full:{kind}",),
                               "controls": ({"name": "about", "kind": "text"},
                                            {"name": "words", "kind": "input", "label": "Its value"}),
                               "buttons": (("ok", "OK"), ("reveal", "Reveal"), ("cancel", "Cancel"))}
DIALOGS["scope-unset"] = {"title": "Delete", "feeds": "scopeunset",
                          "controls": ({"name": "about", "kind": "text"},),
                          "buttons": (("ok", "Delete"), ("cancel", "Cancel"))}
DIALOGS["scope-clear"] = {"title": "Clear", "feeds": "scopeclear",
                          "controls": ({"name": "about", "kind": "text"},
                                       {"name": "word", "kind": "input", "label": "Type %s to clear" % KILL_WORD, "exactly": KILL_WORD,
                                        "required": "nothing is cleared: the word typed is not %s" % KILL_WORD}),
                          "buttons": (("ok", "Clear"), ("cancel", "Cancel"))}
DIALOGS["scope-delete"] = {"title": "Delete", "feeds": "scopedelete",
                           "controls": ({"name": "about", "kind": "text"},
                                        {"name": "word", "kind": "input", "label": "Type %s to delete" % KILL_WORD, "exactly": KILL_WORD,
                                         "required": "nothing is deleted: the word typed is not %s" % KILL_WORD}),
                           "buttons": (("ok", "Delete"), ("cancel", "Cancel"))}
DIALOGS["scope-reset"] = {"title": "Reset", "feeds": "scopereset",
                          "controls": ({"name": "about", "kind": "text"},
                                       {"name": "word", "kind": "input", "label": "Type %s to reset" % KILL_WORD, "exactly": KILL_WORD,
                                        "required": "nothing is reset: the word typed is not %s" % KILL_WORD}),
                          "buttons": (("ok", "Reset"), ("cancel", "Cancel"))}
DIALOGS["scope-add-var"] = {"title": "Add a variable", "feeds": "scopeaddvar", "first": "name",
                            "controls": ({"name": "about", "kind": "text"},
                                         {"name": "name", "kind": "input", "label": "Its name (letters, digits and _)", "required": "nothing is added: the variable has no name yet"}),
                            "buttons": (("ok", "Next"), ("cancel", "Cancel"))}
DIALOGS["scope-add-scope"] = {"title": "Add a scope", "feeds": "scopeaddscope", "first": "id",
                              "controls": ({"name": "about", "kind": "text"},
                                           {"name": "id", "kind": "input", "label": "Its id, <subsystem>:<name>", "required": "nothing is made: the scope has no id yet"}),
                              "buttons": (("ok", "Make"), ("cancel", "Cancel"))}
readingDialogs("scope-edit", "scope-credential")

CALLS["scope-set"] = ["--manager-scope-set", "{id}"]
CALLS["scope-unset"] = ["--manager-scope-unset", "{id}"]
CALLS["scope-clear"] = ["--manager-scope-clear", "{id}"]
CALLS["scope-reset"] = ["--manager-scope-reset", "{id}"]
CALLS["scope-delete"] = ["--manager-scope-delete", "{id}"]
CALLS["scope-new"] = ["--manager-scope-new"]


## The rows of `--manager-scope-list`: one folder per scope, its variable count at the end of its row.
def parseScopeLevels(parseScopeReadKey, parseScopeLevel, parseScopeText):
    parseScopeRows = []
    for parseScopePrinted in parseScopeText.split("\n"):
        parseScopeFields = parseScopePrinted.split("\t")
        if parseScopeFields[0] != "scope" or len(parseScopeFields) <= len(SCOPE_FIELDS):
            continue
        parseScopeHeld = dict(zip(SCOPE_FIELDS, parseScopeFields[1:]))
        parseScopeRow = newRow(parseScopeHeld["id"], unspaced(parseScopeHeld["label"]), "scope", True, parseScopeFields)
        parseScopeRow["scope"] = parseScopeHeld
        parseScopeRow["tail"] = parseScopeHeld["keys"]
        parseScopeRows.append(parseScopeRow)
    return {parseScopeLevel: parseScopeRows}


## The rows of `--manager-scope-read`: one per variable in file order, one that holds nothing marked `empty`; the scope is each row's too.
def parseScopeKeyLevels(parseKeyReadKey, parseKeyLevel, parseKeyText):
    parseKeyRows = []
    parseKeyScope = None
    for parseKeyPrinted in parseKeyText.split("\n"):
        parseKeyFields = parseKeyPrinted.split("\t")
        if parseKeyFields[0] == "scope" and len(parseKeyFields) > len(SCOPE_FIELDS):
            parseKeyScope = dict(zip(SCOPE_FIELDS, parseKeyFields[1:]))
        elif parseKeyFields[0] == "key" and len(parseKeyFields) > 5 and parseKeyScope is not None:
            ## a key row with no kind and no list is a text
            parseKeyHeld = dict(dict(zip(SCOPE_KEY_FIELDS, ("", "", "", "", "", "-", "-"))), **dict(zip(SCOPE_KEY_FIELDS, parseKeyFields[1:])), scope=parseKeyScope["id"], scopeLabel=unspaced(parseKeyScope["label"]))
            parseKeyRow = newRow(parseKeyHeld["name"], parseKeyHeld["name"], "scope-key", False, parseKeyFields)
            parseKeyRow["scopeKey"] = parseKeyHeld
            if parseKeyHeld["state"] == "missing":
                parseKeyRow["tail"] = "empty"
                parseKeyRow["look"] = DIM
            parseKeyRows.append(parseKeyRow)
    return {parseKeyLevel: parseKeyRows}


ROW_FORMS["scopes"] = {"parse": parseScopeLevels}
ROW_FORMS["scope-keys"] = {"parse": parseScopeKeyLevels}
ROW_FORMS["declared"] = {"parse": lambda formDeclaredReadKey, formDeclaredLevel, formDeclaredText: (parseDigestLevels("list:settings", formDeclaredText), {})[1]}


## Left pane of the scopes folder: a table of label, variable count and file; None until the list has been read.
def scopesSummary(summaryState, summaryPath, summaryRow, summaryForm):
    summaryRows = summaryState.rows.get(levelKey(summaryPath))
    if summaryRows is None:
        return None
    summaryHeld = [summaryOne["scope"] for summaryOne in summaryRows if summaryOne.get("scope")]
    if not summaryHeld:
        return [looked("The operation listed no scope.", BOLD)]
    summaryPlace = placer(summaryState)
    return tableSummaryLines(summaryState, ("SCOPE", "KEYS", "FILE"), [[unspaced(summaryOne["label"]), summaryOne["keys"], summaryPlace(absent(summaryOne["file"]) or "-")] for summaryOne in summaryHeld],
                             ("key", "text", "text"))


## Left pane of a scope: a table of its variables and values, a variable holding nothing shown as `-` in the missing colour; None until read.
def scopeKeysSummary(keysSummaryState, keysSummaryPath, keysSummaryRow, keysSummaryForm):
    keysSummaryRows = keysSummaryState.rows.get(levelKey(keysSummaryPath))
    if keysSummaryRows is None:
        return None
    if not keysSummaryRows:
        return [looked("%s holds no variable." % keysSummaryRow["label"], BOLD)]
    return tableSummaryLines(keysSummaryState, ("NAME", "VALUE"), [[keysSummaryOne["scopeKey"]["name"], "-" if keysSummaryOne["scopeKey"]["state"] == "missing" else keysSummaryOne["scopeKey"]["value"]] for keysSummaryOne in keysSummaryRows],
                             ("key", "text"), looks=[[None, LEVEL_WARN if keysSummaryOne["scopeKey"]["state"] == "missing" else None] for keysSummaryOne in keysSummaryRows])


## Left pane of a variable: its name, value and type, and its description beneath where the catalogue has one.
def scopeKeyFocus(focusState, focusRow):
    focusHeld = focusRow.get("scopeKey")
    if focusHeld is None:
        return None
    focusTable = {"kind": "table", "heads": ("NAME", "VALUE", "TYPE"), "rows": [[focusHeld["name"], "-" if focusHeld["state"] == "missing" else focusHeld["value"], focusHeld["type"]]], "kinds": ("key", "text", "enum"),
             "looks": [[None, LEVEL_WARN if focusHeld["state"] == "missing" else None, None]]}
    focusDescribed = unspaced(absent(focusHeld["description"]))
    return {"kind": "sequence", "blocks": [focusTable, {"kind": "markdown", "text": focusDescribed}]} if focusDescribed else focusTable


def scopeKeyFits(fitKeyState, fitKeyRow):
    return bool(fitKeyRow and fitKeyRow.get("scopeKey"))


## Enter on a variable: its form; the value goes to the operation on its standard input, never in a command word, and an unchanged field saves nothing.
def askScopeEdit(askEditState, askEditRow):
    askEditHeld = askEditRow.get("scopeKey") if askEditRow else None
    if askEditHeld is None:
        return ""
    return askScopeKey(askEditState, askEditHeld)


## The form of one key: that of its kind where the digest declares what it takes, else a text or a credential; the kinds are a registry any part may add to, shared through globals().
SCOPE_KIND_FORMS = globals().setdefault("SCOPE_KIND_FORMS", {})


def scopeChoiceForm(choiceHeld, choiceTakes):
    choiceChoices = [(choicePart.partition("=")[0], unspaced(choicePart.partition("=")[2]) or choicePart.partition("=")[0]) for choicePart in choiceTakes.split(",") if choicePart]
    return {"kind": "choice", "choices": choiceChoices, "range": None} if choiceChoices else None


def scopeNumberForm(numberHeld, numberTakes):
    numberLow, numberDots, numberHigh = numberTakes.partition("..")
    return {"kind": "number", "choices": [], "range": (numberLow, numberHigh)} if ".." in numberTakes and numberLow.isdigit() and numberHigh.isdigit() else None


SCOPE_KIND_FORMS.setdefault("choice", scopeChoiceForm)
SCOPE_KIND_FORMS.setdefault("number", scopeNumberForm)


def askScopeKey(askKeyState, askKeyHeld):
    askKeySecret = askKeyHeld["state"] == "secret-set"
    ## What the operation says the key takes: locked, with why; a choice from its list; a whole number in its range.
    if askKeyHeld.get("kind") == "locked":
        return "%s cannot be edited: %s" % (askKeyHeld["name"], unspaced(absent(askKeyHeld.get("takes", "-"))))
    askKeyDeclared = None
    if not askKeySecret:
        askKeyForm = SCOPE_KIND_FORMS.get(askKeyHeld.get("kind", "-"))
        askKeyTakes = absent(askKeyHeld.get("takes", "-"))
        askKeyDeclared = (askKeyForm(askKeyHeld, askKeyTakes) if askKeyForm and askKeyTakes else None) or declaredLine(askKeyState, askKeyHeld["name"])
    if askKeyDeclared is not None:
        return askScopeDeclared(askKeyState, askKeyHeld["name"], "" if askKeyHeld["state"] == "missing" else askKeyHeld["value"], askKeyHeld["scope"], askKeyHeld["scopeLabel"], askKeyDeclared)
    askKeyState.answer = None
    askKeyState.plans.pop(SCOPE_VALUE_READ, None)
    askKeyAbout = {"key": askKeyHeld, "target": {"kind": "scope-value", "id": askKeyHeld["name"], "level": askKeyHeld["scope"]}, "whole": None,
             "masked": askKeyHeld["value"], "asked": False, "viewKey": viewKeyOf(askKeyState)}
    askKeyLines = [("scope", askKeyHeld["scopeLabel"]), ("variable", askKeyHeld["name"]), ("type", askKeyHeld["type"])]
    if unspaced(absent(askKeyHeld["description"])):
        askKeyLines.append(unspaced(askKeyHeld["description"]))
    if askKeySecret:
        askKeyLines.append(SCOPE_SAYS["form"])
    openDialog(askKeyState, "scope-credential" if askKeySecret else "scope-edit", {"about": {"lines": askKeyLines}, "words": {"value": askKeyHeld["value"] if askKeySecret else ""}},
               askKeyAbout, "Edit: %s" % askKeyHeld["name"])
    if not askKeySecret:
        askKeyState.forced.add(SCOPE_VALUE_READ)
        askKeyAbout["asked"] = True
    return ""


## At every turn while the form is open: puts the value read whole in its field, or says why it could not be read.
def fillScopeEdit(fillEditState, fillEditDialog):
    fillEditAbout = fillEditDialog["about"]
    fillEditTarget = fillEditAbout["target"]
    fillEditPlan = fillEditState.plans.get(SCOPE_VALUE_READ)
    if not fillEditAbout["asked"] or fillEditPlan is None or fillEditPlan["words"] != readWords(READS[SCOPE_VALUE_READ], fillEditState, {"id": fillEditTarget["id"], "level": fillEditTarget["level"]}, False):
        return
    fillEditState.plans.pop(SCOPE_VALUE_READ, None)
    fillEditAbout["asked"] = False
    if fillEditPlan["error"]:
        fillEditDialog["says"] = SCOPE_SAYS["failed"] % fillEditPlan["error"]
        return
    fillEditAbout["whole"] = fillEditPlan["rows"]
    dialogControl(fillEditDialog, "words")["value"] = fillEditPlan["rows"]
    if fillEditDialog["name"] == "scope-credential":
        revealedShown(fillEditDialog, fillEditPlan["rows"])
    fillEditDialog["says"] = ""


## OK saves a changed field through the operation; Reveal reads the value whole, once, and fillScopeEdit shows it.
def submitScopeEdit(submitEditState, submitEditDialog, submitEditButton):
    submitEditAbout = submitEditDialog["about"]
    if submitEditButton == "reveal":
        submitEditState.plans.pop(SCOPE_VALUE_READ, None)
        submitEditState.forced.add(SCOPE_VALUE_READ)
        submitEditAbout["asked"] = True
        return SCOPE_SAYS["reading"]
    submitEditHeld = submitEditAbout["key"]
    submitEditValue = dialogValue(submitEditDialog, "words")
    if submitEditDialog["name"] == "scope-edit" and submitEditAbout["whole"] is None:
        return SCOPE_SAYS["wait"]
    if submitEditValue in (submitEditAbout["masked"], submitEditAbout["whole"]) or "\n" in submitEditValue:
        return None
    askCall(submitEditState, "scope", "%s/%s" % (submitEditHeld["scope"], submitEditHeld["name"]), callWords("scope-set", submitEditHeld["scope"]) + [submitEditHeld["name"]], submitEditValue,
            {"viewKey": submitEditAbout["viewKey"], "says": "saved %s in %s" % (submitEditHeld["name"], submitEditHeld["scopeLabel"])})
    submitEditState.notice = "save asked of the tooling: %s" % submitEditHeld["name"]
    submitEditState.noticeOf = None
    return None


ACTION_HANDLERS["scopeedit"] = askScopeEdit
ACTION_FITS["scopeedit"] = scopeKeyFits
ACTION_REFUSALS["scopeedit"] = lambda refuseScopeeditState, refuseScopeeditRow: "that is no variable of a scope"
DIALOG_HANDLERS["scope-edit"] = submitScopeEdit
DIALOG_HANDLERS["scope-credential"] = submitScopeEdit
DIALOG_FILLS["scope-edit"] = fillScopeEdit
DIALOG_FILLS["scope-credential"] = fillScopeEdit
DIALOG_KEYS["scope-credential"] = ("CTRL-r", "Reveal", lambda keyScopeCredentialState, keyScopeCredentialDialog: pressButton(keyScopeCredentialState, "reveal"))
PLAN_FORMS["scope-value"] = formRow("scope-value", lambda planScopeValueText: planScopeValueText.rstrip("\n"), "reading-dialog")


def scopeClearFits(fitClearState, fitClearRow):
    return bool(fitClearRow and fitClearRow.get("scope")) and fitClearRow["scope"]["clear"] == "yes"


def scopeDeleteFits(fitDeleteState, fitDeleteRow):
    return bool(fitDeleteRow and fitDeleteRow.get("scope")) and fitDeleteRow["scope"]["delete"] == "yes"


## `d` on a variable: asked first; a variable the scope does not hold is refused in the status line.
def askScopeUnset(askUnsetState, askUnsetRow):
    askUnsetHeld = askUnsetRow.get("scopeKey") if askUnsetRow else None
    if askUnsetHeld is None:
        return ""
    if askUnsetHeld["state"] == "missing":
        return "the key holds nothing"
    askUnsetState.answer = None
    openDialog(askUnsetState, "scope-unset", {"about": {"lines": [("scope", askUnsetHeld["scopeLabel"]), ("variable", askUnsetHeld["name"]), SCOPE_SAYS["unset"]]}},
               {"scope": askUnsetHeld["scope"], "name": askUnsetHeld["name"], "label": askUnsetHeld["scopeLabel"], "viewKey": viewKeyOf(askUnsetState)}, "Delete: %s" % askUnsetHeld["name"])
    return ""


def submitScopeUnset(submitUnsetState, submitUnsetDialog, submitUnsetButton):
    submitUnsetAbout = submitUnsetDialog["about"]
    askCall(submitUnsetState, "scope", "%s/%s" % (submitUnsetAbout["scope"], submitUnsetAbout["name"]), callWords("scope-unset", submitUnsetAbout["scope"]) + [submitUnsetAbout["name"]], None,
            {"viewKey": submitUnsetAbout["viewKey"], "says": "removed %s from %s" % (submitUnsetAbout["name"], submitUnsetAbout["label"])})
    submitUnsetState.notice = "removal asked of the tooling: %s" % submitUnsetAbout["name"]
    submitUnsetState.noticeOf = None
    return None


## `R` and `c` on a scope: asked first by the word typed whole; OK resets or clears the scope through the operation.
def askScopeWhole(askWholeState, askWholeRow, askWholeWhat):
    askWholeHeld = askWholeRow.get("scope") if askWholeRow else None
    if askWholeHeld is None:
        return ""
    askWholeState.answer = None
    openDialog(askWholeState, "scope-" + askWholeWhat, {"about": {"lines": [("scope", unspaced(askWholeHeld["label"])), ("variables", askWholeHeld["keys"]), SCOPE_SAYS[askWholeWhat]]}},
               {"scope": askWholeHeld["id"], "label": unspaced(askWholeHeld["label"]), "what": askWholeWhat, "viewKey": viewKeyOf(askWholeState)},
               "%s: %s" % (askWholeWhat.capitalize(), unspaced(askWholeHeld["label"])))
    return ""


def submitScopeWhole(submitWholeState, submitWholeDialog, submitWholeButton):
    submitWholeAbout = submitWholeDialog["about"]
    askCall(submitWholeState, "scope", submitWholeAbout["scope"], callWords("scope-" + submitWholeAbout["what"], submitWholeAbout["scope"]), None,
            {"viewKey": submitWholeAbout["viewKey"], "says": "%s %s" % ({"clear": "cleared", "reset": "reset", "delete": "deleted"}.get(submitWholeAbout["what"], submitWholeAbout["what"]), submitWholeAbout["label"])})
    submitWholeState.notice = "%s asked of the tooling: %s" % (submitWholeAbout["what"], submitWholeAbout["label"])
    submitWholeState.noticeOf = None
    if submitWholeAbout["what"] == "delete":
        ## the scope is about to go: leave it, forget what was read of it and drop its row; the list read after the operation brings it back if it was kept
        submitWholeGone = submitWholeAbout["scope"]
        if submitWholeGone in submitWholeState.path:
            submitWholeState.path = submitWholeState.path[:submitWholeState.path.index(submitWholeGone)]
        for submitWholeKey in [submitWholeHeld for submitWholeHeld in submitWholeState.plans if submitWholeGone in submitWholeHeld]:
            submitWholeState.plans.pop(submitWholeKey)
        for submitWholeKey in [submitWholeHeld for submitWholeHeld in submitWholeState.rows if submitWholeGone in submitWholeHeld]:
            submitWholeState.rows.pop(submitWholeKey)
        submitWholeListed = pluginLevel("scopes")
        if submitWholeState.rows.get(submitWholeListed) is not None:
            submitWholeState.rows[submitWholeListed] = [submitWholeOne for submitWholeOne in submitWholeState.rows[submitWholeListed] if submitWholeOne["id"] != submitWholeGone]
        submitWholeState.view.pop("blocksFor", None)
    return None


## `n` in a scope: a variable added; a name the console knows opens the form of its kind, any other a text.
def askScopeAddVar(askVarState, askVarRow):
    askVarScope = next((askVarOne["scope"] for askVarOne in askVarState.rows.get(pluginLevel("scopes")) or () if askVarOne.get("scope") and askVarOne["id"] == askVarState.path[-1]), None)
    if askVarScope is None:
        return "Add a variable inside a scope."
    askVarState.answer = None
    openDialog(askVarState, "scope-add-var", {"about": {"lines": [("scope", unspaced(askVarScope["label"])), "The name of the variable. A name the console knows for this scope is edited by its kind; any other as a text."]},
                                          "name": {"value": ""}},
               {"scope": askVarScope["id"], "label": unspaced(askVarScope["label"]), "viewKey": viewKeyOf(askVarState)}, "Add a variable")
    return ""


def submitScopeAddVar(submitVarState, submitVarDialog, submitVarButton):
    submitVarAbout = submitVarDialog["about"]
    submitVarName = dialogValue(submitVarDialog, "name").strip()
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", submitVarName):
        return "nothing is added: a name is letters, digits and _, not led by a digit"
    closeDialog(submitVarState)
    return askScopeKey(submitVarState, next((submitVarOne["scopeKey"] for submitVarOne in submitVarState.rows.get(levelKey(submitVarState.path)) or () if submitVarOne.get("scopeKey") and submitVarOne["scopeKey"]["name"] == submitVarName), None) or {"name": submitVarName, "state": "missing", "value": "-", "type": "setting", "description": "-", "scope": submitVarAbout["scope"], "scopeLabel": submitVarAbout["label"], "kind": "-", "takes": "-"})


## `n` among the scopes: one made; its id is a subsystem that registered how to make one, and a name.
def askScopeAddScope(askScopeState, askScopeRow):
    askScopePrefixes = sorted(set(askScopeOne["scope"]["id"].partition(":")[0] + ":" for askScopeOne in askScopeState.rows.get(pluginLevel("scopes")) or () if askScopeOne.get("scope") and askScopeOne["scope"].get("delete") == "yes"))
    askScopeState.answer = None
    openDialog(askScopeState, "scope-add-scope", {"about": {"lines": ["The id is a subsystem and a name: %s<name>. The variables are added once it is made." % ("/".join(askScopePrefixes) if askScopePrefixes else "<subsystem>:")]},
                                           "id": {"value": askScopePrefixes[0] if askScopePrefixes else ""}},
               {"viewKey": viewKeyOf(askScopeState)}, "Add a scope")
    return ""


def submitScopeAddScope(submitScopeState, submitScopeDialog, submitScopeButton):
    submitScopeId = dialogValue(submitScopeDialog, "id").strip()
    if ":" not in submitScopeId or not submitScopeId.partition(":")[2]:
        return "nothing is made: the id is <subsystem>:<name>"
    askCall(submitScopeState, "scope", "new/%s" % submitScopeId, callWords("scope-new") + [submitScopeId], None, {"viewKey": submitScopeDialog["about"]["viewKey"], "says": "made the scope %s" % submitScopeId})
    submitScopeState.notice = "the scope is asked of the tooling: %s" % submitScopeId
    submitScopeState.noticeOf = None
    return None


ACTION_HANDLERS["scopeaddvar"] = askScopeAddVar
ACTION_FITS["scopeaddvar"] = lambda fitScopeaddvarState, fitScopeaddvarRow: len(fitScopeaddvarState.path) > len(pluginPath("scopes") or ())
ACTION_REFUSALS["scopeaddvar"] = lambda refuseScopeaddvarState, refuseScopeaddvarRow: "a variable is added inside a scope"
ACTION_HANDLERS["scopeaddscope"] = askScopeAddScope
ACTION_FITS["scopeaddscope"] = lambda fitScopeaddscopeState, fitScopeaddscopeRow: True
ACTION_REFUSALS["scopeaddscope"] = lambda refuseScopeaddscopeState, refuseScopeaddscopeRow: ""
DIALOG_HANDLERS["scope-add-var"] = submitScopeAddVar
DIALOG_HANDLERS["scope-add-scope"] = submitScopeAddScope

ACTION_HANDLERS["scopeunset"] = askScopeUnset
ACTION_FITS["scopeunset"] = scopeKeyFits
ACTION_REFUSALS["scopeunset"] = lambda refuseScopeunsetState, refuseScopeunsetRow: "that is no variable of a scope"
ACTION_HANDLERS["scopeclear"] = lambda handleScopeclearState, handleScopeclearRow: askScopeWhole(handleScopeclearState, handleScopeclearRow, "clear")
ACTION_FITS["scopeclear"] = scopeClearFits
ACTION_REFUSALS["scopeclear"] = lambda refuseScopeclearState, refuseScopeclearRow: "it holds no variable to take out" if (refuseScopeclearRow and refuseScopeclearRow.get("scope")) else "that is no scope"
ACTION_HANDLERS["scopedelete"] = lambda handleScopedeleteState, handleScopedeleteRow: askScopeWhole(handleScopedeleteState, handleScopedeleteRow, "delete")
ACTION_FITS["scopedelete"] = scopeDeleteFits
ACTION_REFUSALS["scopedelete"] = lambda refuseScopedeleteState, refuseScopedeleteRow: ("it is the workspace's own or the user's own, one of each: it is cleared, never deleted" if (refuseScopedeleteRow and refuseScopedeleteRow.get("scope"))
                                                       else "that is no scope")
ACTION_HANDLERS["scopereset"] = lambda handleScoperesetState, handleScoperesetRow: askScopeWhole(handleScoperesetState, handleScoperesetRow, "reset")
ACTION_FITS["scopereset"] = scopeClearFits
ACTION_REFUSALS["scopereset"] = lambda refuseScoperesetState, refuseScoperesetRow: "it holds no variable to reset" if (refuseScoperesetRow and refuseScoperesetRow.get("scope")) else "that is no scope"
DIALOG_HANDLERS["scope-unset"] = submitScopeUnset
DIALOG_HANDLERS["scope-clear"] = submitScopeWhole
DIALOG_HANDLERS["scope-reset"] = submitScopeWhole
DIALOG_HANDLERS["scope-delete"] = submitScopeWhole


## The row an operation of a scope printed (`saved`, `removed`, `cleared`, `reset`, `deleted`, `created`), set out for the left pane and the status line.
def scopeAnswer(answerText, answerAbout, answerWidth):
    for answerPrinted in answerText.splitlines():
        answerFields = answerPrinted.split("\t")
        if answerFields[0] in ("saved", "removed", "cleared", "reset", "deleted", "created") and len(answerFields) >= 2:
            return "the change", fieldLines([(answerFields[0], " ".join(answerFields[1:]))], answerWidth), answerAbout.get("says", answerFields[0])
    return "the change", [answerLine for answerLine in answerText.splitlines() if answerLine.strip()], "the operation printed no row of what it did"


ACTION_ANSWERS["scope"] = scopeAnswer


registerPlugin({
    "name": "scopes",
    "apps": ("agents", "local", "source", "deploy", "remote"),
    "mount": "settings",
    "root": {"id": "scopes", "label": "Scope Settings"},
    "focus": {"scopes/*": "scopeKeyFocus"},
    "summaries": {
        "scopes": {"lines": "scopesSummary"},
        "scopes/*": {"lines": "scopeKeysSummary"},
    },
    "reads": {
        ## The scopes, a row each; read on entering and again after a change.
        "list:scopes": {"operation": ["--manager-scope-list"], "rows": "scopes", "once": True},
        ## One scope: its variables, a credential in its one form.
        "list:scopes/*": {"operation": ["--manager-scope-read", "{level}"], "rows": "scope-keys", "once": True, "also": ("list:declared",)},
        ## The digest, once, for the lines declaring what a key takes; it fills no list.
        "list:declared": {"operation": ["--manager-config-digest", "--full"], "rows": "declared", "once": True},
        ## One value whole, read when a form asks for it by the scope and the name and never before.
        SCOPE_VALUE_READ: {"operation": ["--manager-scope-reveal", "{level}", "{id}"], "rows": "scope-value", "kind": "plan", "demand": True},
    },
    "commands": (
        {"name": "scopeedit", "keys": ("ENTER",), "menu": ("view", 3), "label": "~E~dit the variable", "status": "Edit", "window": "list",
         "views": ("scopes/*",), "for": "a variable", "on": ("scopes/*:scope-key",), "only": True, "enters": True, "says": "edit",
         "does": ("action", "scopeedit"), "calls": ("scope-set",)},
        {"name": "scopeunset", "keys": ("d",), "menu": ("view", 3), "label": "~D~elete the variable", "status": "Delete", "window": "list",
         "views": ("scopes/*",), "for": "a variable", "on": ("scopes/*:scope-key",), "only": True, "says": "delete",
         "does": ("action", "scopeunset"), "calls": ("scope-unset",)},
        {"name": "scopeaddvar", "keys": ("n",), "menu": ("view", 3), "label": "~N~ew variable", "status": "Add", "window": "list",
         "views": ("scopes/*",), "for": "a variable", "on": ("scopes/*:scope-key", "scopes/*:up"), "only": True, "says": "add",
         "does": ("action", "scopeaddvar"), "calls": ("scope-set",)},
        {"name": "scopeaddscope", "keys": ("n",), "menu": ("view", 3), "label": "~N~ew scope", "status": "Add", "window": "list",
         "views": ("scopes",), "for": "a scope", "on": ("scopes:scope", "scopes:up"), "only": True, "says": "add",
         "does": ("action", "scopeaddscope"), "calls": ("scope-new",)},
        {"name": "scopeclear", "keys": ("c",), "menu": ("view", 3), "label": "~C~lear the scope", "status": "Clear", "window": "list",
         "views": ("scopes",), "for": "a scope", "on": ("scopes:scope",), "only": True, "says": "clear",
         "does": ("action", "scopeclear"), "calls": ("scope-clear",)},
        {"name": "scopereset", "keys": ("R",), "menu": ("view", 3), "label": "~R~eset the scope", "status": "Reset", "window": "list",
         "views": ("scopes",), "for": "a scope", "on": ("scopes:scope",), "only": True, "says": "reset",
         "does": ("action", "scopereset"), "calls": ("scope-reset",)},
        {"name": "scopedelete", "keys": ("D",), "menu": ("view", 3), "label": "~D~elete the scope", "status": "Delete", "window": "list",
         "views": ("scopes",), "for": "a scope", "on": ("scopes:scope",), "only": True, "says": "delete",
         "does": ("action", "scopedelete"), "calls": ("scope-delete",)},
    ),
    ## a scope's variables and the scopes are what the operations print: the key that takes all or only the active has nothing to take there
    "integrates": {"list": {"unfiltered": ("scopes", "scopes/*")}},
})
