"""Attrappe fuer `gh` in test_git_pruefung.py: ein kleines GitHub ueber einem lokalen Bare-Repo.

Antwortet nur auf die Aufrufe, die git-pruefung.py kennt, mit den Feldern und Werten aus
features/kit-nur-per-pull-request/gh-probe.md (echtes gh 2.96.0, 2026-12-24). Laeuft als
Programm (PATH-Attrappe) oder im selben Prozess ueber antwort(). Zustand und Protokoll liegen
im Ordner GH_ZUSTAND: zustand.json, protokoll.jsonl. Uebernommen wird wirklich - als
Merge-Commit im Bare-Repo, danach verschwindet der Branch.

Szenarien (zustand["szenario"]):
  gruen        nach dem Vormerken wird beim naechsten Ansehen uebernommen
  rot          Pflicht-Pruefung FAILURE
  ueberholt    zwei Laeufe gleichen Namens, der aeltere rot, der neuere gruen; keine Uebernahme
  haengt       Pruefung laeuft ewig
  konflikt     mergeable CONFLICTING
  geschlossen  Pull Request wird ohne Uebernahme geschlossen
  ruecknahme   wie haengt, beim dritten Ansehen ist die Vormerkung zurueckgenommen
  unmerklich   Vormerken gelingt, ist beim naechsten Ansehen aber schon zurueckgenommen
  sofort       uebernommen, bevor vorgemerkt werden konnte
  altes_rot    erstes Ansehen zeigt noch den vorigen Commit mit rotem Ergebnis, danach gruen
"""

import json
import os
import subprocess
import sys
import time

REPO = "probe/repo"


class Fehler(Exception):
    pass


