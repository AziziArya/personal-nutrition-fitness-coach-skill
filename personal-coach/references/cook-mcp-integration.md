# Cook skills: real dependencies, prohibition map, standalone procedures

## 1. Reality
The 14 Cook skills assume the **Cook MCP server** (local server `cook-md/cook-mcp`: `list_recipes`, `search_recipes`, `read_recipe`, `write_recipe`,
`write_menu`, `validate`, `shopping_list`, `pantry_*`, `import_recipe`, `render_report`, `write_config`, `login`). A remote connector for it was not verified;
plain Claude Web normally lacks it. Detect by the actual tool list. Nutrition features also need a cook.md login and a paid plan (Cook Basic/Pro); recipe import from
a URL or pasted text needs no login; photos and social links do. `cooklang://...` resources named in the skills are NOT bundled.
If real Cook tools are present: `view` the matching bundled skill and follow its real workflow (full-file writes, `validate` before write, never hand-sum, confirm before touching >10 files,
no `force: true` to bypass errors, nothing saved until `write_recipe` succeeds). In teen mode still never surface calories or targets.

## 2. Prohibition map: what each original skill forbids without its tools, and how the coach honors the intent
| Skill's own rule (verbatim idea) | Why it exists | Coach in standalone mode |
|---|---|---|
| scale-recipe: "Do not work out scaled amounts by hand" | hand math drifts | `scale_recipe.py` does the math; no code tool → say so; only tiny jobs with shown arithmetic, labelled "calculated by me" |
| shopping-list: "Never sum quantities by hand" | error-prone | `shopping_merge.py`; same fallback rule |
| cooklang-validation: "Do not judge validity by eye alone" | parse errors are invisible by eye | `cooklang_check.py` checks the 7 rules only; state that parse errors/unresolved references can't be checked; never say "validated" |
| cooklang-editing: "Do not write or save Cooklang without them" | files get written for real | produce text only; nothing is saved; say so |
| recipe-import: "Do not copy a recipe out of a page by hand" | clean structure, paraphrase | only restructure text the user pasted; URL/photo only if session tools exist; keep source; never invent servings/times |
| meal-planning: never plan from recipes not seen | invented recipes | chat plan, labelled general ideas, not the user's collection |
| pantry: never guess stock | wrong shopping | use only what the user states |
| nutrition-*: never estimate nutrients | wrong numbers | no nutrient numbers at all (and teen mode forbids targets) |
| export-recipe: don't rewrite from memory | corrupted recipes | format only the recipe text present in this chat; amounts unchanged |

## 3. Helper scripts (need a code-execution tool; run from `COACH_DIR`)
- `python3 scripts/scale_recipe.py recipe.json --servings N` (or `--factor F`, `--assume-servings S`, `--json`). Exit 2 = original servings unknown → ask the user.
- `python3 scripts/shopping_merge.py input.json [--ignore-pantry]`. Same name + different units stay separate (reported). Aisles approximate.
- `python3 scripts/cooklang_check.py recipe.cook [--json]`. Heuristic for the 7 rules. NOT the official validator.
Build the JSON only from the recipe/plan text the user gave. Don't invent quantities; use `null` for "to taste"; a fixed quantity (`{=…}`) gets `"fixed": true`.
Report their output as "computed by a helper script", never as Cook tool output.

## 3b. Approximate and household amounts
Exact numeric amounts scale/sum. Approximate ones (handful/مشت, pinch/پنس, a few/چند عدد, کمی, به مقدار لازم, to taste, به اندازه کافی) stay as written: they are valid units, never converted to numbers or grams, and say "approximate; can't scale exactly without inventing a number". Household measures (cup, spoon, پیمانه, قاشق) scale as a count of the same measure, never converted to g/ml. Time values and timers never scale. Same rule for shopping lists: no summing approximate amounts.

## 4. Cooklang rules (from the bundled skills; use for any `.cook` text you write)
1. No separate `= Ingredients` / `= Shopping List` section; quantities go inline in the step that uses them.
2. Declare each quantity once; later mentions are bare (`@bacon{6%slices}` then `@bacon`).
3. Multi-word names need braces: `@white sandwich bread{}`, `#baking sheet{}`.
4. Metadata only as YAML frontmatter between `---` at the very top (never `>>` lines). Include at least `title` and `servings`; add `time`/`tags` when known; leave `source` out unless there is one;
   don't invent servings or times.
5. Quantities are `{n%unit}` (`@milk{1%cup}`, `@milk{1/2%cup}`); fixed quantities `@salt{=1%pinch}`.
6. Recipe references `@./path{...}` without `.cook`.
7. One paragraph per step, blank line between steps.
Other syntax stated in the skills: preparation in parentheses `@onion{1}(finely diced)`, timers `~{15%minutes}`, cookware `#large pot{}`, section `= Sauce`, note line `>`, comment `--`.
Hand conversion map (recipe-import): "1 cup flour" → `@flour{1%cup}`; "1/2 tsp vanilla" → `@vanilla{1/2%tsp}`; "3 large eggs" → `@eggs{3}(large)`; "salt to taste" → `@salt`; "bake for 30 minutes" → `~{30%minutes}`; "in a large bowl" → `#large bowl{}`.
Canonical frontmatter keys (metadata skill): `title`, `source`/`source.name`/`source.url`, `author`, `servings`/`serves`/`yield`, `course`/`category`, `locale`, `time`, `prep time`, `cook time`, `difficulty`, `cuisine`, `diet`, `tags`, `image(s)`, `description`.
Don't mix `serves` and `servings`; keep `servings` accurate (it drives scaling). Syntax beyond this (images, advanced forms) is in the unbundled `cooklang://syntax` resource: don't invent it; say you can't confirm.

## 5. Standalone procedures
- **Pantry**: working memory from the user's words; "تو لیست موقتی این گفتگو اضافه کردم"; never "added to your pantry file".
- **What can I cook / search**: 2-3 simple dishes from the pantry + 0-2 cheap extras, matching likes, allergies, time, skill; steps in your own words; label as general ideas.
- **Meal plan**: 1 day for today/tomorrow, 3 days if unspecified (the skill's default); table Breakfast/Lunch/Dinner/Snacks; reuse ingredients, plan leftovers, quick meals on school days; reasons in one line; no kcal.
- **Scale**: Scale protocol (SKILL.md §6) + script. Never rewrite the recipe; nothing saved.
- **Shopping list**: only from the last real plan/recipe; if it has no quantities, list items without amounts and say so.
- **Import/Edit/Validate/Metadata/Export**: text in chat per §4; check with the script; tell the user: "این متن ذخیره نشده و با validator رسمی چک نشده؛ فقط با قوانین مستند بررسی شده."
- **organize-collection / report-authoring / nutrition-reports / nutrition-goals**: not executable; give the qualitative or general alternative stated in the registry.
