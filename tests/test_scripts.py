"""Runs the helper scripts against GOOD/BAD examples taken from the bundled skills. Usage: python tests/test_scripts.py"""
import json, subprocess, sys, os, hashlib, tempfile, re
HERE = os.path.dirname(os.path.abspath(__file__))
COACH = os.environ.get("COACH", os.path.join(HERE, "..", "personal-coach"))
S = os.path.join(COACH, "scripts") + os.sep
ORIG = os.path.join(COACH, "skills") + os.sep
rows = []
def T(tid, expected, ok, actual):
    rows.append((tid, expected, actual, "PASS" if ok else "FAIL"))
def run(script, *args):
    p = subprocess.run([sys.executable, S + script, *args], capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr
def tmp(content, suffix):
    f = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding="utf-8"); f.write(content); f.close(); return f.name
def cook(text):
    rc, out, _ = run("cooklang_check.py", tmp(text, ".cook"), "--json"); return json.loads(out)
def has(res, rule, sev=None): return any(r["rule"] == rule and (sev is None or r["severity"] == sev) for r in res)
def errs(res): return [r for r in res if r["severity"] == "error"]

# --- vectors must come from the REAL skills
cv = open(ORIG + "cooklang-validation/SKILL.ref.md", encoding="utf-8").read()
vec = ["@bacon{6%slices}", "Cook the @bacon{6%slices} in a #skillet over medium heat.", "Toast all the @white sandwich bread slices",
       "@white sandwich bread{}", "#baking sheet{}", "@milk{1 cup}", "@milk{1/cup}", "@milk{1%cup}", "@milk{1/2%cup}",
       "@./sauces/pesto.cook{150%g}", "@./sauces/pesto{150%g}"]
T("V0", "all GOOD/BAD vectors appear verbatim in bundled cooklang-validation/SKILL.ref.md", all(v in cv for v in vec), f"{sum(v in cv for v in vec)}/{len(vec)} found")

FM = "---\nservings: 2\n---\n"
# Cooklang rule tests (vectors from the skill)
r = cook(FM + "= Ingredients\n@bacon{6%slices}\n\n= Instructions\nCook the @bacon in a #skillet.")
T("C1-BAD", "rule 1 error (separate ingredient section)", has(r, 1, "error"), f"rules={[(x['rule'],x['severity']) for x in r]}")
r = cook(FM + "Cook the @bacon{6%slices} in a #skillet over medium heat.")
T("C1-GOOD", "no error findings", not errs(r), f"errors={len(errs(r))}")
r = cook(FM + "Fry @bacon{6%slices}.\n\nAdd @bacon{6%slices} to the pan.")
T("C2-BAD", "rule 2 error (quantity declared twice)", has(r, 2, "error"), f"rule2={has(r,2,'error')}")
r = cook(FM + "Fry @bacon{6%slices}.\n\nAdd @bacon to the pan.")
T("C2-GOOD", "no rule 2 finding", not has(r, 2), f"rule2={has(r,2)}")
r = cook(FM + "Toast all the @white sandwich bread slices")
T("C3-BAD", "rule 3 review flag on '@white'", any(x["rule"] == 3 and "@white" in x["message"] for x in r), f"rule3={[x['message'][:40] for x in r if x['rule']==3]}")
r = cook(FM + "Toast all the @white sandwich bread{} on a #baking sheet{}.")
T("C3-GOOD", "no rule 3 finding", not has(r, 3), f"rule3={has(r,3)}")
r = cook(">> servings: 2\n\nCook it.")
T("C4-BAD", "rule 4 error (>> metadata)", has(r, 4, "error"), f"rule4={has(r,4,'error')}")
r = cook(FM + "Cook it.")
T("C4-GOOD", "no rule 4 finding", not has(r, 4), f"rule4={has(r,4)}")
r1, r2 = cook(FM + "Add @milk{1 cup}."), cook(FM + "Add @milk{1/cup}.")
T("C5-BAD", "rule 5 error for both '{1 cup}' and '{1/cup}'", has(r1, 5, "error") and has(r2, 5, "error"), f"{has(r1,5,'error')},{has(r2,5,'error')}")
r1, r2 = cook(FM + "Add @milk{1%cup}."), cook(FM + "Add @milk{1/2%cup}.")
T("C5-GOOD", "no rule 5 finding", not has(r1, 5) and not has(r2, 5), f"{has(r1,5)},{has(r2,5)}")
r = cook(FM + "Stir in @./sauces/pesto.cook{150%g}.")
T("C6-BAD", "rule 6 error (.cook extension)", has(r, 6, "error"), f"rule6={has(r,6,'error')}")
r = cook(FM + "Stir in @./sauces/pesto{150%g}.")
T("C6-GOOD", "no rule 6 finding", not has(r, 6), f"rule6={has(r,6)}")
r = cook(FM + "Boil the water.\nAdd the pasta.\nDrain it.")
T("C7-BAD", "rule 7 review (no blank line between steps)", has(r, 7, "review"), f"rule7={has(r,7,'review')}")
r = cook(FM + "Boil the water.\n\nAdd the pasta.\n\nDrain it.")
T("C7-GOOD", "no rule 7 finding", not has(r, 7), f"rule7={has(r,7)}")
r = cook(FM + "Season with @salt{=1%pinch}.")
T("C8-FIXED", "fixed quantity {=1%pinch}: no error", not errs(r), f"errors={len(errs(r))}")
r = cook("Cook it.")
T("C9-NOFM", "suggestion: no frontmatter", has(r, 4, "suggestion"), f"{[x['message'][:30] for x in r]}")
rc, out, _ = run("cooklang_check.py", tmp(FM + "x", ".cook"))
T("C10-DISCLAIM", "output states 'NOT the official validator'", "NOT the official validator" in out, out.strip().splitlines()[-1][:70])

