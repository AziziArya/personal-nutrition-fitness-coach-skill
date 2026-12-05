# Skill registry: all 18 bundled skills

## Execution status (read first)
No original skill is executed by this package. Claude Web has no API to run another skill or its tools. What is really runnable: three helper scripts in `scripts/` (need a code-execution tool): `scale_recipe.py` (covers scale-recipe), `shopping_merge.py` (covers shopping-list), `cooklang_check.py` (heuristic for the 7 documented rules of cooklang-validation, NOT the official validator). Everything else is reference material the coach reads and follows itself. Cook MCP tools, `cooklang://...` resources, cook.md login and Cook Basic/Pro features are not available unless the session really shows them.

## Dependency matrix (from the real skill files)
| Skill | Cook MCP | External tool | Login | Paid | Standalone fallback | Possible without dependencies |
|---|---|---|---|---|---|---|
| pantry | yes | none | no | no | session pantry from user's words | track what the user says in this chat |
| recipe-search | yes | none | no | no | labelled general ideas | suggest simple dishes (not from a collection) |
| meal-planning | yes (+ `cooklang://menu-format`) | none | no | no | chat table | one-day/3-day plan in chat; no `.menu` file |
| scale-recipe | yes | none | no | no | `scale_recipe.py` | scale a pasted recipe (needs code tool) |
| shopping-list | yes | none | no | no | `shopping_merge.py` | merge lists from pasted recipes (needs code tool) |
| recipe-import | yes | URL fetch/vision for URL/photo | URL and text: no; photos/social: yes | photos/social: yes (Cook Basic/Pro allowance) | restructure pasted text | clean up pasted recipe text; nothing imported/saved |
| cooklang-editing | yes (+ `cooklang://syntax`) | none | no | no | text in chat + heuristic check | write `.cook` text from the documented rules |
| cooklang-validation | yes (`validate`) | none | no | no | `cooklang_check.py` heuristic | check 7 rules only; no parse-error detection; never "validated" |
| metadata | yes | none | no | no | frontmatter text | write frontmatter for one pasted recipe |
| organize-collection | yes (folder access) | none | no | no | none | general advice only |
| export-recipe | yes | none | no (plain templates) | no | format pasted recipe | Markdown/JSON/text of a recipe in chat |
| report-authoring | yes | none | nutrition functions: yes | nutrition functions: yes | prose summary | summary in chat |
| nutrition-reports | yes | none | yes | yes | qualitative variety review | no numbers (teen mode forbids anyway) |
| nutrition-goals | yes | none | yes | yes | none | nothing (forbidden in teen mode) |
| personal-trainer | no | persistent `coach-data/` folder (not in Web) | no | no | chat log + Profile Card | filtered training guidance |
| fitness-plan-builder-main | no | optional: interview widgets, web research, xlsx/docx, account memory | no | no | in-chat interview | filtered plan structure |
| lifting-nutrition-skill-main | no | Python/shell for tallies (suppressed) | no | no | weekly-review structure | filtered review/stall logic |
| nutrition-strategist | no | none | no | no | n/a | excluded: nothing used |

