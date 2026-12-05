# Testing: what was and was not verified

## Executed (in the builder's sandbox, on the final package)
- `tests/test_scripts.py`: **62/62** checks on `scale_recipe.py`, `shopping_merge.py`, `cooklang_check.py`. Cooklang GOOD/BAD vectors are
  taken verbatim from the bundled `cooklang-validation` skill. Includes: 4→7 servings (flour 350 g, eggs 3.5 → "3 or 4"), handfuls/pinches/"کمی"
  kept as written, Persian digits/units, timers unchanged, unknown servings → exit code 2, no numbers invented, approximate amounts never summed.
- `tests/static_checks.py`: **33/33**: zero dead path references (coach + bundled files), 18 folders present and registered, bundled files identical to the originals except one documented fix, frontmatter valid, required rules present in the text.
- skill-creator `quick_validate` on `personal-coach`: valid. On the 18 originals as standalone skills: 16 valid; `metadata` rejected (angle brackets in description), `nutrition-strategist` rejected (unexpected frontmatter keys).
- Original-file integrity: all 38 original files were re-copied from the owner's disk and SHA-256-compared before bundling (`personal-coach/skills/ORIGINALS.sha256`).
- ZIP built by `tools/package.py`: integrity OK, single top-level folder.

## NOT verified
- Uploading the ZIP to Claude Web and the coach's behavior in a live conversation (the 16 scenarios in `personal-coach/references/test-scenarios.md` are expectations, not recorded runs).
- That the host exposes the bundled files exactly as expected.
- Anything requiring Cook MCP, a cook.md login or a paid plan.
- The official Cooklang validator (the checker is a heuristic).