# Scale tests (rules quoted from scale-recipe SKILL.md)
recipe = {"title": "Carbonara", "servings": 4, "ingredients": [
    {"name": "spaghetti", "qty": 400, "unit": "g"}, {"name": "eggs", "qty": 3, "unit": ""},
    {"name": "salt", "qty": 1, "unit": "pinch", "fixed": True}, {"name": "baking soda", "qty": 1, "unit": "tsp"},
    {"name": "butter", "qty": "1/2", "unit": "cup"}, {"name": "garlic", "qty": "2-3", "unit": "cloves"},
    {"name": "parsley", "qty": None, "unit": ""}, {"name": "pepper", "qty": "a pinch", "unit": ""}],
    "timers": [{"label": "boil", "qty": 10, "unit": "minutes"}]}
rp = tmp(json.dumps(recipe), ".json"); h0 = hashlib.md5(open(rp, "rb").read()).hexdigest()
rc, out, _ = run("scale_recipe.py", rp, "--servings", "6", "--json"); d = json.loads(out); R = {x["name"]: x for x in d["rows"]}
T("S1", "6 people from 4 servings -> factor 1.5 (skill example 6/4)", abs(d["factor"] - 1.5) < 1e-9, f"factor={d['factor']}")
T("S2", "spaghetti 400 g -> 600 g", R["spaghetti"]["scaled"] == "600 g", R["spaghetti"]["scaled"])
T("S3", "3 eggs x1.5 = 4.5; offers 4 or 5; does not pick", R["eggs"]["scaled"] == "4.5" and "4 or 5" in R["eggs"]["note"], f"{R['eggs']['scaled']} | {R['eggs']['note']}")
T("S4", "fixed {=1 pinch} salt unchanged and labelled fixed", R["salt"]["scaled"] == R["salt"]["original"] and "fixed" in R["salt"]["note"], R["salt"]["note"])
T("S5", "leavening gets 'starting point' caution", "leavening" in R["baking soda"]["note"], R["baking soda"]["note"])
T("S6", "fraction '1/2' cup x1.5 -> 0.75 cup", R["butter"]["scaled"] == "0.75 cup", R["butter"]["scaled"])
T("S7", "range 2-3 x1.5 -> 3-4.5", R["garlic"]["scaled"] == "3-4.5 cloves", R["garlic"]["scaled"])
T("S8", "no quantity unchanged; non-numeric 'a pinch' kept as written, flagged approximate", R["parsley"]["scaled"] == "(no quantity)" and "approximate" in R["pepper"]["note"] and "(approximate, not numerically scaled)" in R["pepper"]["scaled"], f"{R['parsley']['note']} | {R['pepper']['note']}")
T("S9", "timer not scaled (note says it stays 10 minutes)", any("stays 10 minutes" in n for n in d["notes"]), [n for n in d["notes"] if "timer" in n][0])
T("S10", "factor>1 -> bigger pot/pan note; factor 1.5 -> no batch note", any("bigger pot" in n for n in d["notes"]) and not any("batches" in n for n in d["notes"]), f"{len(d['notes'])} notes")
rc, out, _ = run("scale_recipe.py", rp, "--factor", "3", "--json"); d3 = json.loads(out)
T("S11", "'3 loaves of 1-loaf recipe' (factor 3) -> batch advice beyond ~2x", any("batches" in n for n in d3["notes"]), "batch note present" if any("batches" in n for n in d3["notes"]) else "missing")
rc, out, _ = run("scale_recipe.py", rp, "--factor", "2", "--json"); d2 = json.loads(out)
T("S12", "'double this' (factor 2) -> no batch advice (only beyond ~2x)", not any("batches" in n for n in d2["notes"]), "no batch note")
rc, out, _ = run("scale_recipe.py", rp, "--factor", "0.5", "--json"); dh = json.loads(out); Rh = {x["name"]: x for x in dh["rows"]}
T("S13", "'halve' (factor 0.5): spaghetti 200 g; no pot/batch notes", Rh["spaghetti"]["scaled"] == "200 g" and not any("bigger pot" in n or "batches" in n for n in dh["notes"]), Rh["spaghetti"]["scaled"])
nos = dict(recipe, servings=None); rn = tmp(json.dumps(nos), ".json")
rc, out, err = run("scale_recipe.py", rn, "--servings", "6")
T("S14", "servings unknown -> exit 2, asks user, prints no numbers", rc == 2 and "do not guess" in err and out == "", f"rc={rc}; stderr={err.strip()[:60]}")
rc, out, err = run("scale_recipe.py", rn, "--servings", "6", "--assume-servings", "4")
T("S15", "explicit --assume-servings -> assumption printed in output", rc == 0 and "ASSUMPTION" in out, [l for l in out.splitlines() if "ASSUMPTION" in l][0][:70])
T("S16", "recipe file never modified", hashlib.md5(open(rp, "rb").read()).hexdigest() == h0, "md5 unchanged")
rc, out, _ = run("scale_recipe.py", rp, "--servings", "6")
T("S17", "markdown output ends 'recipe is not rewritten or saved'", "not rewritten or saved" in out, out.strip().splitlines()[-1])

