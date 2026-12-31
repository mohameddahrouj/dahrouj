"""Keep the Bank of Canada and prime rates in data/rates.json current.

- On an announcement day ("decisionDates"), read the new overnight rate from the Bank's press release (out at 9:45 Ottawa time).
  If that page can't be read, use the Bank's daily rate series, which shows a new rate two days later.
- "changes" keeps the last five moves (holds are not listed).
- Banks move prime the day after, by the same amount, so prime moves then. The Bank's weekly prime series corrects it later if needed.
Mortgage rates are not touched: they are checked by hand each month.
"""
import datetime, html, json, os, pathlib, re, urllib.request, zoneinfo

PATH = pathlib.Path(__file__).resolve().parents[1] / "data/rates.json"
OVERNIGHT, PRIME = "V39079", "V80691311"  # target for the overnight rate; typical prime at the six big banks

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (dahrouj.com rate updater)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def series(name):
    data = json.loads(get(f"https://www.bankofcanada.ca/valet/observations/{name}/json?recent=10"))
    return {o["d"]: float(o[name]["v"]) for o in data["observations"]}

def parse_release(page):
    """The overnight rate from a press release: '...its target for the overnight rate by 25 basis points to 2.75%, with...'"""
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))
    m = re.search(r"target for the overnight rate (?:by \d+ basis points )?(?:to|at) (\d+(?:\.\d+)?)\s?([¼½¾])?\s?%", text)
    return float(m[1]) + {"¼": .25, "½": .5, "¾": .75}.get(m[2], 0) if m else None

def release(day):
    try:
        return parse_release(get(f"https://www.bankofcanada.ca/{day[:4]}/{day[5:7]}/fad-press-release-{day}/"))
    except Exception as e:  # not out yet, moved or blocked
        print(f"Press release for {day}: {e}")

def update(rates, announced, prime, today):
    """announced(day) gives the new overnight rate or None; prime is {date: rate}. Changes rates and returns a label, or None."""
    boc, pr, label = rates["bankOfCanada"], rates["prime"], []
    def move_prime(to):
        pr["tdMortgagePrime"] = round(pr["tdMortgagePrime"] + to - pr["rate"], 2)
        pr["rate"] = to
        label.append(f"prime {to:.2f}%")
    due = [d for d in rates["decisionDates"] if boc["decided"] < d <= today]
    new = announced(due[-1]) if due else None
    if new is not None:
        diff = round(new - boc["rate"], 2)
        if abs(diff) > 1 or diff * 4 % 1: raise SystemExit(f"{new}% looks wrong next to {boc['rate']}%. Check it by hand.")
        if diff: boc["changes"] = [[due[-1], new, diff]] + boc["changes"][:4]
        boc.update(rate=new, decided=due[-1])
        label.append(f"overnight {new:.2f}% ({due[-1]})")
    if today > boc["decided"]:
        move = round(boc["rate"] - pr["setAgainst"], 2)
        pr["setAgainst"] = boc["rate"]
        if move: move_prime(round(pr["rate"] + move, 2))
    seen = [d for d in prime if d > boc["decided"]]
    if seen and prime[max(seen)] != pr["rate"]: move_prime(prime[max(seen)])
    return ", ".join(label) or None

def dump(rates):
    """Indented JSON with short lists kept on one line."""
    text = json.dumps(rates, indent=2, ensure_ascii=False)
    return re.sub(r"\[[^\[\]{}]*\]", lambda m: re.sub(r"\s*\n\s*", " ", m[0]).replace("[ ", "[").replace(" ]", "]"), text) + "\n"

def main():
    rates = json.loads(PATH.read_text())
    boc = rates["bankOfCanada"]
    overnight, prime = series(OVERNIGHT), series(PRIME)
    for name, obs, site in (("Overnight", overnight, boc["rate"]), ("Prime", prime, rates["prime"]["rate"])):
        print(f"{name}: {obs[max(obs)]} on {max(obs)} | on the site: {site}")
    if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":  # started by hand: check that press releases can still be read
        for day, rate, _ in boc["changes"]: print(f"Press release {day}: read {release(day)}, expected {rate}")
    today = datetime.datetime.now(zoneinfo.ZoneInfo("America/Toronto")).date().isoformat()
    if not [d for d in rates["decisionDates"] if d > today]:
        print("::warning::Add next year's announcement dates to data/rates.json")
    def announced(day):
        after = [d for d in overnight if d > day]  # a decision takes effect the next business day
        return overnight[max(after)] if after else release(day)
    label = update(rates, announced, prime, today)
    if not label: return print("Nothing new.")
    PATH.write_text(dump(rates))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f: f.write(f"label={label}\n")
    print("Updated:", label)

if __name__ == "__main__": main()
