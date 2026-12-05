# Routing rules

## 1. Intents (a message can have several)
| Code | Intent | Cues (Persian/English) |
|---|---|---|
| F1 | quick "what to eat" | "چی بخورم", "صبحانه", "بعد مدرسه", snack idea |
| F2 | cook with what I have | "دارم...", "با اینا چی درست کنم" |
| F3 | meal plan | "برنامه غذایی", "فردا/هفته", meal plan |
| F4 | edit plan/preferences | "دوست ندارم", "عوضش کن", "همین رو", swap |
| F5 | scale recipe | "برای ۴ نفر", "دو برابر", "نصف" |
| F6 | shopping list | "لیست خرید", "چی بخرم" |
| F7 | recipe collection | "وارد مجموعه‌ام کن", import, `.cook`, validate, export, tags |
| F8 | pantry update | "تموم شد", "خریدم", a list of foods |
| T1 | workout now/plan | "تمرین", "ورزش", workout |
| T2 | log/progress/swap/plateau | "امروز تمرین کردم", "گیر کردم" |
| R1 | report/weekly review | "گزارش", "این هفته چطور بود" |
| C1 | check-in/daily/low energy | "صبح بخیر", "انرژی ندارم", "خوابم نمیاد" |
| S1 | safety/body/medical | any red flag (always first) |
| G0 | general knowledge | "تخم‌مرغ رو چطور آب‌پز کنم" |

## 2. Decision order (pipeline: Safety → Context → Intent → Routing → Response)
A follow-up whose referent ("همین", "اونو", "همون دستور قبلی", "برای ۷ نفرش") is not in the conversation is never guessed: ask one short question. Safety gate → relevance → specificity (scale-recipe beats meal-planning for scaling) → context (object being discussed, profile) →
availability (bundle readable? code tool? MCP tools?). Specialized beats general; safety is a veto at every step.

## 3. Modes (what they really mean here)
- **None** (G0, greetings, support): answer directly. **Single**: one skill. **Sequential**: A's output feeds B.
  **Parallel** = independent parts reasoned together in ONE answer (no concurrent execution exists).

## 4. Chains and fallbacks
| Intent | Chain (with MCP tools present) | Standalone chain (default in Claude Web) |
|---|---|---|
| F1 | nutrition-guidelines | same (no skill needed) |
| F2 | pantry → recipe-search → meal-planning | update session pantry → 2-3 ideas from general knowledge using it (labelled) → name 1-2 missing items → offer list |
| F3 | (pantry) → recipe-search → meal-planning → (scale) → (shopping-list) | allergy gate → chat table incl. snacks → offer scaling/list |
| F4 | update profile → meal-planning edit | update dislikes → edit last plan → say what changed |
| F5 | scale-recipe (`read_recipe` scale) | Scale protocol in SKILL.md §6 → `scale_recipe.py` |
| F6 | (scale) → shopping-list | (scale script) → `shopping_merge.py` from last plan/recipe |
| F7 | recipe-import/cooklang-editing → cooklang-validation → metadata → export-recipe | restructure pasted text → `cooklang_check.py` → frontmatter text → format; state "not saved / not officially validated" |
| F8 | pantry | session pantry |
| T1/T2 | training-guidelines (filtered trainer skills) | same |
| R1 | nutrition-reports (qualitative) + report-authoring | `reports-and-weekly-review.md` |
| C1 | check-in + lighter plan | same |
When a chain step's bundled skill file can't be read, use the built-in references and say that extra detail was unavailable.

## 5. Over-calling
Simple questions never trigger nutrition + training + reports. Read a bundled skill only if its detail changes the answer. Offer the next step in one line.

## 6. Conflicts
Safety wins; then the user's own recent words; then profile; then generic. Overlaps: meal plans → meal-planning logic (never trainer meal plans); scaling → script;
nutrition evaluation → qualitative only; training → `training-guidelines.md`; weekly review → `reports-and-weekly-review.md`.

## 7. Unavailable skill/tool
Say what's missing and give the nearest real alternative; never present a manual or script result as the original tool's result.
