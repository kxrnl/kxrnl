import json
import re
import urllib.request
from itertools import zip_longest

HACKATIME = "https://hackatime.hackclub.com/api/v1/users/6480/stats"
CODESTATS = "https://codestats.net/api/users/KERNL"
START, END = "<!--stats:start-->", "<!--stats:end-->"
LIMIT = 8

def fetch(url):
	req = urllib.request.Request(url, headers={"User-Agent": "readme-stats"})
	with urllib.request.urlopen(req, timeout=30) as res:
		return json.load(res)

def build(haka, code):
	times = sorted(haka["data"]["languages"], key=lambda l: -l["total_seconds"])[:LIMIT]
	xps = sorted(code["languages"].items(), key=lambda l: -l[1]["xps"])[:LIMIT]
	pad = "&nbsp;" * 60  # widens the table
	rows = [f"| Hackatime{pad} | Time | Code::Stats{pad} | XP |", "| :-- | --: | :-- | --: |"]
	for t, x in zip_longest(times, xps):
		left = f"{t['name']} | {int(t['total_seconds'] // 3600)}h {int(t['total_seconds'] % 3600 // 60)}m" if t else " | "
		right = f"{x[0]} | {x[1]['xps']:,}" if x else " | "
		rows.append(f"| {left} | {right} |")
	return "\n".join(rows)

def replace(readme, table):
	if START not in readme or END not in readme:
		raise SystemExit("Add the stats markers to README.md")
	pattern = re.escape(START) + ".*?" + re.escape(END)
	return re.sub(pattern, lambda _: f"{START}\n{table}\n{END}", readme, flags=re.S)

if __name__ == "__main__":
	table = build(fetch(HACKATIME), fetch(CODESTATS))
	with open("README.md", encoding="utf-8") as f:
		readme = f.read()
	with open("README.md", "w", encoding="utf-8") as f:
		f.write(replace(readme, table))
