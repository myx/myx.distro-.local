#!/usr/bin/env python3
## LocalManagerDeployRoutes.py [<router project>] -- the routers and what an apply would change, for LocalTools.ManagerDeployRouteRead.include.
## Takes on stdin `<router project> <host> <project of the file>:<file>` rows, and in MDSC_SOURCE and MMDAPP the source and the workspace.
## Gives the TAB-separated rows that the include names. It tells names only, because a value of the file may be a secret.

import hashlib
import json
import os
import sys

CHANGE_ORDER = ("removed", "added", "changed")

wantedRouter = sys.argv[1] if len(sys.argv) > 1 else ""
routeFiles = {}


def read_entries(filePath):
    ## each entry of each section by its two names; a section that is no object is one entry with no name of its own
    with open(filePath, "rb") as fileHandle:
        fileBytes = fileHandle.read()
    entryValues = {}
    for sectionName, sectionValue in json.loads(fileBytes).items():
        for entryName, entryValue in sectionValue.items() if isinstance(sectionValue, dict) else (("", sectionValue),):
            entryValues[sectionName, entryName] = entryValue
    return fileBytes, entryValues


def print_row(*rowFields):
    print("\t".join(str(rowField) for rowField in rowFields))


def changed_fields(oldValue, newValue):
    if not isinstance(oldValue, dict) or not isinstance(newValue, dict):
        return ""
    return " ".join(sorted(fieldName for fieldName in oldValue.keys() | newValue.keys() if (fieldName in oldValue, oldValue.get(fieldName)) != (fieldName in newValue, newValue.get(fieldName))))


for routerRow in sys.stdin:
    routerProject, routerHost, routerFile = routerRow.split()
    if wantedRouter and routerProject != wantedRouter:
        continue
    routerFile = routerFile.replace(":", "/", 1)
    try:
        if routerFile not in routeFiles:
            routeFiles[routerFile] = read_entries(os.path.join(os.environ["MDSC_SOURCE"], routerFile))
        fileBytes, newEntries = routeFiles[routerFile]
    except (OSError, ValueError, AttributeError) as readError:
        sys.exit("%s cannot be read: %s" % (routerFile, " ".join(str(getattr(readError, "strerror", None) or readError).split())))
    appliedPath = os.path.join(os.environ["MMDAPP"], "output", "deploy", routerProject, "route-applied.json")
    appliedMoment, changeRows = "none", []
    if os.path.isfile(appliedPath):
        appliedMoment, oldEntries = int(os.stat(appliedPath).st_mtime), read_entries(appliedPath)[1]
        changeRows = [("removed", entryKey, "") for entryKey in oldEntries.keys() - newEntries.keys()]
        changeRows += [("added", entryKey, "") for entryKey in newEntries.keys() - oldEntries.keys()]
        changeRows += [("changed", entryKey, changed_fields(oldEntries[entryKey], newEntries[entryKey])) for entryKey in oldEntries.keys() & newEntries.keys() if oldEntries[entryKey] != newEntries[entryKey]]
    print_row("route-router", routerProject, routerHost, routerFile, appliedMoment, *(sum(changeRow[0] == changeKind for changeRow in changeRows) for changeKind in ("added", "changed", "removed")))
    if wantedRouter:
        print_row("route-plan", hashlib.sha256(("%s %s\n" % (routerProject, routerHost)).encode() + fileBytes).hexdigest()[:16])
        for changeKind, entryKey, fieldNames in sorted(changeRows, key=lambda changeRow: (CHANGE_ORDER.index(changeRow[0]), changeRow[1])):
            print_row("route-change", changeKind, *entryKey, fieldNames)
        for entryKey in sorted(newEntries):
            print_row("route-entry", *entryKey)
