# Third-party notices

`personal-coach/skills/` contains 18 skills written by other people. They are included **as supplied to the
repository owner** so the coach can read them as reference material. They are NOT covered by this repository's MIT
license; each keeps its original authorship and terms. Only one content change was made (see "Changes").

| Folder in `personal-coach/skills/` | Origin / author information found in the files | License status (what is actually known) |
|---|---|---|
| `fitness-plan-builder-main` | LICENSE file: Copyright (c) 2026 Arnav | MIT (LICENSE file kept in the folder) |
| `lifting-nutrition-skill-main` | LICENSE file: Copyright (c) 2026 George Wong | MIT (LICENSE file kept in the folder) |
| `nutrition-strategist` | frontmatter: author Sandeep Kumar Penchala | frontmatter says `license: MIT`; **no LICENSE file was supplied** |
| `cooklang-editing`, `cooklang-validation`, `export-recipe`, `meal-planning`, `metadata`, `nutrition-goals`, `nutrition-reports`, `organize-collection`, `pantry`, `recipe-import`, `recipe-search`, `report-authoring`, `scale-recipe`, `shopping-list` (14) | Their text refers to the Cook MCP server <https://github.com/cook-md/cook-mcp>, whose README says its `skills/` folder is the canonical copy of these skills | The upstream project is published under **MIT** (shown on its npm/Glama/LobeHub listings). **No LICENSE file was supplied with these folders, and the upstream copyright line was not retrieved.** Before relying on this, copy the exact notice from the upstream repository's LICENSE file. |
| `personal-trainer` | SKILL text: "System distilled from guides by Hawks (@Hawks0x)" | **No license or permission information was found.** Redistribution rights are unverified. |

## Changes made to the third-party files
- In every folder the entry file `SKILL.md` was renamed `SKILL.ref.md` (content unchanged) so the folders are not mistaken for installable skills.
- `personal-trainer/SKILL.ref.md`: one fix to a dead reference (a template named nutrition-profile that does not exist now points to `assets/nutrition.md`; "four" templates corrected to "five").
- `personal-coach/skills/ORIGINALS.sha256` lists the SHA-256 of every original file, so anyone can verify what was changed.
- Not included on purpose: example/backtest files and a bash verifier of `nutrition-strategist` (corrupted figures, finance content).

## If you are an author and want something removed or changed
Open an issue on this repository and the folder will be removed or corrected.

## Not legal advice
This file only states what the files themselves say. It is not legal advice.
