"""Reads the profile numbers from GitHub, or from a JSON file for a local test."""
import collections
import json
import os
import sys
import urllib.request

LOGIN = os.environ.get("PROFILE_LOGIN", "hammadalive7")
QUERY = """query($login:String!){user(login:$login){
contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
pullRequests{totalCount}
repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){totalCount
nodes{isFork stargazerCount primaryLanguage{name}}}}}"""


def load():
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    if files:
        return json.load(open(files[0]))
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit(f"GitHub API error: {body['errors']}")
    user = body["data"]["user"]
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    repos = user["repositories"]
    languages = collections.Counter(
        r["primaryLanguage"]["name"] for r in repos["nodes"] if r["primaryLanguage"] and not r["isFork"]
    )
    return {
        "days": [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]],
        "repos": repos["totalCount"],
        "pulls": user["pullRequests"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos["nodes"]),
        "languages": dict(languages),
    }
