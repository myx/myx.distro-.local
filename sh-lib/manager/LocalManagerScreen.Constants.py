##
## LocalManagerScreen.Constants.py -- the vocabulary every part of the manager screen reads: the start root, the calls the screen offers, the keys of the team data and the registries each part writes its entries into; loaded before every other part.
## Each registry is defined here only: a second assignment in a part would replace the dict and drop every registration made before it.
##

## The root the selection is on when the screen starts: the manuals, whose help is where a user starts.
START_ROOT = "manuals"

## The setting of .local, beside MDLT_CONSOLE_HISTORY, that turns every spacer of the list off where it reads `disable`; read from the environment of the start.
SPACERS_VARIABLE = "MDLT_MANAGER_SPACERS"

## The setting of .local, beside the spacers, that stands the list, the main selector, on the left where it reads `left`, and on the right else.
SELECTOR_SIDE_VARIABLE = "MDLT_MANAGER_SELECTOR_SIDE"

## What the root `Team Data` shows: its dashboard blocks, the figures and digest lines (subject, group, key) it reads, and `teamRig`, the one mode an operation that needs a rig is offered in (CLEANUPS).
TEAM_DATA = {
    "blocks": ("team-data", "loop"),
    "data": "team-data", "git": "team-data-git", "loop": "loop",
    "present": ("team-data", "present", "yes"),
    "root": "root",
    "board": "board-",
    "mode": ("workspace", "mode", "MDAT_WORKSPACE_MODE"),
    "full": ("workspace", "mode", "full-team-rig"),
    "remote": ("scopes", None, "TEAM_DATA_GIT_REMOTE"),
    "branch": ("scopes", None, "TEAM_DATA_BRANCH"),
    "teamRig": "team-rig",
    "justAgents": "just-agents",
}

ROOT_TITLE = "/"

ROW_UP = ".."

## What each action asks the tooling for: the operation with its arguments, `{id}` the id of what it acts on; a typed value goes on standard input, never in a word of the command.
CALLS = {
    "kill:session": ["--manager-session-kill", "--session-id", "{id}"],
    "kill:run": ["--manager-session-kill", "--session-id", "{id}", "--run"],
    "control": ["--manager-session-control-start", "--session-id", "{id}"],
    ## a session is paused, and resumed, by its id: its runs hold at their next pause point and nothing of them ends
    "pause": ["--manager-session-pause", "--session-id", "{id}"],
    "resume": ["--manager-session-resume", "--session-id", "{id}"],
    ## the soft stop: the runs are dismissed and end themselves at their next Wait; the hard one is the kill
    "stop:session": ["--manager-session-stop", "--session-id", "{id}"],
    "stop:run": ["--manager-session-stop", "--session-id", "{id}", "--run"],
    ## the restart: a start again of what has stopped or finished, never of what runs
    "restart:session": ["--manager-session-restart", "--session-id", "{id}"],
    "restart:run": ["--manager-session-restart", "--session-id", "{id}", "--run"],
    "launch": ["--spawn-session", "--routine", "{id}"],
    "prompt": ["--spawn-session", "--routine-default"],
    "start": ["--manager-spawn-member", "{id}"],
    ## a pending question is answered, rejected or dismissed by its id; the answer chosen or typed is the word after --answer
    "answer": ["--manager-pending-reply-answer", "--id", "{id}", "--answer"],
    "reject": ["--manager-pending-reply-answer", "--id", "{id}", "--reject"],
    "dismiss": ["--manager-pending-reply-dismiss", "--id", "{id}"],
    ## a setting is saved by its key, the value chosen or typed being the word after it
    "set": ["--manager-config-set", "{id}"],
    ## clearing one key of a scope: the operation deletes the key, the caller names the scope bare
    "clear": ["--agents-config-option", "{id}", "--delete"],
}

## The word that confirms a kill, typed whole.
KILL_WORD = "yes"

