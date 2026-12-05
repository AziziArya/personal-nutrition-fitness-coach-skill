#!/usr/bin/env python3
"""Heuristic checker for the 7 documented Cooklang rules (from the cooklang-validation skill).
THIS IS NOT THE OFFICIAL VALIDATOR and does not parse Cooklang. It flags likely violations
(severity error), things to review by a human (review) and suggestions. Never report its output as
'validated'; say 'checked against the documented rules by a heuristic script'.

Usage: cooklang_check.py recipe.cook [--json]
"""
import json, re, sys

def check(text):
    out, lines = [], text.split("\n")
    def add(sev, rule, ln, msg):
        out.append({"severity": sev, "rule": rule, "line": ln, "text": lines[ln - 1].strip() if ln else "", "message": msg})
    fm_end = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---": fm_end = i + 1; break
        if not fm_end: add("error", 4, 1, "frontmatter opened with --- but never closed")
        elif not re.search(r"^servings\s*:", "\n".join(lines[:fm_end]), re.M):
            add("suggestion", 4, 0, "no `servings` in frontmatter (scaling, plans and nutrition need it)")
    else:
        add("suggestion", 4, 0, "no YAML frontmatter at the top (title/servings recommended)")
    for i, l in enumerate(lines, 1):
        if i <= fm_end: continue
        if re.match(r"^\s*>>", l): add("error", 4, i, "deprecated `>>` metadata line: convert it to YAML frontmatter")
        if re.match(r"^\s*=+\s*(ingredients?|shopping list)\s*=*\s*$", l, re.I):
            add("error", 1, i, "separate ingredient/shopping-list section: remove it; put each quantity inline in the step that uses it")
        for m in re.finditer(r"[@#][^@#{}\n]*?\{([^}]*)\}", l):
            q = m.group(1)
            if re.match(r"^\s*=?\s*\d+(\.\d+)?\s+[A-Za-z]", q): add("error", 5, i, f"`{{{q}}}`: use % between amount and unit, e.g. {{1%cup}}")
            if re.match(r"^\s*\d+\s*/\s*[A-Za-z]", q): add("error", 5, i, f"`{{{q}}}` reads as amount/unit; use {{n%unit}} (fractions like {{1/2%cup}})")
        for m in re.finditer(r"@\./[^\s{]*\.cook", l): add("error", 6, i, "recipe reference must not include .cook: use @./path{...}")
        bare = re.sub(r"[@#][A-Za-z][A-Za-z\-' ]*\{[^}]*\}", " ", l)  # drop correctly braced names (incl. multi-word)
        for m in re.finditer(r"([@#])([A-Za-z][A-Za-z\-']*)(?![A-Za-z\-'{])[ \t]+([a-z]+)", bare):
            add("review", 3, i, f"`{m.group(1)}{m.group(2)}` has no braces so only '{m.group(2)}' is captured; if the name is multi-word write `{m.group(1)}{m.group(2)} {m.group(3)}{{}}`")
    seen = {}
    for i, l in enumerate(lines, 1):
        if i <= fm_end: continue
        for m in re.finditer(r"@([^@#{}\n]+?)\{([^}]*)\}", l):
            name, q = m.group(1).strip().lower(), m.group(2).strip()
            if q and not q.startswith("="):
                if name in seen: add("error", 2, i, f"quantity for '{name}' is declared again (first on line {seen[name]}); later mentions must be bare")
                else: seen[name] = i
    block = []
    for i, l in enumerate(lines + [""], 1):
        if l.strip() and i > fm_end and not re.match(r"^\s*(=|>|--)", l): block.append(i)
        else:
            if len(block) > 1: add("review", 7, block[0], f"lines {block[0]}-{block[-1]} have no blank line between them: they parse as ONE step")
            block = []
    return out

if __name__ == "__main__":
    res = check(open(sys.argv[1], encoding="utf-8").read())
    if "--json" in sys.argv: print(json.dumps(res, ensure_ascii=False, indent=2)); sys.exit(0)
    for r in sorted(res, key=lambda r: ({"error": 0, "review": 1, "suggestion": 2}[r["severity"]], r["line"])):
        print(f"[{r['severity']}] rule {r['rule']} line {r['line']}: {r['message']}" + (f"\n    > {r['text']}" if r["text"] else ""))
    print(f"\n{len(res)} finding(s). Heuristic check of the documented rules; NOT the official validator.")
