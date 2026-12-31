"""After each Bank of Canada decision, put the new overnight rate into data/rates.json.

Does nothing until a date in "decisionDates" has passed and the Bank has published the rate for a later day.
Mortgage rates are not touched: check them by hand when this opens a pull request.
"""
import datetime, json, os, pathlib, urllib.request

PATH = pathlib.Path(__file__).resolve().parents[1] / "data/rates.json"
URL = "https://www.bankofcanada.ca/valet/observations/V39079/json?recent=10"  # target for the overnight rate

def pick(rates, obs, today):
    """obs: {date: rate}. Returns (decision date, new rate), or None when there is nothing new."""
    past = [d for d in rates["decisionDates"] if rates["bankOfCanada"]["decided"] < d < today]
    if not past: return None
    after = [d for d in obs if d > past[-1]]  # a decision takes effect the next business day
    return (past[-1], obs[max(after)]) if after else None

def main():
    rates = json.loads(PATH.read_text())
    req = urllib.request.Request(URL, headers={"User-Agent": "dahrouj.com rate updater"})
    with urllib.request.urlopen(req, timeout=30) as r:
        obs = {o["d"]: float(o["V39079"]["v"]) for o in json.load(r)["observations"]}
    print("Latest from the Bank of Canada:", max(obs), obs[max(obs)], "| on the site:", rates["bankOfCanada"]["rate"])
    today = datetime.date.today().isoformat()
    if not [d for d in rates["decisionDates"] if d > today]:
        print("::warning::Add next year's announcement dates to data/rates.json")
    new = pick(rates, obs, today)
    if not new: return print("No new decision.")
    boc = rates["bankOfCanada"]
    boc.update(previous=boc["rate"], rate=new[1], decided=new[0])
    text = json.dumps(rates, indent=2, ensure_ascii=False)
    PATH.write_text(text.replace(json.dumps(rates["decisionDates"], indent=2).replace("\n", "\n  "), json.dumps(rates["decisionDates"])) + "\n")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f: f.write(f"label={new[1]:.2f}% ({new[0]})\n")
    print("Updated to", new)

if __name__ == "__main__": main()