## Where what a read says of the store itself, and the whole help of a member, are kept beside the rows of their level: under the level, behind these words.
STORE_OF = "store:"

WHOLE_OF = "whole:"

## Where the chapters of the help are kept, by the level whose read gave them (parseHelpChapters).
CHAPTERS_OF = "chapters:"

## What the read of a member printed of its grants, as kept; the folder of `Permissions` makes its rows of them (memberGrantRows) each time it is drawn.
GRANTS_OF = "store:grants:"

## The private place of the rows of the sessions of the last read of the list: no level is its own; every list of `Activity` and of a member's sessions is made from them (ACTIVITY_LISTS, derivedRows).
SESSIONS_OF = "store:sessions"


## The rule of the locations: a path in a registered location shows as `<place key>:rest`, a rule of the drawing alone; "real": the views where a path stands as it is; "dialogs": the dialogs whose text takes the rule.
PLACED = {
    "real": {"places": None, "consoles": None, "settings": ("workspace",), "configuration": ("workspace",)},
    "dialogs": ("answer", "answer-many", "reply", "reject", "dismiss", "pass", "confirm"),
}


## The forms of rows an app feature adds to those parseLevels reads: by the name a READS entry gives under "rows", the function (readKey, level, text) that gives the levels that read fills.
ROW_FORMS = {}

## A registry of forms that refuses a row stating no fact the engine needs, naming the form and the fact.
class FormRegistry(dict):
    def __init__(self, registryNeeds):
        dict.__init__(self)
        self.needs = registryNeeds

    def __setitem__(self, registryName, registryRow):
        for registryNeed in self.needs:
            if not isinstance(registryRow, dict) or not registryRow.get(registryNeed):
                raise SystemExit("⛔ ERROR: LocalManagerScreen.Constants: the form %s states no %s, so nothing was started" % (registryName, registryNeed))
        if "applies" in self.needs and registryRow["applies"] not in ("always", "reading-dialog"):
            raise SystemExit("⛔ ERROR: LocalManagerScreen.Constants: the form %s states no applies value, so nothing was started" % registryName)
        dict.__setitem__(self, registryName, registryRow)


## The forms of what a read that is no list and no view gives, which an app feature adds (applyResult): by the name a READS entry gives under "rows".
PLAN_FORMS = FormRegistry(("parse", "applies"))

## The forms of what a view fills, which an app feature adds (applyResult): "parse" gives what the read printed, "fills" the part of the view (state.view) it fills.
VIEW_FORMS = FormRegistry(("parse", "applies", "fills"))

## PLAN_FORMS and VIEW_FORMS check each row as it is stored; the other registries are plain dicts.

## What each level and view asks the tooling for: the operation with its arguments, None where the task of the level names it; `*` is a record's id below, `{level}`, `{id}` and `{parent}` the ids of the level, the selected row and the level above.
VIEW_PARTS = ("view", "feed", "acts", "fact")

READS = {"view::section": None}

## The commands of the engine (Windows.py) and of every plugin, in the order they stand in, with a Go-menu command for each root.
COMMANDS = []