## Validator results on the 18 originals (skill-creator `quick_validate`, standalone-skill rules)
| Skill | Result |
|---|---|
| cooklang-editing | valid |
| cooklang-validation | valid |
| export-recipe | valid |
| fitness-plan-builder-main | valid |
| lifting-nutrition-skill-main | valid |
| meal-planning | valid |
| metadata | REJECTED: Description cannot contain angle brackets (< or >) |
| nutrition-goals | valid |
| nutrition-reports | valid |
| nutrition-strategist | REJECTED: Unexpected key(s) in SKILL.md frontmatter: author, chain, status, tags, token_budget, type, updated, version. Allowed properties are: allowed-tools, c |
| organize-collection | valid |
| pantry | valid |
| personal-trainer | valid |
| recipe-import | valid |
| recipe-search | valid |
| report-authoring | valid |
| scale-recipe | valid |
| shopping-list | valid |
The two rejections are metadata/syntax problems of the frontmatter (not reasons about nutrition content). Neither is needed at runtime: `metadata` is bundled as reading material (its frontmatter issue doesn't matter when read as a file); `nutrition-strategist` is excluded from runtime for content reasons (finance/tax text, HARD GATE rules R1-R6 incl. a personalization-question gate, corrupted example data). `personal-coach/SKILL.md` itself passes the validator.

Folder = `COACH_DIR/skills/<folder>/`; entry file = `SKILL.ref.md` (original SKILL.md, renamed). Status codes:
**APPLY** = read the bundled instructions and follow the allowed parts yourself (the bundle-reading mechanism is verified only in the
builder's environment, not on the user's Claude Web). **SCRIPT** = a helper script in `scripts/` covers the computation (runtime-tested in the builder's
sandbox). **MCP** = the original workflow needs Cook MCP tools; they are NOT executable in plain Claude Web. **EXCLUDED** = deliberately not used.
"Cook MCP" = local server `cook-md/cook-mcp`; no remote connector was verified. "Paid" = Cook Basic or Cook Pro (as the skills state).

## A. Cook skills (14). All say "Needs the Cook MCP server". Standalone fallbacks are in `cook-mcp-integration.md`.

### pantry · `pantry/`
- Trigger: "I have eggs...", "what's in my fridge/pantry", "what can I cook", "I ran out of X", "what expires soon".
- Purpose/Input/Output: track stock and expiry; user's stated foods (+ quantities/dates) → updated stock, what to use first, cookable ideas.
- Dependencies: MCP (`pantry_list`, `pantry_update`, `pantry_expiring`, `pantry_depleted`, `pantry_recipes`, `shopping_list`, `write_config`); login no; paid no.
- Related: recipe-search, meal-planning, shopping-list. Conflicts: none.
- Fallback: session pantry in working memory from what the user states; never guess stock; no `pantry.conf` file written; offer a copy-paste list. Status: APPLY.
- Safety: none specific; allergies/dislikes override any idea.

### recipe-search · `recipe-search/`
- Trigger: "find a recipe with X", "what do I have for dinner", "my chicken recipes". Purpose: find recipes in the user's collection by ingredient/tag/title.
- Dependencies: MCP (`search_recipes`, `list_recipes`, `read_recipe`, `pantry_recipes`); login no; paid no. Related: pantry, meal-planning, scale-recipe.
- Fallback: no collection exists → give 2-3 simple ideas from general knowledge in your own words, labelled "ideas, not from your saved recipes". Status: APPLY.
- Safety: allergies/dislikes first; no "diet" or low-calorie filters.

### meal-planning · `meal-planning/`
- Trigger: "meal plan", "برنامه غذایی", "what to eat tomorrow/this week". Purpose: plan meals (a `.menu` file in the original) with pantry use, leftovers, effort.
- Input: days, people, likes/dislikes, allergies, pantry, time. Output: a plan; original default is 3 days if unspecified (we use 1 day for today/tomorrow).
- Dependencies: MCP (`list_recipes`, `search_recipes`, `read_recipe`, `pantry_expiring`, `pantry_recipes`, `shopping_list`, `write_menu`); `.menu` format comes from the `cooklang://menu-format` resource (NOT bundled). Login no; paid no.
- Related: pantry, recipe-search, scale-recipe, shopping-list. Conflicts: meal plans with kcal in personal-trainer/lifting-nutrition (suppressed).
- Fallback: plan as a chat table (Breakfast/Lunch/Dinner/Snacks) from general ideas and what the user said; NOT written as a `.menu`; say it is not from their collection. Status: APPLY.
- Safety: no kcal, no restriction; always include snacks and enough food.

### scale-recipe · `scale-recipe/`
- Trigger: "double", "halve", "for 4 people", "how much flour for 3 loaves". Purpose: show scaled quantities without changing the file.
- Input: the recipe + servings/factor. Output: scaled ingredient list with notes (fixed `{=}` quantities, whole counts, timers, bigger pot, baking non-linear).
- Dependencies: MCP (`read_recipe` with `scale`, `render_report`, `shopping_list`); login no; paid no. Original rule: "Do not work out scaled amounts by hand".
- Fallback: **`scripts/scale_recipe.py`** (SCRIPT; honors the skill's rules; asks when servings unknown; approximate amounts like handful/کمی stay as written and are never turned into numbers). No code tool → state plainly. Status: SCRIPT+APPLY.
- Safety: none. Related: shopping-list, cooklang-editing (permanent change).

### shopping-list · `shopping-list/`
- Trigger: "لیست خرید", "grocery list", "what do I need to buy". Purpose: merged list from recipes/plan, grouped by aisle, pantry subtracted.
- Dependencies: MCP (`shopping_list`, `search_recipes`, `list_recipes`, `write_config` for `aisle.conf`); login no; paid no. Original rule: "Never sum quantities by hand".
- Fallback: **`scripts/shopping_merge.py`** (SCRIPT): merges exact same name+unit, applies per-entry factor, subtracts pantry, reports unit conflicts, lists approximate amounts separately without summing; aisles from a built-in approximate keyword map (not `aisle.conf`). Status: SCRIPT+APPLY.
- Safety: none. Related: meal-planning, scale-recipe, pantry.

### recipe-import · `recipe-import/`
- Trigger: "import this recipe", "add to my collection", pasted recipe text/URL. Purpose: bring a recipe in as Cooklang.
- Dependencies: MCP (`import_recipe`, `write_recipe`, `list_recipes`). Login: URL and pasted text work without login; social-media links and photos need a cook.md account and use the allowance of Cook Basic/Pro (paid).
- Related: cooklang-validation, metadata, export-recipe. Conflicts: none.
- Fallback: restructure the text the user pasted (title, servings only if stated, ingredients, steps) and, if they use Cooklang, write `.cook` text per `cook-mcp-integration.md`; run `scripts/cooklang_check.py`; say nothing was imported or saved. URLs/photos: only if the session has fetch/vision tools; paraphrase, keep the source link. Status: APPLY+SCRIPT.

### cooklang-editing · `cooklang-editing/`
- Trigger: "write/convert this as .cook", "fix/edit my recipe file". Purpose: write or change `.cook` text and keep it valid.
- Dependencies: MCP (`read_recipe`, `write_recipe`, `validate`, search/list); syntax resource `cooklang://syntax` (NOT bundled). Login no; paid no.
- Fallback: edit/produce Cooklang text in chat using only the rules in `cook-mcp-integration.md` (taken from the skill files); run `cooklang_check.py`; say it was not validated by the official tool and not saved. Status: APPLY+SCRIPT.

### cooklang-validation · `cooklang-validation/`
- Trigger: "check/validate my .cook", "fix stray ingredient list / unbraced names". Purpose: find syntax errors and rule violations (7 rules).
- Dependencies: MCP (`validate`, `read_recipe`, `write_recipe`); login no; paid no. Original rule: "Do not judge validity by eye alone instead" (its own table also says rules 1, 2, 3, 5, 6, 7 pass `validate` and must be checked by eye).
- Fallback: **`scripts/cooklang_check.py`** heuristic for the 7 documented rules (SCRIPT). It cannot detect parse errors or unresolved references: say so. Never write "validated". Status: SCRIPT+APPLY.

### metadata · `metadata/`
- Trigger: "add tags/servings/time", "fix frontmatter", bulk metadata. Purpose: YAML frontmatter fields for recipes/menus.
- Dependencies: MCP (`read_recipe`, `write_recipe`, `write_menu`, search/list); login no; paid no. Fallback: write/normalize the frontmatter text for one pasted recipe using the field table in the bundled skill; bulk edits impossible. Status: APPLY.

### organize-collection · `organize-collection/`
- Trigger: "organize/clean up my recipe library", aisle/pantry config setup. Purpose: library-wide structure and metadata audit.
- Dependencies: MCP (list/read/write recipe, `write_config`, `pantry_update`, `pantry_recipes`); folder access required. Fallback: none for the audit; general advice only. Status: MCP (not executable). Low relevance for a teen user.

### export-recipe · `export-recipe/`
- Trigger: "export as Markdown/JSON/PDF-ready text/HTML", "print this recipe". Purpose: recipe or plan to another format.
- Dependencies: MCP (`render_report`, `read_recipe`, `write_config`, `write_recipe`, `write_menu`); plain templates need no login.
- Fallback: format the recipe text the user provided in this chat (never from memory), amounts unchanged, source credit kept; file only if file tools exist. Status: APPLY.

### report-authoring · `report-authoring/`
- Trigger: custom report/printout templates (counts, costs). Dependencies: MCP (`render_report`, `write_config`, `list_recipes`, `shopping_list`); templates without nutrition functions need no login; nutrition functions need login+paid.
- Fallback: write the summary directly in chat; no template saved. Status: MCP (low use).

### nutrition-reports · `nutrition-reports/`
- Trigger: nutrition report/evaluation. Dependencies: MCP + **cook.md login + Cook Basic/Pro** (`aggregate_nutrition`, `get_nutrition`, `render_report`, ...).
- Teen mode: not used for numbers. Fallback: qualitative food-group variety/balance review from what the user ate or planned (`reports-and-weekly-review.md`); never estimate nutrient values. Status: EXCLUDED for numbers; qualitative APPLY.

### nutrition-goals · `nutrition-goals/`
- Trigger: "change this recipe/plan to hit X protein...". Dependencies: MCP + **login + Cook Basic/Pro**.
- Teen mode: FORBIDDEN (numeric targets). Adult mode: not executable without the nutrition service; do not estimate from own knowledge. Status: EXCLUDED.

## B. Fitness and nutrition coaching skills (4)

### personal-trainer · `personal-trainer/`
- Trigger: workouts, programme, log a session, swap an exercise, plateau, "coach". Purpose: programming, logging, progression, deload, exercise library.
- Dependencies: no MCP, no login; expects a persistent `coach-data/` folder (not available/persistent in Web); assets: `athlete-profile`, `exercise-library`, `lift-log`, `programme-template`, `nutrition`. **Bug fixed in the bundled copy:** it pointed to a template named nutrition-profile (no such file exists) and said "four templates" (there are five): it now names `skills/personal-trainer/assets/nutrition.md` and says "five".
- Conflicts: TDEE/macros/supplements/fat-loss defaults, barbell-heavy library, UK-English persona. Fallback/adaptation: `training-guidelines.md` (teen version); log in chat. Safety: see `safety.md` §6. Status: APPLY (filtered).

### fitness-plan-builder-main · `fitness-plan-builder-main/` (frontmatter name: fitness-plan-builder)
- Trigger: "build me a plan", "reassess my plan". Purpose: interview → plan → tracking. Dependencies: none required; optional interview widgets, web research, xlsx/docx delivery, account memory.
- Conflicts: fat loss/recomp/cut/bulk goals, calorie formulas, IF. Fallback: interview-in-chat, plan as text; Profile Card instead of memory. Status: APPLY (filtered).

### lifting-nutrition-skill-main · `lifting-nutrition-skill-main/` (frontmatter name: lifting-nutrition-coach)
- Trigger: review lifting logs, weekly review, stall. Dependencies: Python via shell for tallies (suppressed); the "Your Profile" block ships with unfilled placeholders; replies in Chinese by default (override: user's language).
- Conflicts: adult bulk/cut targets, supplements, Hyrox race loads. Fallback: weekly-review structure and stall order in `training-guidelines.md`/`reports-and-weekly-review.md`. Status: APPLY (filtered).

### nutrition-strategist · `nutrition-strategist/`
- Purpose claimed: macros by goal, micronutrients, supplements, hydration, gut support. Reality: a generic template with finance/tax/`$` text, HARD GATE rules R1-R6, a frontmatter that fails the skill validator (extra keys, duplicate `examples` key). Its example scenarios (corrupted numbers) and bash verifier were deliberately NOT bundled.
- Status: EXCLUDED from runtime. The coach's own `nutrition-guidelines.md` is general knowledge, not derived from this skill.

## Integration roles / orphan check
| Skill | Role in the coach | Orphan? |
|---|---|---|
| pantry | state of foods; first link of "what can I cook" | no |
| recipe-search | idea source | no |
| meal-planning | plans | no |
| scale-recipe | servings (script) | no |
| shopping-list | end of the food chain (script) | no |
| recipe-import, cooklang-editing, cooklang-validation, metadata, export-recipe | recipe-collection path (text only in Web; check script) | no |
| organize-collection, report-authoring | MCP-only, documented, not executable | documented-only |
| nutrition-reports | qualitative variety review only | partial |
| nutrition-goals | forbidden in teen mode | guarded |
| personal-trainer, fitness-plan-builder, lifting-nutrition | training knowledge, filtered | no |
| nutrition-strategist | excluded | excluded (documented) |
