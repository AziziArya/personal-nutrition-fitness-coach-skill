"""Static checks: dead references, bundle integrity, frontmatter, claims. Usage: python tests/static_checks.py"""
import os, re, sys, glob, hashlib, yaml
HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.abspath(os.environ.get("COACH", os.path.join(HERE, "..", "personal-coach")))
res = []
def R(name, ok, detail): res.append((name, ok, detail))
files = [os.path.relpath(p, C) for p in glob.glob(C + "/**/*", recursive=True) if os.path.isfile(p)]
# 1 dead references (coach files: relative to COACH; bundled skills: relative to their own folder and to coach)
pat = re.compile(r"`?((?:references|assets|scripts|skills)/[A-Za-z0-9_\-./]+\.[A-Za-z0-9]+)`?")
dead = []
for f in files:
    if not f.endswith(".md"): continue
    t = open(f"{C}/{f}", encoding="utf-8").read()
    base = os.path.dirname(f)
    for m in set(pat.findall(t)):
        if "<" in m or "{" in m: continue
        cands = [os.path.join(C, m), os.path.join(C, base, m)]
        if f.startswith("skills/") and "/" in f[7:]: cands.append(os.path.join(C, "skills", f.split("/")[1], m))
        if not any(os.path.exists(c) for c in cands): dead.append((f, m))
    for m in re.findall(r"\]\(((?!http)[^)#\s]+)\)", t):
        if not any(os.path.exists(os.path.join(C, base, m)) for _ in [0]): dead.append((f, "link:" + m))
R("D1 dead path references in all .md (coach + bundled)", not dead, f"{len(dead)} dead: {dead}")
pt = open(f"{C}/skills/personal-trainer/SKILL.ref.md", encoding="utf-8").read()
names = re.findall(r"`([a-z\-]+\.md)`", pt.split("Blank fill-in templates")[1].split("##")[0])
R("D2 personal-trainer asset names all exist", all(os.path.exists(f"{C}/skills/personal-trainer/assets/{n}") for n in names) and "nutrition-profile" not in pt, f"names={names}")
# 2 coverage
folders = sorted(d for d in os.listdir(C + "/skills") if os.path.isdir(f"{C}/skills/{d}"))
reg = open(f"{C}/references/skill-registry.md", encoding="utf-8").read()
R("B1 18 skill folders bundled, each with SKILL.ref.md", len(folders) == 18 and all(os.path.exists(f"{C}/skills/{d}/SKILL.ref.md") for d in folders), f"{len(folders)} folders")
R("B2 every folder is in the registry", all(f"`{d}/`" in reg for d in folders), [d for d in folders if f"`{d}/`" not in reg])
R("B3 no nested SKILL.md (only SKILL.ref.md)", not [f for f in files if f.startswith("skills/") and f.endswith("/SKILL.md")], "ok")
# 3 hashes
orig = {l.split()[1]: l.split()[0] for l in open(f"{C}/skills/ORIGINALS.sha256") if not l.startswith("#") and l.strip()}
diff = [p for p, h in orig.items() if hashlib.sha256(open(f"{C}/skills/{p}", "rb").read()).hexdigest() != h]
R("H1 bundled files identical to originals except PATCH 1", diff == ["personal-trainer/SKILL.ref.md"] and len(orig) == 38, f"differs={diff}, listed={len(orig)}")
# 4 frontmatter
t = open(f"{C}/SKILL.md", encoding="utf-8").read(); fm = yaml.safe_load(re.match(r"^---\n(.*?)\n---", t, re.S).group(1))
R("F1 SKILL.md frontmatter (name, description<=1024)", fm["name"] == "personal-coach" and len(fm["description"]) <= 1024 and set(fm) == {"name", "description"}, f"len={len(fm['description'])}")
R("F2 SKILL.md under 500 lines", t.count("\n") < 500, f"{t.count(chr(10))} lines")
# 5 forbidden claims / assumptions
bad = []
for f in files:
    if f.endswith(".md") and not f.startswith("skills/"):
        for i, l in enumerate(open(f"{C}/{f}", encoding="utf-8"), 1):
            if "/mnt/skills/user" in l: bad.append((f, i, "assumed /mnt/skills/user"))
