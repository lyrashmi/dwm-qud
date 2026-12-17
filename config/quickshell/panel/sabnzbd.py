"""Read one SABnzbd snapshot. Only public display fields go to Quickshell."""
import http.client
import json
import os
import stat
from pathlib import Path
from urllib.parse import urlencode, urlsplit


def speed(kib):
    for unit in "KMG":
        if kib < 1000 or unit == "G":
            digits = 1 if kib < 10 else 0
            return f"{round(kib, digits):g}{unit}"
        kib /= 1024


def snapshot(queue, url):
    if queue.get("paused") or queue["status"] != "Downloading":
        return {}
    job = next((s for s in queue["slots"] if s["status"] == "Downloading"), None)
    if not job:
        return {}
    rate = float(queue["kbpersec"])
    total = float(job["mb"])
    done = max(0, total - float(job["mbleft"]))
    count = max(0, int(queue["noofslots_total"]) - 1)
    name = job["filename"]
    return dict(url=url, name=" ".join(name.split()), speed=speed(rate),
                progress=f'{int(float(job["percentage"]))}%',
                details=(f"{name}\n{rate:.2f} KiB/s\n"
                         f"{done:.2f} / {total:.2f} MiB downloaded\n"
                         f'ETA {job["timeleft"]}   •   {count} remaining'))


def poll():
    path = Path.home() / ".config/dwm-qud/sabnzbd.json"
    if not path.exists():
        return {}
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags), encoding="utf-8") as source:
        info = os.fstat(source.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or stat.S_IMODE(info.st_mode) != 0o600):
            return {}
        config = json.load(source)
    if not isinstance(config, dict):
        return {}
    key = config.get("apiKey")
    base = config.get("url")
    if not isinstance(key, str) or not key.strip() or not isinstance(base, str):
        return {}
    url = urlsplit(base)
    if (url.scheme not in ("http", "https") or not url.hostname
            or url.username is not None or url.query or url.fragment or url.port == 0
            or "\\" in base or any(c.isspace() for c in base)):
        return {}
    connection = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
    client = connection(url.hostname, url.port, timeout=3)
    try:
        body = urlencode(dict(mode="queue", output="json", apikey=key.strip()))
        client.request("POST", url.path.rstrip("/") + "/api", body,
                       {"Content-Type": "application/x-www-form-urlencoded"})
        response = client.getresponse()
        return snapshot(json.load(response)["queue"], base) if response.status == 200 else {}
    finally:
        client.close()


if __name__ == "__main__":
    try:
        print(json.dumps(poll()))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, http.client.HTTPException):
        print("{}")