## The dialogs, each declared once by its name: title, controls, buttons, feeds, first, reads, required, empty, digits; openDialog fills what only the one that opens it knows.
DIALOGS = {
    ## what the screen refuses and what an operation answered when it failed, whole; "level" says what it is of (STYLES "levels")
    "message": {"title": "Message", "controls": ({"name": "text", "kind": "text"},),
                "buttons": (("ok", "OK"),), "level": "bad"},
    ## why something cannot be done with what is selected, set out by its facts
    "information": {"title": "Information", "controls": ({"name": "text", "kind": "text"},),
                    "buttons": (("ok", "OK"),), "level": "bad"},
    ## the members a routine that any member executes is started with, in one session, and what that session is to work on
    "members": {"title": "Start the routine with members", "feeds": "launch", "reads": ("list:team",),
                "controls": ({"name": "about", "kind": "text"},
                             {"name": "members", "kind": "checks", "label": "Members",
                              "empty": "the members are being read",
                              "required": "no member is checked: check one at least, with Space"},
                             {"name": "task", "kind": "input", "label": "Comments/Scope"}),
                "buttons": (("ok", "OK"), ("cancel", "Cancel"))},
    ## the confirmation of a kill: exactly what will be killed, dismissed and closed, as the plan of that kill gives it, and the word that confirms it, typed whole
    "kill": {"title": "Kill", "feeds": "kill", "reads": ("plan:kill:{kind}",),
             "controls": ({"name": "about", "kind": "text"},
                          {"name": "word", "kind": "input", "label": "Type %s to kill" % KILL_WORD, "exactly": KILL_WORD,
                           "required": "nothing is killed: the word typed is not %s" % KILL_WORD}),
             "buttons": (("kill", "Kill"), ("cancel", "Cancel"))},
    ## the same confirmation where nothing of the session lives: it is closed, and its title, button and word say so (fillKill)
    "close": {"title": "Close", "feeds": "kill", "reads": ("plan:kill:{kind}",),
              "controls": ({"name": "about", "kind": "text"},
                           {"name": "word", "kind": "input", "label": "Type %s to close" % KILL_WORD, "exactly": KILL_WORD,
                            "required": "nothing is closed: the word typed is not %s" % KILL_WORD}),
              "buttons": (("kill", "Close"), ("cancel", "Cancel"))},
    ## the start of a routine the spawner starts as its executors: what its session is to work on, and its name
    "routine": {"title": "Start the routine", "feeds": "launch",
                "controls": ({"name": "about", "kind": "text"},
                             {"name": "task", "kind": "input", "label": "Comments/Scope"},
                             {"name": "name", "kind": "input", "label": "Name of the session, or none"}),
                "buttons": (("start", "Start"), ("cancel", "Cancel"))},
    ## a prompt and who runs it: the free prompt of `Launchpad`, and the start of one member; the keys are on the prompt first
    "prompt": {"title": "Free prompt", "feeds": ("prompt", "start"), "reads": ("list:team",), "first": "prompt",
               "controls": ({"name": "about", "kind": "text"},
                            {"name": "who", "kind": "list", "label": "Who runs it"},
                            {"name": "prompt", "kind": "area", "label": "Prompt",
                             "required": "nothing is started: the prompt is empty"},
                            {"name": "name", "kind": "input", "label": "Name of the session, or none"}),
               "buttons": (("start", "Start"), ("cancel", "Cancel"))},
    ## the answer to a pending question that has answers of its own: the question as posted, its answers with what each does, and words to go with the one picked
    "answer": {"title": "Answer", "feeds": "answer", "first": "answers",
               "controls": ({"name": "about", "kind": "text"},
                            {"name": "answers", "kind": "list", "label": "Answers", "digits": True},
                            {"name": "words", "kind": "input", "label": "Words to go with it, or none"}),
               "buttons": (("answer", "Answer"), ("cancel", "Cancel"))},
    ## the answer to a question that takes several of its answers (its form `many`): the same, with boxes in place of the list and at least one checked
    "answer-many": {"title": "Answer", "feeds": "answer", "first": "answers",
                    "controls": ({"name": "about", "kind": "text"},
                                 {"name": "answers", "kind": "checks", "label": "Answers",
                                  "required": "nothing is answered: no answer is checked: check one at least, with Space"},
                                 {"name": "words", "kind": "input", "label": "Words to go with them, or none"}),
                    "buttons": (("answer", "Answer"), ("cancel", "Cancel"))},
    ## the answer to a plain question: the words typed are its answer
    "reply": {"title": "Answer", "feeds": "answer",
              "controls": ({"name": "about", "kind": "text"},
                           {"name": "words", "kind": "input", "label": "The answer",
                            "required": "nothing is answered: the answer is empty"}),
              "buttons": (("answer", "Answer"), ("cancel", "Cancel"))},
    ## the confirmation of a reject, and of a dismissal, of a pending question
    "reject": {"title": "Reject", "feeds": "reject",
               "controls": ({"name": "about", "kind": "text"},
                            {"name": "words", "kind": "input", "label": "Words to go with it, or none"}),
               "buttons": (("reject", "Reject"), ("cancel", "Cancel"))},
    "dismiss": {"title": "Dismiss", "feeds": "dismiss",
                "controls": ({"name": "about", "kind": "text"},
                             {"name": "words", "kind": "input", "label": "Reason, or none"}),
                "buttons": (("dismiss", "Dismiss"), ("cancel", "Cancel"))},
    ## the confirmation of an approving answer (an allow of a permission, the yes of a confirmation): only its OK gives the answer
    "confirm": {"title": "Confirm", "feeds": "answer",
                "controls": ({"name": "about", "kind": "text"},),
                "buttons": (("ok", "OK"), ("cancel", "Cancel"))},
    ## an operation refused for the authority it needs: the same operation again, asking the one who holds it and waiting for the answer, or returning at once with the request made
    "escalate": {"title": "Authority", "feeds": ("answer", "reject", "dismiss", "pass", "kill"),
                 "controls": ({"name": "about", "kind": "text"},),
                 "buttons": (("wait", "Request and wait"), ("enqueue", "Enqueue"), ("cancel", "Cancel"))},
    ## a public key of this server whole, to copy: its line, read while the box is open
    "keyline": {"title": "Public key", "reads": ("full:{kind}",),
                "controls": ({"name": "text", "kind": "text"},),
                "buttons": (("ok", "OK"),)},
    ## the confirmation of a cleanup of `Team Data`: what will run, and that it runs at once
    "cleanup": {"title": "Run", "feeds": "cleanup",
                "controls": ({"name": "about", "kind": "text"},),
                "buttons": (("run", "Run"), ("cancel", "Cancel"))},
    ## the confirmation of a command of a workspace: what will run, where, and how
    "placecommand": {"title": "Run", "feeds": "placecommand",
                     "controls": ({"name": "about", "kind": "text"},),
                     "buttons": (("run", "Run"), ("cancel", "Cancel"))},
    ## the big dialog that runs an operation and follows what it writes to the end unless scrolled up, then the result in a line of its own (runFollowed); its buttons are its handler's while it runs (OUTPUT_SAYS)
    "output": {"title": "Output", "big": True,
               "controls": ({"name": "output", "kind": "text", "raw": True, "follow": True},
                            {"name": "result", "kind": "text"}),
               "buttons": (("stop", "Stop"),)},
    ## a setting that offers choices: what it is now, and its choices, one of them chosen
    "setting": {"title": "Setting", "feeds": "setting", "first": "choice",
                "controls": ({"name": "about", "kind": "text"},
                             {"name": "choice", "kind": "radios", "label": "Choices"}),
                "buttons": (("ok", "OK"), ("cancel", "Cancel"))},
    ## a tier of the team or of a member: the preset and the effort, one of each chosen, saved as one value, `<preset>[:<effort>]`
    "setting-tier": {"title": "Setting", "feeds": "setting", "first": "preset",
                     "controls": ({"name": "about", "kind": "text"},
                                  {"name": "preset", "kind": "radios", "label": "Preset"},
                                  {"name": "effort", "kind": "radios", "label": "Effort"}),
                     "buttons": (("ok", "OK"), ("cancel", "Cancel"))},
    ## the style of the interface: what it is now, the style and the colours, one of each chosen
    "setting-style": {"title": "Setting", "feeds": "setting", "first": "style",
                      "controls": ({"name": "about", "kind": "text"},
                                   {"name": "style", "kind": "radios", "label": "Style"},
                                   {"name": "colours", "kind": "radios", "label": "Colours"}),
                      "buttons": (("ok", "OK"), ("cancel", "Cancel"))},
    ## a setting that is a number: typed, labelled by the opener with the range of the row (askSetting)
    "setting-number": {"title": "Setting", "feeds": "setting", "first": "number",
                       "controls": ({"name": "about", "kind": "text"},
                                    {"name": "number", "kind": "input", "label": "A whole number",
                                     "required": "nothing is saved: no number is typed"}),
                       "buttons": (("ok", "OK"), ("cancel", "Cancel"))},
    ## a setting of any other kind: a short text, typed
    "setting-text": {"title": "Setting", "feeds": "setting", "first": "words",
                     "controls": ({"name": "about", "kind": "text"},
                                  {"name": "words", "kind": "input", "label": "Its value",
                                   "required": "nothing is saved: nothing is typed"}),
                     "buttons": (("ok", "OK"), ("cancel", "Cancel"))},
    ## a credential: its value in the form of a credential, and the button that reads it whole (Ctrl-R, DIALOG_KEYS) while the dialog is open
    "setting-credential": {"title": "Setting", "feeds": "setting", "first": "words", "reads": ("full:{kind}",),
                           "controls": ({"name": "about", "kind": "text"},
                                        {"name": "words", "kind": "input", "label": "Its value"}),
                           "buttons": (("ok", "OK"), ("reveal", "Reveal"), ("cancel", "Cancel"))},
}