def git(bare, *args):
    r = subprocess.run(["git", "-C", bare, *args], capture_output=True, encoding="utf-8",
                       stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        raise Fehler("attrappe git: " + r.stderr.strip())
    return r.stdout.strip()


def neuer_zustand(ordner, bare, szenario="gruen", **info):
    """Zustand eines Repos mit eingeschaltetem Schutz; info ueberschreibt Repo-Angaben."""
    z = {"bare": str(bare), "szenario": szenario, "prs": [],
         "info": {"default_branch": "main", "allow_auto_merge": True, "allow_merge_commit": True,
                  **info},
         "regeln": [{"type": "deletion"}, {"type": "non_fast_forward"},
                    {"type": "pull_request", "parameters": {
                        "required_approving_review_count": 0,
                        "allowed_merge_methods": ["merge"]}},
                    {"type": "required_status_checks", "parameters": {
                        "strict_required_status_checks_policy": False,
                        "required_status_checks": [
                            {"context": "lint", "integration_id": 15368}]}}]}
    schreiben(ordner, z)
    return z


def lesen(ordner):
    with open(os.path.join(ordner, "zustand.json"), encoding="utf-8") as f:
        return json.load(f)


def schreiben(ordner, z):
    with open(os.path.join(ordner, "zustand.json"), "w", encoding="utf-8") as f:
        json.dump(z, f)


def uebernehmen(z, p):
    """Merge-Commit wie GitHub: erster Elternteil main, zweiter der Branch; Branch loeschen."""
    b, kopf = z["bare"], p["headRefName"]
    haupt, sha = git(b, "rev-parse", "main"), git(b, "rev-parse", f"refs/heads/{kopf}")
    baum = git(b, "merge-tree", "--write-tree", haupt, sha).splitlines()[0]
    m = git(b, "commit-tree", baum, "-p", haupt, "-p", sha, "-m",
            f"Merge pull request #{p['number']} from probe/{kopf}")
    git(b, "update-ref", "refs/heads/main", m)
    git(b, "update-ref", "-d", f"refs/heads/{kopf}")
    p.update(state="MERGED", headRefOid=sha, mergeable="UNKNOWN", autoMergeRequest=None)


def pruefung(name, ergebnis, start="2026-12-24T08:00:00Z"):
    return {"__typename": "CheckRun", "name": name, "workflowName": "Lint Skills",
            "status": "COMPLETED" if ergebnis else "IN_PROGRESS", "conclusion": ergebnis, "startedAt": start,
            "detailsUrl": f"https://github.com/{REPO}/actions/runs/1/job/1"}


def ansicht(z, p):
    """Pull Request, wie gh ihn jetzt zeigt."""
    if p["state"] == "OPEN" and not p["isCrossRepository"]:
        p["headRefOid"] = git(z["bare"], "rev-parse", f"refs/heads/{p['headRefName']}")
    a = {k: v for k, v in p.items() if k != "gesehen"}
    a.setdefault("statusCheckRollup", [pruefung("lint", "")])
    return a


def wert(argv, schalter):
    return argv[argv.index(schalter) + 1]


def bearbeite(z, argv):
    if argv[0] == "api":
        if argv[1:3] != ["--hostname", "github.com"]:
            raise Fehler("attrappe: Host fehlt")
        if argv[3] == f"repos/{REPO}":
            return json.dumps(z["info"])
        if argv[3] == f"repos/{REPO}/rules/branches/{z['info']['default_branch']}":
            return json.dumps(z["regeln"])
        raise Fehler("HTTP 404: Not Found")
    if argv[0] != "pr" or wert(argv, "-R") != f"github.com/{REPO}":
        raise Fehler("attrappe: unbekannter Aufruf")
    sz, prs = z["szenario"], z["prs"]
    if argv[1] == "list":
        zustand = wert(argv, "--state")
        return json.dumps([ansicht(z, p) for p in prs
                           if p["headRefName"] == wert(argv, "--head")
                           and p["baseRefName"] == wert(argv, "--base")
                           and (zustand == "all" or p["state"] == zustand.upper())])
    if argv[1] == "create":
        kopf, basis = wert(argv, "--head"), wert(argv, "--base")
        if git(z["bare"], "rev-list", "--count", f"{basis}..refs/heads/{kopf}") == "0":
            raise Fehler(f"pull request create failed: GraphQL: No commits between {basis} and {kopf}")
        nr = len(prs) + 1
        prs.append({"number": nr, "url": f"https://github.com/{REPO}/pull/{nr}", "state": "OPEN",
                    "isCrossRepository": False, "baseRefName": basis, "headRefName": kopf,
                    "mergeable": "MERGEABLE", "autoMergeRequest": None, "gesehen": 0,
                    "title": wert(argv, "--title"), "body": wert(argv, "--body")})
        if sz == "sofort":
            uebernehmen(z, prs[-1])
        return f"https://github.com/{REPO}/pull/{nr}"
    p = next((p for p in prs if str(p["number"]) == argv[2]), None)
    if p is None:
        raise Fehler("GraphQL: Could not resolve to a PullRequest with the number of "
                     f"{argv[2]}. (repository.pullRequest)")
    if argv[1] == "merge":
        if "--auto" not in argv or "--merge" not in argv:
            raise Fehler("attrappe: nur --auto --merge")
        if wert(argv, "--match-head-commit") != ansicht(z, p)["headRefOid"]:
            raise Fehler("GraphQL: Head branch was modified. Review and try the merge again.")
        p["autoMergeRequest"] = None if sz == "unmerklich" else {"mergeMethod": "MERGE"}
        return ""
    if argv[1] != "view":
        raise Fehler("attrappe: unbekannter Aufruf")
    p["gesehen"] = p.get("gesehen", 0) + 1
    if p["state"] == "OPEN":
        if sz == "geschlossen":
            p["state"] = "CLOSED"
        elif sz == "ruecknahme" and p["gesehen"] == 3:
            p["autoMergeRequest"] = None
        elif sz == "altes_rot" and p["gesehen"] == 1:
            alt = ansicht(z, p)
            return json.dumps({**alt, "headRefOid": "0" * 40,
                               "statusCheckRollup": [pruefung("lint", "FAILURE")]})
        elif sz in ("gruen", "altes_rot") and p["autoMergeRequest"]:
            uebernehmen(z, p)
    a = ansicht(z, p)
    if sz == "konflikt":
        a.update(mergeable="CONFLICTING", mergeStateStatus="DIRTY")
    if sz == "ueberholt":
        a["statusCheckRollup"] = [pruefung("lint", "FAILURE"),
                                  pruefung("lint", "SUCCESS", "2026-12-24T09:00:00Z")]
    if sz == "rot":
        a["statusCheckRollup"] = [pruefung("lint", "SUCCESS"), pruefung("lint", "FAILURE")]
    return json.dumps(a)


def antwort(argv, ordner):
    """(Exit-Code, stdout, stderr) eines gh-Aufrufs; schreibt Protokoll und Zustand fort."""
    with open(os.path.join(ordner, "protokoll.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(argv) + "\n")
    z = lesen(ordner)
    try:
        return 0, bearbeite(z, argv) + "\n", ""
    except Fehler as e:
        return 1, "", str(e) + "\n"
    finally:
        schreiben(ordner, z)


def main(argv):
    if argv[:2] == ["repo", "view"]:
        art = os.environ.get("GH_ATTRAPPE", "PRIVATE")
        if argv[2] != f"github.com/{REPO}":
            code, aus, err = 1, "", "attrappe: Host fehlt im Repo-Argument\n"
        elif art == "FEHLER":
            code, aus, err = 1, "", "attrappe: fehler\n"
        else:
            if art == "SCHLAF":
                time.sleep(3)
            code, aus, err = 0, json.dumps({"visibility": art}) + "\n", ""
    else:
        code, aus, err = antwort(argv, os.environ["GH_ZUSTAND"])
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdout.write(aus)
    sys.stderr.write(err)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
