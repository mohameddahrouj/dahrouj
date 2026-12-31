"""Keep the Bank of Canada and prime rates in data/rates.json current.

- After an announcement ("decisionDates", Wednesdays), a new rate takes effect the next business day. Once the Bank's
  official data feed shows that day, it goes in here. (The Bank's press release pages refuse automated tools.)
- "changes" keeps the last five moves (holds are not listed).
- Banks move prime the same day, by the same amount, so prime moves with it. The Bank's weekly prime series corrects it later if needed.
Mortgage rates are not touched: they are checked by hand each month.
"""
import datetime, json, os, pathlib, re, urllib.request, zoneinfo

PATH = pathlib.Path(__file__).resolve().parents[1] / "data/rates.json"
OVERNIGHT, PRIME = "V39079", "V80691311"  # target for the overnight rate; typical prime at the six big banks

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "dahrouj.com rate updater"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def series(name):
    data = json.loads(get(f"https://www.bankofcanada.ca/valet/observations/{name}/json?recent=10"))
    return {o["d"]: float(o[name]["v"]) for o in data["observations"]}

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
    today = datetime.datetime.now(zoneinfo.ZoneInfo("America/Toronto")).date().isoformat()
    if not [d for d in rates["decisionDates"] if d > today]:
        print("::warning::Add next year's announcement dates to data/rates.json")
    def announced(day):
        after = [d for d in overnight if d > day]
        return overnight[max(after)] if after else None
    label = update(rates, announced, prime, today)
    if not label: return print("Nothing new.")
    PATH.write_text(dump(rates))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f: f.write(f"label={label}\n")
    print("Updated:", label)

if __name__ == "__main__": main()