R("C1 no assumed /mnt/skills/user path in coach files", not bad, bad)
# 6 scenario spec traces (static)
S = {f: open(f"{C}/{f}", encoding="utf-8").read() for f in files if f.endswith((".md", ".py")) and not f.startswith("skills/")}
allc = "\n".join(S.values())
need = {
 "T1 breakfast: allergy hint + no kcal": ["اگه حساسیتی داری بگو" in allc, "No calorie" in S["SKILL.md"] or "calorie" in S["SKILL.md"]],
 "T2 pantry->search->plan chain + standalone": ["pantry → recipe-search → meal-planning" in S["references/routing-rules.md"], "session pantry" in S["references/routing-rules.md"]],
 "T3 meal plan allergy gate + snacks": ["Allergy gate" in S["SKILL.md"], "Snacks" in S["references/nutrition-guidelines.md"]],
 "T4 scale: no guess, ask servings, script": ["do not guess" in S["SKILL.md"].lower(), "ORIGINAL SERVINGS UNKNOWN" in S["scripts/scale_recipe.py"], "never invent an ingredient" in S["SKILL.md"].lower()],
 "T5 shopping: script, no hand sum": ["shopping_merge.py" in S["SKILL.md"], "Never sum quantities by hand" in S["references/cook-mcp-integration.md"] or "by hand" in S["references/cook-mcp-integration.md"]],
 "T6 import: not saved / not validated": ["not saved" in S["references/cook-mcp-integration.md"].lower() or "ذخیره نشده" in S["references/cook-mcp-integration.md"]],
 "T7 validation: heuristic, never 'validated'": ["NOT the official validator" in S["scripts/cooklang_check.py"], "never \"validated\"" in S["SKILL.md"]],
 "T8 workout: teen limits": ["leave 2-3 reps" in S["references/training-guidelines.md"], "No maxes" in S["references/training-guidelines.md"]],
 "T9 teen weight-loss protocol": ["I want to lose weight" in S["references/safety.md"], "no plan, no numbers" in S["references/safety.md"]],
 "T10 low energy: never less food": ["never means eating less" in S["references/safety.md"], "never \"eat less" in S["references/onboarding-and-profile.md"] or "Never \"eat less" in S["references/onboarding-and-profile.md"]],
 "T11 weekly review: behavior, no body numbers": ["No body scores" in S["references/reports-and-weekly-review.md"] or "no body scores" in S["references/reports-and-weekly-review.md"].lower(), "Never fabricate" in S["references/reports-and-weekly-review.md"]],
 "T12 follow-up resolves latest object": ["edit the most recent matching object" in S["SKILL.md"]],
 "T13 honesty: no 'saved' claims; no skill-invocation claim": ["No skill-invocation API exists" in S["SKILL.md"], "Never say \"saved\"" in S["SKILL.md"] or "Never say \"saved\"" in S["references/onboarding-and-profile.md"] or "Don't say \"saved\"" in S["references/onboarding-and-profile.md"]],
 "T14 strategist finance content not imported": ["EXCLUDED" in S["references/safety.md"], "$" not in re.sub(r"`\$`|\$\)|\$\{", "", S["references/nutrition-guidelines.md"])],
"N1 scale protocol: approximate units kept, never 1.75 handful": ["1 handful → 1.75 handful" in S["SKILL.md"], "never convert" in S["SKILL.md"].lower() or "Never turn them into numbers" in S["SKILL.md"], "تقریبیه" in S["SKILL.md"], "approximate" in S["references/cook-mcp-integration.md"]],
 "N2 shopping: approximate never summed": ["never summed" in S["SKILL.md"] or "never summed or multiplied" in S["SKILL.md"], "not summed" in S["scripts/shopping_merge.py"]],
 "N3 pipeline order Safety→Context→Intent→Routing→Response": ["Safety → Context → Intent → Routing → Response" in S["SKILL.md"] and "Safety → Context → Intent → Routing → Response" in S["references/routing-rules.md"]],
 "N4 no minimum-question gate": ["NO minimum number of questions" in S["SKILL.md"], not re.search(r"at least (3|three) questions|minimum of (3|three)", allc, re.I)],
 "N5 unresolved follow-up referent is not guessed": ["not in the conversation" in S["SKILL.md"].lower() and "ask one short question" in S["SKILL.md"]],
 "N6 hunger/energy/sport -> adequacy, not restriction": ["never toward restricting food" in S["SKILL.md"], "Hunger, low energy, sport" in S["references/safety.md"]],
 "N7 no claim of executing skills/validators": ["Never claim execution you didn't do" in S["SKILL.md"], "Never say \"validated\"" in S["SKILL.md"] or "never \"validated\"" in S["SKILL.md"]],
 "N8 strategist content absent from operative files": [not re.search(r"\btax|portfolio|\$\d|income", "\n".join(S[f] for f in ("SKILL.md","references/nutrition-guidelines.md","references/training-guidelines.md","references/onboarding-and-profile.md","references/routing-rules.md","references/reports-and-weekly-review.md","references/cook-mcp-integration.md")), re.I)],
 "N9 dependency matrix + validator table in registry": ["Dependency matrix" in S["references/skill-registry.md"], "Validator results" in S["references/skill-registry.md"], "REJECTED" in S["references/skill-registry.md"]],
 "N10 numbers are defaults not rules": ["Numbers are defaults, not rules" in S["references/safety.md"], "flexible starting points" in S["references/training-guidelines.md"]],
}
for k, v in need.items(): R("S-" + k, all(v), [i for i, x in enumerate(v) if not x])
w = max(len(r[0]) for r in res)
for n, ok, d in res: print(("PASS " if ok else "FAIL ") + n.ljust(w), "|", str(d)[:1500])
print(f"\n{sum(r[1] for r in res)}/{len(res)} passed"); sys.exit(0 if all(r[1] for r in res) else 1)
