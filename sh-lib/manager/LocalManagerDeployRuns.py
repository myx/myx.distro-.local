#!/usr/bin/env python3
## LocalManagerDeployRuns.py [<project>] -- the last deploys, for LocalTools.ManagerDeploy.include. Takes on stdin what `--task-list` of the task runner prints, the oldest first.
## Gives, the newest first and TAB-separated, `deploy-run <task> <way> <state> <moment> <by>` for the last ten of the project named, or with none `deploy-last <project> <way> <state> <moment> <by>` for the last one of each.
## The moment is in epoch seconds: when it ended, else when it began, else when it was asked for.

import datetime
import json
import sys

RUNS_SHOWN = 10

wantedProjects = sys.argv[1:]
seenProjects = set()
shownCount = 0
for taskData in reversed(json.load(sys.stdin)):
    # an apply of the routing runs on that line too, and is no deploy of its project
    if taskData["line"] != "deploy" or taskData.get("action") == "deploy-route":
        continue
    lastMoment = datetime.datetime.strptime(taskData.get("ended") or taskData.get("started") or taskData["asked"], "%Y-%m-%dT%H:%M:%S.%fZ")
    runFacts = [taskData.get("action", "").replace("deploy-", "", 1), taskData["state"], "%d" % lastMoment.replace(tzinfo=datetime.timezone.utc).timestamp(), taskData.get("by") or taskData.get("account") or ""]
    for projectName in taskData.get("projects", ()):
        if wantedProjects:
            if projectName == wantedProjects[0] and shownCount < RUNS_SHOWN:
                shownCount += 1
                print("\t".join(["deploy-run", taskData["id"]] + runFacts))
        elif projectName not in seenProjects:
            seenProjects.add(projectName)
            print("\t".join(["deploy-last", projectName] + runFacts))
