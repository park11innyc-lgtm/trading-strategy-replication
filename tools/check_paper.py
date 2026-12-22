"""Compare every number in the paper's Tables 2-3 and the currency table with the result files."""
import csv, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
txt = open(f"{R}/paper/PAPER_DRAFT_v1.md").read().replace("−", "-")
rows = {}
for l in txt.splitlines():
    if l.startswith("|"):
        c = [x.strip() for x in l.strip("|").split("|")]
        rows.setdefault((c[0], len(c)), c)
bad = n = 0
def num(who, shown, true):
    global bad, n
    n += 1; d = len(shown.split(".")[1]) if "." in shown else 0
    if abs(float(shown) - float(true)) > 0.5 * 10 ** -d + 1e-9:
        bad += 1; print("MISMATCH", who, shown, true)
def same(who, a, b):
    global bad, n
    n += 1
    if a != b: bad += 1; print("MISMATCH", who, a, b)
tick = {"True": "✓", "False": "✗"}
for r in csv.DictReader(open(f"{R}/results/batch1.csv")):
    c = rows[(r["id"], 12)]
    same(r["id"], c[1], {"UNVERIFIABLE": "unverif."}.get(r["reproduction"], r["reproduction"]))
    for i, k in zip(range(2, 9), ("t_rep_is", "oos_months", "oos_sr_net", "oos_sr_stress", "decay_oos", "p_mid", "dsr")):
        num(f"{r['id']}.{k}", c[i], r[k])
    same(r["id"] + ".T1", c[9], tick[r["T1"]]); same(r["id"] + ".T2", c[10], tick[r["T2"]]); same(r["id"], c[11], r["verdict"])
    if r["shift_p"]: same(r["id"] + ".shift", f"{r['id']} {float(r['shift_p']):.3f}" in " ".join(txt.split()), True)
for r in csv.DictReader(open(f"{R}/results/study2_primary.csv")):
    c = rows[(r["combo"], 8)]
    for i, k in zip(range(1, 5), ("hold_sr", "hold_mean_pct", "p_mid", "dsr")): num(f"{r['combo']}.{k}", c[i], r[k])
    same(r["combo"], c[5], tick[r["H1"]]); same(r["combo"], c[6], tick[r["H2"]]); same(r["combo"], c[7], r["verdict"])
f = json.load(open(f"{R}/results/batch2_fxmom.json"))
c = rows[("Months", 3)]; num("fx", c[1], f["is_months"]); num("fx", c[2], f["oos_months"])
c = rows[("Mean before costs, %/mo", 3)]; num("fx", c[1].split()[0], f["is_mean_pct"]); num("fx", c[2], f["oos_mean_gross_pct"])
num("fx", rows[("t before costs", 3)][1].split()[0], f["t_rep_is"])
c = rows[("Net Sharpe", 3)][2].split(); num("fx", c[0], f["oos_sr_net"]); num("fx", c[1].strip("("), f["oos_sr_stress"])
print(f"{n} values checked, {bad} mismatches"); sys.exit(bool(bad))
