"""Keep the Bank of Canada and prime rates in data/rates.json current.

- After a date in "decisionDates", put in the new overnight rate. "changes" keeps the last five moves (holds are not listed).
- Banks move prime the same day by the same amount, but the Bank of Canada's weekly prime series lags about a week.
  So prime moves with the decision, and a later run corrects it if the published figure is different.
Mortgage rates are not touched: check them by hand when this opens a pull request.
"""
import datetime, json, os, pathlib, re, urllib.request

PATH = pathlib.Path(__file__).resolve().parents[1] / "data/rates.json"
OVERNIGHT, PRIME = "V39079", "V80691311"  # target for the overnight rate; typical prime at the six big banks

def fetch(series):
    req = urllib.request.Request(f"https://www.bankofcanada.ca/valet/observations/{series}/json?recent=10", headers={"User-Agent": "dahrouj.com rate updater"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return {o["d"]: float(o[series]["v"]) for o in json.load(r)["observations"]}

def update(rates, overnight, prime, today):
    """overnight, prime: {date: rate}. Changes rates in place and returns a label, or None when nothing is new."""
    boc, pr, label = rates["bankOfCanada"], rates["prime"], []
    def move_prime(to):
        pr["tdMortgagePrime"] = round(pr["tdMortgagePrime"] + to - pr["rate"], 2)
        pr["rate"] = to
    past = [d for d in rates["decisionDates"] if boc["decided"] < d < today]
    after = [d for d in overnight if past and d > past[-1]]  # a decision takes effect the next business day
    if after:
        new = overnight[max(after)]
        diff = round(new - boc["rate"], 2)
        if diff:
            boc["changes"] = [[past[-1], new, diff]] + boc["changes"][:4]
            move_prime(round(pr["rate"] + diff, 2))
        boc.update(rate=new, decided=past[-1])
        label.append(f"{new:.2f}% ({past[-1]})")
    seen = [d for d in prime if d > boc["decided"]]
    if seen and prime[max(seen)] != pr["rate"]:
        move_prime(prime[max(seen)])
        label.append(f"prime {pr['rate']:.2f}%")
    return ", ".join(label) or None

def dump(rates):
    """Indented JSON with short lists kept on one line."""
    text = json.dumps(rates, indent=2, ensure_ascii=False)
    return re.sub(r"\[[^\[\]{}]*\]", lambda m: re.sub(r"\s*\n\s*", " ", m[0]).replace("[ ", "[").replace(" ]", "]"), text) + "\n"

def main():
    rates = json.loads(PATH.read_text())
    overnight, prime = fetch(OVERNIGHT), fetch(PRIME)
    for name, obs, site in (("Overnight", overnight, rates["bankOfCanada"]["rate"]), ("Prime", prime, rates["prime"]["rate"])):
        print(f"{name}: {obs[max(obs)]} on {max(obs)} | on the site: {site}")
    today = datetime.date.today().isoformat()
    if not [d for d in rates["decisionDates"] if d > today]:
        print("::warning::Add next year's announcement dates to data/rates.json")
    label = update(rates, overnight, prime, today)
    if not label: return print("Nothing new.")
    PATH.write_text(dump(rates))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f: f.write(f"label={label}\n")
    print("Updated:", label)

if __name__ == "__main__": main()
