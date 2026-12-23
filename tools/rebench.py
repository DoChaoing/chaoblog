"""Extract the 2026-12-15 SWE-rebench results from a saved https://swe-rebench.com/ page.

    curl -fsSL https://swe-rebench.com/ -o /tmp/swe.html
    python3 tools/rebench.py /tmp/swe.html > source/_data/rebench.json

The site builds offline using the checked-in snapshot. No execution of page scripts.
"""
from datetime import date
import json
from pathlib import Path
import re
import sys


def timestamp(day):
    return (date.fromisoformat(day) - date(1970, 1, 1)).days * 86400000


WINDOW = f"{timestamp('2026-07-01')}:{timestamp('2026-11-01')}"
GROUPS = {"all": 100, "java": 13, "python": 16, "go": 17, "rust": 28, "typescript": 26}


def extract(page):
    chunks = re.findall(r'<script>self\.__next_f\.push\(\[1,(".*?")\]\)</script>', page)
    payload = "".join(json.loads(chunk) for chunk in chunks)
    models = {}
    for match in re.finditer(r'\{"modelId":', payload):
        item, _ = json.JSONDecoder().raw_decode(payload, match.start())
        stats = item.get("rangeStats", {})
        if stats.get("all", {}).get(WINDOW, {}).get("runsCount") != 3:
            continue
        name = item["modelName"]
        if name in models or item["agentVersion"] != "tools":
            raise ValueError(f"Unexpected setup: {name}")
        models[name] = {}
        for group in GROUPS:
            row = stats[group][WINDOW]
            rate, passes, cost = row["resolvedRate"], row["passN"], row["instanceCosts"]
            if not (row["runsCount"] == 3 and 0 <= rate <= passes <= 100 and cost > 0):
                raise ValueError(f"Unexpected result: {name}, {group}")
            models[name][group] = [round(rate, 5), round(passes, 5), round(cost, 5)]
    if len(models) != 10 or "1017 checkpoint" not in payload:
        raise ValueError("Check the leaderboard release and evaluation window.")
    return {"questions": GROUPS, "columns": ["resolved_pct", "pass3_pct", "usd"], "models": models}


if __name__ == "__main__":
    data = extract(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(data, indent=2))