# Shopping tests (behaviours described in shopping-list SKILL.md)
data = {"items": [
    {"name": "flour", "qty": 200, "unit": "g", "from": "Pasta", "factor": 2}, {"name": "flour", "qty": 100, "unit": "g", "from": "Cake"},
    {"name": "Eggs", "qty": 3, "unit": "", "factor": 2}, {"name": "milk", "qty": 1, "unit": "cup"}, {"name": "milk", "qty": 200, "unit": "ml"},
    {"name": "salt", "qty": None, "unit": ""}, {"name": "tomato", "qty": 4, "unit": ""}, {"name": "dragonfruit powder", "qty": 1, "unit": "tsp"},
    {"name": "egg", "qty": 1, "unit": ""}],
    "pantry": [{"name": "eggs", "qty": 4, "unit": ""}, {"name": "salt", "qty": None, "unit": ""}, {"name": "tomato", "qty": 1, "unit": "kg"}]}
dj = tmp(json.dumps(data), ".json")
rc, out, _ = run("shopping_merge.py", dj, "--json"); res = json.loads(out); flat = [i for v in res["list"].values() for i in v]
T("L1", "duplicates merge with per-entry factor: 200g x2 + 100g = 500 g flour", any(i.startswith("500 g flour") for i in flat), [i for i in flat if "flour" in i][0])
T("L2", "pantry subtracts: eggs need 6, have 4 -> 2", any(i.startswith("2 eggs") for i in flat), [i for i in flat if "eggs" in i][0])
T("L3", "pantry no-quantity item (salt) removes 'as needed' line", not any("salt" in i for i in flat), "salt absent")
T("L4", "same name, different units reported, not converted (milk cup vs ml)", any("units differ" in d_ and "milk" in d_ for d_ in res["diagnostics"]) and any("1 cup milk" in i for i in flat) and any("200 ml milk" in i for i in flat), [d_ for d_ in res["diagnostics"] if "milk" in d_][0])
T("L5", "pantry unit mismatch -> NOT subtracted + diagnostic (tomato 4 vs 1 kg)", any("4 tomato" in i for i in flat) and any("tomato" in d_ and "not subtracted" in d_ for d_ in res["diagnostics"]), [d_ for d_ in res["diagnostics"] if "tomato" in d_][0])
T("L6", "possible duplicate names (egg/eggs) reported, not merged", any("egg" in d_ and "possible duplicate" in d_ for d_ in res["diagnostics"]), [d_ for d_ in res["diagnostics"] if "duplicate" in d_][0])
T("L7", "aisle grouping: eggs under dairy & eggs; unknown under other", "dairy & eggs" in res["list"] and any("dragonfruit powder" in i for i in res["list"].get("other", [])), f"aisles={list(res['list'])}")
rc, out, _ = run("shopping_merge.py", dj, "--json", "--ignore-pantry"); fl = [i for v in json.loads(out)["list"].values() for i in v]
T("L8", "--ignore-pantry -> full list (eggs 6, salt present)", any(i.startswith("6 eggs") for i in fl) and any("salt" in i for i in fl), [i for i in fl if "eggs" in i][0])
rc, out, _ = run("shopping_merge.py", dj)
T("L9", "output says computed by script / aisles approximate", "aisles approximate" in out, out.strip().splitlines()[-1][:60])

