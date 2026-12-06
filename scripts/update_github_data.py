"""
Daily GitHub Contributions Updater for @zhsaikot
Fetches the last 112 days (16x7 grid) + yearly total and saves to data/github-contributions.json.
"""
import json
import os
import urllib.request

USERNAME = "zhsaikot"
API_URL = f"https://github-contributions-api.jogruber.de/v4/{USERNAME}?y=last"


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "data")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "github-contributions.json")

    req = urllib.request.Request(API_URL, headers={"User-Agent": "zhsaikot-portfolio-sync/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    contribs = payload.get("contributions", [])
    if len(contribs) < 112:
        raise RuntimeError(f"Expected >= 112 days, got {len(contribs)}")

    recent = [[d["date"], int(d["count"]), int(d["level"])] for d in contribs[-112:]]
    total_last_year = int(payload.get("total", {}).get("lastYear", sum(d[1] for d in recent)))

    output = {
        "username": USERNAME,
        "totalLastYear": total_last_year,
        "updatedAt": recent[-1][0],
        "days": recent,
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, separators=(",", ":"))

    print(f"Updated {out_path}: total={total_last_year}, latest={recent[-1][0]}")


if __name__ == "__main__":
    main()
