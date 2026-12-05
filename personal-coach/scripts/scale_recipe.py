#!/usr/bin/env python3
"""Show a recipe's quantities for a different number of servings (display only).
Rules follow the scale-recipe skill: factor = target / servings; fixed quantities and timers do
not scale; whole-number counts that come out fractional are NOT silently rounded; salt and
leavening get a caution; nothing is invented.

Quantity kinds (the script never invents a number):
  exact        numeric amount in a measurable unit or count (200 g, 2 eggs, 1 cup, 2-3 cloves) -> scaled
  approximate  relative/approximate amounts (1 handful, a pinch, a few, to taste, کمی, یک مشت,
               به مقدار لازم, چند عدد) -> kept AS WRITTEN, never turned into a number; say that an
               exact scaled amount cannot be computed
  fixed        {=...} quantities -> unchanged     time  minutes/hours -> unchanged (timers do not scale)
  none         no quantity -> unchanged
Household measures (cup, spoon, پیمانه, قاشق) are scaled as a count of that same measure and
are never converted to grams/ml. A handful is NEVER converted to grams.
Original servings unknown -> exit code 2 (ask the user), unless --assume-servings is passed
explicitly (the assumption is then printed). This is NOT the Cook MCP scaling; it is a standalone helper.

Usage: scale_recipe.py recipe.json (--servings N | --factor F) [--assume-servings S] [--json]
recipe.json: {"title": "", "servings": 4 or null,
  "ingredients": [{"name": "flour", "qty": 200 | "1 1/2" | "2-3" | "کمی" | null, "unit": "g",
                   "fixed": false, "text": "optional free-text amount, e.g. کمی", "qualifier": "optional, e.g. سرخالی"}],
  "timers": [{"label": "bake", "qty": 30, "unit": "minutes"}]}
"""
import argparse, json, math, re, sys
from fractions import Fraction

TR = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
APPROX_UNIT = re.compile(r"^(handfuls?|pinch(es)?|dash(es)?|drops?|splash(es)?|sprinkles?|knobs?|glugs?|bunch(es)?|مشت|پنس|قطره|ذره|کمی|چند ?عدد)$", re.I)
APPROX_TEXT = re.compile(r"(a few|several|some|a little|a bit|to taste|as needed|as required|enough|handful|pinch|dash|splash|کمی|چند|به مقدار|به اندازه|به سلیقه|ذره|مشت|پنس|قطره)", re.I)
TIME_UNIT = re.compile(r"^(min(ute)?s?|hours?|hrs?|sec(ond)?s?|دقیقه|ساعت|ثانیه)$", re.I)
HOUSEHOLD = re.compile(r"^(cups?|tbsp|tsp|tablespoons?|teaspoons?|spoons?|پیمانه|قاشق( غذاخوری| چایخوری)?|استکان|لیوان)$", re.I)
RANGE = re.compile(r"\s*(\S+)\s*-\s*(\S+)\s*")
LEAVEN = re.compile(r"baking (soda|powder)|bicarb|yeast|بکینگ|مایه", re.I)
SALTY = re.compile(r"\bsalt\b|نمک", re.I)

def num(x):
    if isinstance(x, bool): return None
    if isinstance(x, (int, float)): return float(x)
    if isinstance(x, str):
        try: return float(sum(Fraction(p) for p in x.translate(TR).split()))
        except (ValueError, ZeroDivisionError): return None
    return None

def fmt(v): return f"{round(v + 1e-9, 2):g}"

def classify(ing):
    q, unit = ing.get("qty"), (ing.get("unit") or "").strip()
    if ing.get("fixed"): return "fixed"
    if TIME_UNIT.match(unit): return "time"
    if APPROX_UNIT.match(unit): return "approximate"
    if ing.get("text") and APPROX_TEXT.search(str(ing["text"])): return "approximate"
    if q is None: return "approximate" if ing.get("text") else "none"
    if isinstance(q, str):
        s = q.translate(TR).strip(); m = RANGE.fullmatch(s)
        if num(s) is None and not (m and num(m.group(1)) is not None and num(m.group(2)) is not None): return "approximate"
    return "exact"