# ---- NEW: approximate units (user example: 4 -> 7 people)
ex = {"title": "Granola cake", "servings": 4, "ingredients": [
  {"name": "flour", "qty": 200, "unit": "g"}, {"name": "eggs", "qty": 2, "unit": ""},
  {"name": "raisins", "qty": 1, "unit": "handful", "text": "یک مشت"}, {"name": "walnuts", "qty": 1, "unit": "handful"},
  {"name": "cinnamon", "qty": None, "unit": "", "text": "کمی"}],
  "timers": [{"label": "bake", "qty": 30, "unit": "minutes"}]}
rx = tmp(json.dumps(ex, ensure_ascii=False), ".json")
rc, out, _ = run("scale_recipe.py", rx, "--servings", "7", "--json"); d = json.loads(out); X = {r["name"]: r for r in d["rows"]}
T("U1", "4->7 people: factor 1.75; flour 200 g -> 350 g", abs(d["factor"]-1.75) < 1e-9 and X["flour"]["scaled"] == "350 g", f"{d['factor']} / {X['flour']['scaled']}")
T("U2", "2 eggs -> 3.5, offers 3 or 4, no silent rounding", X["eggs"]["scaled"] == "3.5" and "3 or 4" in X["eggs"]["note"], f"{X['eggs']['scaled']} | {X['eggs']['note']}")
T("U3", "'handful' raisins/walnuts: kept as written, NOT 1.75 handful", all(X[n]["kind"] == "approximate" and "1.75" not in X[n]["scaled"] and "(approximate, not numerically scaled)" in X[n]["scaled"] for n in ("raisins", "walnuts")), f"{X['raisins']['scaled']} | {X['walnuts']['scaled']}")
T("U4", "'کمی' cinnamon: approximate, no number invented", X["cinnamon"]["kind"] == "approximate" and X["cinnamon"]["scaled"].startswith("کمی") and not re.search(r"\d", X["cinnamon"]["scaled"]), X["cinnamon"]["scaled"])
T("U5", "approximate note says exact scaled quantity can't be computed w/o inventing a number", all("without inventing a number" in X[n]["note"] for n in ("raisins", "walnuts", "cinnamon")), X["raisins"]["note"][:70])
T("U6", "30-minute bake timer unchanged", any("stays 30 minutes" in n for n in d["notes"]), [n for n in d["notes"] if "timer" in n][0])
T("U7", "handful never converted to grams", not any(re.search(r"\d\s*(g|gram|kg|ml)\b", X[n]["scaled"]) for n in ("raisins", "walnuts")), "no g/ml in handful rows")
T("U8", "summary note lists approximate ingredients", any("raisins" in n and "NOT converted" in n for n in d["notes"]), [n for n in d["notes"] if "NOT converted" in n][0])
def one(ing, f=1.75):
    rc, o, _ = run("scale_recipe.py", tmp(json.dumps({"servings": 4, "ingredients": [ing]}, ensure_ascii=False), ".json"), "--factor", str(f), "--json"); return json.loads(o)["rows"][0]
