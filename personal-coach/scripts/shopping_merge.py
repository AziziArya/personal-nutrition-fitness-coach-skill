#!/usr/bin/env python3
"""Merge ingredients from recipes/a plan into one shopping list, subtract the pantry, group by aisle.
Follows what the shopping-list skill describes (merge duplicates, scale per entry, subtract pantry,
report units that cannot be merged). It invents nothing:
  * exact numeric amounts with the same name+unit are summed (x per-entry factor);
  * same name with a different unit stays separate and is reported (no unit conversion);
  * APPROXIMATE amounts (handful, pinch, a few, to taste, کمی, یک مشت, به مقدار لازم, چند عدد...) are
    NEVER summed or multiplied: they are listed separately as approximate.
Aisles come from a small built-in keyword map (approximate; NOT aisle.conf). This is NOT the Cook MCP
`shopping_list` tool; it is a standalone helper.

Usage: shopping_merge.py input.json [--ignore-pantry] [--json]
input.json: {"items": [{"name": "eggs", "qty": 6, "unit": "", "from": "Omelette", "factor": 2,
                        "text": "optional free-text amount, e.g. کمی"}],
             "pantry": [{"name": "eggs", "qty": 4, "unit": ""}]}
"""
import argparse, json, re
from collections import OrderedDict
from fractions import Fraction

TR = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
APPROX_UNIT = re.compile(r"^(handfuls?|pinch(es)?|dash(es)?|drops?|splash(es)?|sprinkles?|knobs?|glugs?|bunch(es)?|مشت|پنس|قطره|ذره|کمی|چند ?عدد)$", re.I)
APPROX_TEXT = re.compile(r"(a few|several|some|a little|a bit|to taste|as needed|as required|enough|handful|pinch|dash|splash|کمی|چند|به مقدار|به اندازه|به سلیقه|ذره|مشت|پنس|قطره)", re.I)
TIME_UNIT = re.compile(r"^(min(ute)?s?|hours?|hrs?|sec(ond)?s?|دقیقه|ساعت|ثانیه)$", re.I)
AISLES = OrderedDict([
    ("produce", "tomato tomatoes cucumber onion onions garlic potato potatoes carrot carrots lettuce spinach herb parsley mint coriander lemon lime apple apples banana bananas orange fruit pepper mushroom zucchini eggplant aubergine cabbage ginger avocado berry grape raisins".split()),
    ("dairy & eggs", "milk yogurt yoghurt cheese butter cream egg eggs kefir".split()),
    ("grains & bread", "bread rice pasta flour oat oats noodle noodles bulgur couscous cereal tortilla bun".split()),
    ("proteins & legumes", "chicken beef lamb fish tuna salmon shrimp meat lentil lentils bean beans chickpea chickpeas tofu".split()),
    ("pantry staples", "oil salt sugar spice cumin turmeric cinnamon vinegar sauce paste honey jam nut nuts walnut walnuts almond stock".split()),
])

def num(x):
    if isinstance(x, bool): return None
    if isinstance(x, (int, float)): return float(x)
    if isinstance(x, str):
        try: return float(sum(Fraction(p) for p in x.translate(TR).split()))
        except (ValueError, ZeroDivisionError): return None
    return None
def norm(s): return re.sub(r"\s+", " ", str(s).strip().lower())
def fmt(v): return f"{round(v + 1e-9, 2):g}"
def aisle(name):
    words = set(re.findall(r"[a-z]+", name))
    for a, kws in AISLES.items():
        if words & set(kws): return a
    return "other"
def kind(it):
    q, u = it.get("qty"), (it.get("unit") or "").strip()
    if TIME_UNIT.match(u): return "time"
    if APPROX_UNIT.match(u): return "approximate"
    if it.get("text") and APPROX_TEXT.search(str(it["text"])): return "approximate"
    if q is None: return "approximate" if it.get("text") else "none"
    return "exact" if num(q) is not None else "approximate"

def build(data, ignore_pantry=False):
    need, approx, diag = OrderedDict(), OrderedDict(), []
    for it in data.get("items", []):
        n, u, k = norm(it["name"]), norm(it.get("unit") or ""), kind(it)
        f = float(it.get("factor", 1))
        if k == "time": diag.append(f"ignored time value for '{n}' (not a shopping item)"); continue
        if k == "approximate":
            txt = it.get("text") or " ".join(p for p in [str(it["qty"]) if it.get("qty") is not None else "", it.get("unit") or ""] if p)
            approx.setdefault(n, []).append((txt, it.get("from"), f)); continue
        e = need.setdefault((n, u), {"qty": 0.0, "has_qty": False})
        if num(it.get("qty")) is not None: e["qty"] += num(it["qty"]) * f; e["has_qty"] = True
    by_name = {}
    for (n, u) in need: by_name.setdefault(n, []).append(u)
    for n, us in by_name.items():
        if len(us) > 1: diag.append(f"units differ, not merged: {n} [{', '.join(x or 'count' for x in us)}]")
    names = sorted(set(by_name) | set(approx))
    for i, n in enumerate(names):
        for m in names[i + 1:]:
            if n.rstrip("s") == m.rstrip("s"): diag.append(f"possible duplicate names not merged: '{n}' / '{m}'")
    pantry = {}
    if not ignore_pantry:
        for p in data.get("pantry", []):
            pantry.setdefault(norm(p["name"]), []).append((norm(p.get("unit") or ""), p.get("qty")))
    out = OrderedDict()
    for (n, u), v in need.items():
        note = ""
        if n in pantry:
            same = [float(q) for pu, q in pantry[n] if pu == u and q is not None]
            if v["has_qty"] and same:
                have = sum(same); left = max(0.0, v["qty"] - have); note = f" (need {fmt(v['qty'])}, have {fmt(have)})"
                if left == 0: continue
                v = dict(v, qty=left)
            elif not v["has_qty"]: continue
            else: diag.append(f"pantry has '{n}' but its unit/quantity differs: not subtracted")
        label = (f"{fmt(v['qty'])} {u}".strip() + " " + n + note) if v["has_qty"] else f"{n} (as needed)"
        out.setdefault(aisle(n), []).append(label)
    for n, occ in approx.items():
        parts = [f"{t}" + (f" [{fr}]" if fr else "") + (f" x{fmt(f)} batch" if f != 1 else "") for t, fr, f in occ]
        have = " (you may already have it: check your pantry)" if n in pantry else ""
        out.setdefault(aisle(n), []).append(f"{n}: " + " · ".join(parts) + f" — approximate, listed separately, not summed{have}")
    return out, diag

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("input")
    ap.add_argument("--ignore-pantry", action="store_true"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    out, diag = build(json.load(open(a.input, encoding="utf-8")), a.ignore_pantry)
    if a.json: print(json.dumps({"list": out, "diagnostics": diag}, ensure_ascii=False, indent=2)); return
    order = list(AISLES) + ["other"]
    for k in sorted(out, key=order.index):
        print(f"\n## {k}"); [print(f"- [ ] {i}") for i in out[k]]
    if diag: print("\nNotes:"); [print("-", d) for d in diag]
    print("\n(Computed by a helper script, not by the Cook MCP tool; aisles approximate; exact amounts as stated; approximate amounts never converted to numbers.)")

if __name__ == "__main__":
    main()