DIALOG_HANDLERS = {}
CREDENTIAL_DIALOG = "setting-credential"

## What fills a dialog from what was read, while it is open: fill(state, dialog), called at every turn of the screen; set where each is defined.
DIALOG_FILLS = {}

## What an action does to its row, by the action's name: handler(state, row), set where each is defined.
ACTION_HANDLERS = {
    ## asks for the typed word, then kills the selected session or agent: askKill, set where it is defined
    "kill": None,
    ## starts the control thread of the selected session again, asking nothing first: askControl, set where it is defined
    "control": None,
    "pause": None,
    "resume": None,
    "stop": None,
    "restart": None,
    ## Enter on a routine of `Launchpad`, and on its free prompt: askLaunch and askPrompt, set where they are defined
    "launch": None,
    "prompt": None,
    ## Enter and Right on a routine of `Launchpad` that cannot be started: askUnstarted, set where it is defined
    "unstarted": None,
    ## starts the selected team member with a prompt: askStart, set where it is defined
    "start": None,
    ## shows the keys of the screen, from COMMANDS: askHelp, set where it is defined
    "help": None,
    ## a pending question: its answer, reject and dismissal in dialogs, and its message link in a box (askAnswer, askReject, askDismiss, askLink)
    "answer": None,
    "reject": None,
    "dismiss": None,
    "link": None,
    ## Enter on a setting, inside a subject: the dialog of its kind: askSetting, set where it is defined
    "setting": None,
    ## Enter on a row of `Consoles`: it is started with the whole terminal: askRun, set where it is defined
    "run": None,
    ## the whole public line of the selected key of the server, in a box: askKeyLine, set where it is defined
    "line": None,
    ## Enter on a cleanup of `Team Data`: asked first, then run in the big output dialog: askCleanup, set where it is defined
    "cleanup": None,
    ## Enter on a command of a workspace in `Locations (Places)`: asked first, then run in the big output dialog or with the whole terminal (askPlaceCommand)
    "placecommand": None,
}

## What an action answered, for the actions an app feature adds: answer(text, about, width) gives the call's name, the lines of the left pane and the status line.
ACTION_ANSWERS = {}


## The row a form registers: its parser, and whether its answer counts always or only while a reading dialog is open; a row stating no applies value is refused here.
def formRow(formName, formParser, formApplies):
    if formApplies not in ("always", "reading-dialog"):
        raise SystemExit("⛔ ERROR: LocalManagerScreen.Constants: the form %s states no applies value, so nothing was started" % formName)
    return {"parse": formParser, "applies": formApplies}