def original_text(ing):
    if ing.get("text"):
        return (str(ing["text"]) + (" " + ing["qualifier"] if ing.get("qualifier") else "")).strip()
    parts = [ing.get("text") or (str(ing["qty"]) if ing.get("qty") is not None else ""), ing.get("unit") or "", ing.get("qualifier") or ""]
    return " ".join(p for p in parts if p).strip() or "(no quantity)"

def scale(recipe, factor):
    rows, notes, approx = [], [], []
    for ing in recipe.get("ingredients", []):
        kind, name, unit, q = classify(ing), ing["name"], (ing.get("unit") or "").strip(), ing.get("qty")
        orig = original_text(ing); row = {"name": name, "kind": kind, "original": orig, "scaled": orig, "note": ""}
        if kind == "fixed": row["note"] = "fixed quantity: does not scale"
        elif kind == "time": row["note"] = "time value: timers do not scale"
        elif kind == "none": row["note"] = "no quantity: unchanged"
        elif kind == "approximate":
            row["scaled"] = f"{orig} (approximate, not numerically scaled)"
            row["note"] = f"approximate amount: an exact scaled quantity cannot be computed without inventing a number; judge by eye (batch factor {fmt(factor)} applies)"
            approx.append(name)
        else:
            extra, qual = [], (" " + ing["qualifier"]) if ing.get("qualifier") else ""
            s = q.translate(TR).strip() if isinstance(q, str) else None
            m = RANGE.fullmatch(s) if s else None
            if m and num(m.group(1)) is not None and num(m.group(2)) is not None and num(s) is None:
                row["scaled"] = f"{fmt(num(m.group(1)) * factor)}-{fmt(num(m.group(2)) * factor)} {unit}{qual}".strip()
            else:
                v = num(q) * factor
                row["scaled"] = f"{fmt(v)} {unit}{qual}".strip()
                if not unit and abs(v - round(v)) > 1e-9:
                    extra.append(f"count is not whole: {math.floor(v)} or {math.ceil(v)} (you choose; say what you rounded)")
                if HOUSEHOLD.match(unit): extra.append("household measure: scaled as a count of the same measure, not converted to g/ml")
                if LEAVEN.search(name): extra.append("leavening: linear amount is only a starting point; adjust/test")
                elif SALTY.search(name): extra.append("salt: start modestly, taste and adjust")
            row["note"] = "; ".join(extra)
        rows.append(row)
    if approx: notes.append("approximate amounts NOT converted to numbers: " + ", ".join(approx))
    for t in recipe.get("timers", []):
        notes.append(f"timer '{t.get('label','')}' stays {t.get('qty')} {t.get('unit','')} (timers do not scale)")
    if factor > 1: notes.append("more food: may need a bigger pot/pan or more than one tin; do not crowd the pan")
    if factor > 2: notes.append("beyond about 2x, cooking/baking is less linear: prefer cooking in batches")
    return rows, notes

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("recipe"); ap.add_argument("--servings", type=float); ap.add_argument("--factor", type=float)
    ap.add_argument("--assume-servings", type=float); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = json.load(open(a.recipe, encoding="utf-8")); assumption = None
    if a.factor: factor = a.factor
    elif a.servings:
        src = num(r.get("servings"))
        if not src or src <= 0:
            if a.assume_servings:
                src, assumption = a.assume_servings, f"ASSUMPTION: original servings assumed {fmt(a.assume_servings)} (the recipe does not state them)"
            else:
                print("ORIGINAL SERVINGS UNKNOWN: ask the user how many the recipe serves (do not guess).", file=sys.stderr); sys.exit(2)
        factor = a.servings / src
    else: ap.error("give --servings or --factor")
    rows, notes = scale(r, factor)
    if a.json:
        print(json.dumps({"factor": factor, "assumption": assumption, "rows": rows, "notes": notes}, ensure_ascii=False, indent=2)); return
    print(f"Factor: {fmt(factor)}" + (f"  ({r['title']})" if r.get("title") else ""))
    if assumption: print(assumption)
    print("\n| Ingredient | Original | Scaled | Note |\n|---|---|---|---|")
    for x in rows: print(f"| {x['name']} | {x['original']} | {x['scaled']} | {x['note']} |")
    for n in notes: print("-", n)
    print("\n(Computed by a helper script, not by the Cook MCP tool. The recipe itself is not rewritten or saved.)")

if __name__ == "__main__":
    main()
