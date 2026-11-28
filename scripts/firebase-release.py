"""Record an authenticated preview or release its exact Firebase version to the live channel."""

import json
import os
import re
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SITE = "noblespage-f6bcc"
BASE = f"https://firebasehosting.googleapis.com/v1beta1/projects/{SITE}/sites/{SITE}"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def api(path, body=None):
    request = Request(BASE + path, headers={
        "Authorization": "Bearer " + os.environ["HOSTING_ACCESS_TOKEN"],
        "Content-Type": "application/json",
    }, data=None if body is None else json.dumps(body).encode())
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except HTTPError as error:
        raise SystemExit(f"Firebase Hosting HTTP {error.code}: {error.read().decode()}") from error


def version_id(release):
    name = release["version"]["name"]
    match = re.fullmatch(rf"(?:projects/[^/]+/)?sites/{SITE}/versions/([A-Za-z0-9_-]+)", name)
    require(match, f"Unexpected Hosting version resource {name!r}")
    return match[1]


def summary(message):
    print(message)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as output:
        print(message, file=output)


def record(deploy, output):
    channel = os.environ["CHANNEL"]
    result = deploy["result"][SITE]
    preview = api("/channels/" + channel)
    live = api("/channels/live")["release"]
    version = version_id(preview["release"])
    require(deploy["status"] == "success" and version == result["version"], "Preview version changed.")
    require(preview["url"] == result["url"] and re.fullmatch(
        rf"https://{SITE}--{re.escape(channel)}-[a-z0-9-]+\.web\.app", preview["url"]
    ), "Unexpected preview URL.")
    receipt = {
        "site": SITE, "channel": channel, "url": preview["url"], "expires": preview["expireTime"],
        "source": os.environ["SOURCE_SHA"], "version": version, "run_id": os.environ["GITHUB_RUN_ID"],
        "artifact_id": os.environ["ARTIFACT_ID"], "previous_live": version_id(live),
        "previous_release": live["name"],
    }
    output.write_text(json.dumps(receipt, indent=2) + "\n")
    summary(f"### Firebase Hosting preview\n\n[Open preview]({receipt['url']})\n\n"
            f"Source `{receipt['source']}` · Firebase version `{version}` · build artifact `{receipt['artifact_id']}`\n\n"
            f"Expires {receipt['expires']}. Current live version `{receipt['previous_live']}`.\n")


def promote(approval, receipt):
    operation = approval["operation"]
    require(operation in ("check", "publish", "rollback"), "Invalid release operation.")
    require(receipt["site"] == SITE and receipt["channel"] == "manual-preview", "A master preview is required.")
    version = receipt["version"]
    previous = receipt["previous_live"]
    target = previous if operation == "rollback" else version
    require(approval["version"] == target, "The owner's version differs from the reviewed release record.")
    require(re.fullmatch(r"[A-Za-z0-9_-]+", target), "Invalid Firebase version ID.")
    label = f"nobles.page {operation} from preview run {receipt['run_id']} (source {receipt['source']})"
    live = api("/channels/live")["release"]
    current = version_id(live)
    if current == target and live.get("message") == label:
        summary(f"Live already serves approved version `{target}`. Release `{live['name']}`.")
        return
    if operation != "rollback":
        require(receipt["source"] == os.environ["GITHUB_SHA"], "Preview the current master commit first.")
        require(version_id(api("/channels/manual-preview")["release"]) == version, "The reviewed preview moved.")
        require(live["name"] == receipt["previous_release"] and current == previous, "The live release changed since review.")
        if operation == "check":
            summary(f"Owner preflight passed for source `{receipt['source']}`, preview version `{version}`, "
                    f"and rollback version `{previous}` (live release `{live['name']}`).")
            return
    else:
        require(current == version and live.get("message") ==
                f"nobles.page publish from preview run {receipt['run_id']} (source {receipt['source']})",
                "Live does not match the release selected for rollback.")
    query = urlencode({"versionName": f"sites/{SITE}/versions/{target}"})
    created = api("/channels/live/releases?" + query, {"message": label})
    require(version_id(created) == target, "Firebase returned an unexpected release version.")
    verified = api("/channels/live")["release"]
    require(verified["name"] == created["name"] and version_id(verified) == target, "Live release verification failed.")
    summary(f"### Firebase {operation}\n\n[Open nobles.page](https://nobles.page/)\n\n"
            f"Reviewed source `{receipt['source']}` · live version `{target}` · release `{created['name']}`\n\n"
            f"Previous live version `{current}` · release `{live['name']}`.\n")


if __name__ == "__main__":
    command, first, second = sys.argv[1:]
    data = json.loads(Path(first).read_text())
    if command == "record":
        record(data, Path(second))
    elif command == "promote":
        promote(data, json.loads(Path(second).read_text()))
    else:
        raise SystemExit("Use record or promote.")