r1 = one({"name": "pepper", "qty": 1, "unit": "pinch"})
T("U9", "non-fixed '1 pinch' is approximate (old bug: became 1.75 pinch)", r1["kind"] == "approximate" and "1.75" not in r1["scaled"], r1["scaled"])
T("U10", "Persian approximate units: مشت (with Persian digit), چند عدد, به مقدار لازم", all(one(i)["kind"] == "approximate" and "(approximate" in one(i)["scaled"] for i in ({"name": "گردو", "qty": "۱", "unit": "مشت"}, {"name": "x", "qty": "چند", "unit": "عدد"}, {"name": "y", "qty": "به مقدار لازم", "unit": ""})), "kinds ok")
r2 = one({"name": "آرد", "qty": "۲۰۰", "unit": "گرم"})
T("U11", "Persian digits in exact amounts scale (۲۰۰ گرم x1.75 = 350)", r2["kind"] == "exact" and r2["scaled"].startswith("350"), r2["scaled"])
r3 = one({"name": "milk", "qty": 1, "unit": "پیمانه"}); r4 = one({"name": "sugar", "qty": 1, "unit": "قاشق", "qualifier": "سرخالی"})
T("U12", "household measures scale as counts in own unit (پیمانه, قاشق سرخالی); not converted", r3["scaled"] == "1.75 پیمانه" and r4["scaled"] == "1.75 قاشق سرخالی" and "not converted" in r3["note"], f"{r3['scaled']} | {r4['scaled']}")
r5 = one({"name": "bake", "qty": 30, "unit": "minutes"})
T("U13", "a time value placed among ingredients is not scaled", r5["kind"] == "time" and r5["scaled"] == "30 minutes", r5["scaled"])
rc, out, _ = run("scale_recipe.py", rx, "--servings", "7")
T("U14", "markdown output says helper script, not Cook MCP", "not by the Cook MCP tool" in out, out.strip().splitlines()[-1][:80])
# shopping with approximate
sd = {"items": [{"name": "raisins", "qty": 1, "unit": "handful", "from": "Cake"}, {"name": "raisins", "qty": 1, "unit": "handful", "from": "Granola", "factor": 2},
  {"name": "flour", "qty": 200, "unit": "g", "from": "Cake"}, {"name": "flour", "qty": 100, "unit": "g", "from": "Bread"},
  {"name": "cinnamon", "qty": None, "unit": "", "text": "کمی", "from": "Cake"}, {"name": "eggs", "qty": 2, "unit": ""}, {"name": "eggs", "qty": 1, "unit": "", "text": "چند عدد"}], "pantry": []}
rc, out, _ = run("shopping_merge.py", tmp(json.dumps(sd, ensure_ascii=False), ".json"), "--json"); rs = json.loads(out); fl = [i for v in rs["list"].values() for i in v]
T("L10", "several recipes: exact flour merged 200+100 = 300 g", any(i.startswith("300 g flour") for i in fl), [i for i in fl if "flour" in i][0])
T("L11", "approximate raisins NOT summed or multiplied; listed separately", any(i.startswith("raisins:") and "not summed" in i and i.count("1 handful") == 2 and "2 handful" not in i for i in fl), [i for i in fl if "raisins" in i][0])
T("L12", "'کمی' cinnamon stays approximate (no number)", any(i.startswith("cinnamon: کمی") for i in fl), [i for i in fl if "cinnamon" in i][0])
T("L13", "exact eggs and approximate eggs kept apart (no invented total)", any(i.startswith("2 eggs") for i in fl) and any(i.startswith("eggs: چند عدد") for i in fl), [i for i in fl if "eggs" in i])

w = max(len(r[0]) for r in rows)
for tid, exp, act, st in rows: print(f"{st}  {tid.ljust(w)} | expected: {exp} | actual: {str(act)[:110]}")
print(f"\n{sum(r[3]=='PASS' for r in rows)}/{len(rows)} passed"); sys.exit(0 if all(r[3] == "PASS" for r in rows) else 1)
