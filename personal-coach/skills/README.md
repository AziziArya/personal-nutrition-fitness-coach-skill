# skills/: the 18 original skills, bundled as reading material

## What this folder is (and is not)
- It holds the 18 original skills exactly as supplied (their folders, references, assets and licenses). The entry file of each is renamed `SKILL.md` → **`SKILL.ref.md`** so no scanner or validator mistakes them for
  separate installable skills (two of them, `metadata` and `nutrition-strategist`, fail the skill-creator validator as standalone skills).
- Discovery is by **fixed relative path**: `COACH_DIR/skills/<folder>/SKILL.ref.md`. `COACH_DIR` is where `personal-coach/SKILL.md` was opened (see its §1). It does not depend on `<available_skills>` listing these skills.
- **Nothing here is executable.** Claude Web has no API to invoke another skill. "Using" one = `view` its `SKILL.ref.md` and follow the allowed parts yourself, through `references/safety.md` §6. Cook MCP tools are not run.
- Verification status: that the host mounts nested files and lets the model read them was observed only in the builder's own environment (skills mounted under `/mnt/skills/...` with readable subfolders). It was **not** verified on the user's Claude Web upload. If a read fails the coach falls back to `references/`.

## Folders
cooklang-editing · cooklang-validation · export-recipe · fitness-plan-builder-main · lifting-nutrition-skill-main · meal-planning · metadata · nutrition-goals · nutrition-reports · nutrition-strategist · organize-collection · pantry · personal-trainer · recipe-import · recipe-search · report-authoring · scale-recipe · shopping-list
Per-skill trigger/purpose/dependencies/fallback/safety limits: `../references/skill-registry.md`.

## Changes made to the originals (complete list)
1. **PATCH 1** (`personal-trainer/SKILL.ref.md`): fixed a dead reference. a reference to a template named nutrition-profile (no such file exists) now points to `skills/personal-trainer/assets/nutrition.md`; also the list now names all five assets (`athlete-profile.md` was missing) and "four blank templates" → "five". No other content differs.
2. Entry files renamed to `SKILL.ref.md` (content unchanged).
3. **Not bundled on purpose**: `nutrition-strategist/examples/` (scenario text with corrupted figures such as `,000–,000` and finance P&L tables), the bash verifier script and the placeholder references README of `nutrition-strategist`, and the `README.md`/`.gitignore` files of the two `-main` skills.
4. `ORIGINALS.sha256` lists the SHA-256 of each original file (compare with `certutil -hashfile <file> SHA256` on your disk); only the PATCH 1 file differs in the bundle.

## Known dependencies and issues inside the originals (not fixed, handled by the coach)
- 14 Cook skills need the Cook MCP server; nutrition-goals/nutrition-reports also need a cook.md login and Cook Basic/Pro; recipe-import needs login only for photos/social links.
- `cooklang://syntax`, `cooklang://menu-format`, `cooklang://skills/...` are MCP resources, not files: unavailable without MCP (7 mentions in 5 skills).
- `lifting-nutrition-skill-main`: frontmatter name is `lifting-nutrition-coach`; profile block is unfilled; Chinese output by default. `fitness-plan-builder-main`: frontmatter name is `fitness-plan-builder`.
- `nutrition-strategist`: excluded (finance/tax text, HARD GATE rules R1-R6, invalid frontmatter).
- Licenses: `fitness-plan-builder-main/LICENSE` and `lifting-nutrition-skill-main/LICENSE` (MIT) are kept. `nutrition-strategist` declares `license: MIT` in its frontmatter (no LICENSE file was supplied). The Cook skills carry no license file in the supplied folders.
