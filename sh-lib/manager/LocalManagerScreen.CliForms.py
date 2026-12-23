##
## LocalManagerScreen.CliForms.py -- the forms a new preset offers: the choices, their labels and the opener of a form a part adds.
## A part of the manager screen (LocalManagerScreen.py of `myx.distro-.local`): that file executes it, in its own namespace and in the
## order of its PARTS, and it is never run by itself. The part is plain text of the screen, moved whole.
##

## The forms a new preset can start with, in the order they are offered: the service, universal and extending forms of the presets, and the local form its own part adds.
CLI_FORMS = (("service", "a service preset: one of the services, with its key"),
             ("universal", "a universal preset: any server that speaks the same wire, by URL"),
             ("extend", "an extending preset: takes the service and the key of a preset that is there"),
             ("local", "a local preset: its model is one of the local models installed on this machine"))


## The forms that are no wizard of the presets console: a form name to the function that opens it. A part that knows a service of its own registers its form here and names it in CLI_FORMS.
CLI_FORM_OPENERS = {}


## A form a part adds to the choices of a new preset: its name, the words that offer it and the function that opens it; a name the choices already hold is the same choice, its words and opener taken from the part, so one form is offered once, where it stands in the order.
def registerCliForm(itemName, labelText, openerFunction):
    global CLI_FORMS
    if any(heldRow[0] == itemName for heldRow in CLI_FORMS):
        CLI_FORMS = tuple(((itemName, labelText) if heldRow[0] == itemName else heldRow) for heldRow in CLI_FORMS)
    else:
        CLI_FORMS = CLI_FORMS + ((itemName, labelText),)
    CLI_FORM_OPENERS[itemName] = openerFunction
