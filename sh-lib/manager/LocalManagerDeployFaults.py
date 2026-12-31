#!/usr/bin/env python3
## LocalManagerDeployFaults.py -- why a deploy failed, for LocalTools.ManagerDeploy.include. Takes on stdin what `--task-output` of the task runner prints, and in DEPLOY_ROWS the rows of the project, whose `deploy-host` rows name its hosts.
## Gives, TAB-separated, `deploy-fault <host> <step> <reason>` for each host that did not take it. The step is empty where no install step failed. A deploy that reached no host gives one row with no host.

import json
import os
import re
import sys

REASON_LETTERS = 200

hostNames = [rowText.split("\t")[1] for rowText in os.environ["DEPLOY_ROWS"].splitlines() if rowText.startswith("deploy-host\t")]
toldLines, failedStep, faultCount = [], "", 0


def print_fault(hostName):
    ## the last error that was told, else the last words
    reasonText = next((toldLine.partition("⛔ ERROR:")[2] for toldLine in reversed(toldLines) if "⛔ ERROR:" in toldLine), toldLines[-1] if toldLines else "")
    print("\t".join(("deploy-fault", hostName, failedStep, " ".join(reasonText.split())[:REASON_LETTERS])))


for outputLine in json.load(sys.stdin)["text"].splitlines():
    lineText = re.sub("\x1b\\[[0-9;]*[A-Za-z]", "", outputLine).strip()
    if "using ssh, options: " in lineText:
        toldLines, failedStep = [], ""
    elif "⛔ ERROR: deploy failed, options: " in lineText:
        optionWords = re.split("[^A-Za-z0-9._-]+", lineText.partition("options: ")[2])
        namedHosts = [hostName for hostName in hostNames if hostName.rpartition(":")[0] in optionWords]
        print_fault(next((hostName for hostName in namedHosts if hostName.rpartition(":")[2] in optionWords), namedHosts[0] if namedHosts else ""))
        toldLines, failedStep, faultCount = [], "", faultCount + 1
    elif "⛔ ERROR: deploy fragment failed: " in lineText:
        failedStep = lineText.partition("failed: ")[2]
    elif lineText.startswith(">>> script start: "):
        toldLines = []
    elif lineText and not failedStep and not lineText.startswith(">>"):
        toldLines.append(lineText)
if not faultCount:
    print_fault("")
