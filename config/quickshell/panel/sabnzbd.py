"""Read one SABnzbd snapshot. Only public display fields go to Quickshell."""
import http.client
import json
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
    if stat.S_IMODE(path.stat().st_mode) != 0o600:
        return {}
    config = json.loads(path.read_text())
    url = urlsplit(config["url"])
    if url.scheme not in ("http", "https") or url.username or url.query or url.fragment or not config["apiKey"]:
        return {}
    connection = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
    client = connection(url.hostname, url.port, timeout=3)
    try:
        body = urlencode(dict(mode="queue", output="json", apikey=config["apiKey"]))
        client.request("POST", url.path.rstrip("/") + "/api", body,
                       {"Content-Type": "application/x-www-form-urlencoded"})
        response = client.getresponse()
        return snapshot(json.load(response)["queue"], config["url"]) if response.status == 200 else {}
    finally:
        client.close()


if __name__ == "__main__":
    try:
        print(json.dumps(poll()))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, http.client.HTTPException):
        print("{}")
