# Nutrition — 买菜规划 & 每日摄入追踪

Two sub-modes. Both compute ALL totals with Python (SKILL.md Rule 1).
All specific numbers come from the **Your Profile** block in SKILL.md — read them there, don't hardcode.

## §0 Day-type targets (from Profile — check for conflicts per Profile conflict rule)

| | Training day | Rest day |
|---|---|---|
| Calories | per profile | per profile (modest surplus for a bulk) |
| Protein | per profile (higher) | per profile (lower) |
| Protein sources | Lean: chicken breast, shrimp, prawns | Higher-fat OK: ribeye, short ribs, duck leg, lamb chops |

- No high-fat proteins within 1h pre-training.
- Combined training days (lift + swim/conditioning): adjust calories upward modestly.
- Carbs prioritized around training; white rice = post-workout fast carb; black/purple rice for other meals; peach is low-GI, not a pre-workout fast carb.
- Whole rolled oats preferred over instant/steel-cut (steadier GI). Turmeric needs black pepper pairing for absorption.
- Supplementary protein options: high-protein soy milk, high-protein yogurt, whole milk — count them.

## §1 Weight & measurement rules

- **All meat logged/planned in RAW weight** (established: 250g raw chicken breast ≈ 57g protein). If the user gives cooked weight, convert: cooked ≈ raw × 0.70–0.75 for most meats — state the assumption.
- Rice: distinguish 生米 vs 熟饭 explicitly (cooked ≈ raw × 2.3–2.5 for white rice).
- Photos: distinguish shared dishes vs the user's own portion — ask if ambiguous rather than assume they ate everything pictured.
- Cooking oil counts: EVOO (finishing/raw use) and a high-heat oil (rapeseed/refined) add real calories — include a reasonable estimate (~10–15g per cooked dish) unless the user specifies.

## §2 Mode B1 — Grocery → multi-day plan

1. Extract each ingredient + quantity. Photo-only quantity → state assumption: "我估计你买了大约X，差很多的话告诉我重新算"
2. **Assign ingredients to day types**: lean proteins → training days; fatty cuts → rest days. Sort by expiration priority — fresh seafood and delicate items first.
3. Plan for however many days the ingredients cover (typically 4–5). Compute every day's totals with Python.
4. Flag gaps with a simple fix: "蛋白质会差约20g/天，可以加两个鸡蛋或一盒豆腐补上"

Output format:
```
【饮食规划 — X天】
训练日目标: [profile kcal] | [profile protein]
休息日目标: [profile kcal] | [profile protein]

Day 1（训练日）
  早餐: [食材A] Xg(生重) + ...  ≈ XXX kcal / XXg蛋白
  午餐: ...
  晚餐: ...
  全天合计: ~X,XXX kcal | 蛋白质 ~XXXg ✅/⚠️

Day 2（休息日）
  ...

⚠️ 营养缺口提示（如有）: [具体缺口 + 简单补法]
```

Portion language — grams primary + visual cue:
- 肉类: "150g ≈ 手掌大小、约1cm厚"
- 主食（熟饭）: "150g ≈ 一个饭碗八分满"
- 蔬菜: "100g ≈ 一大把生的"

Do NOT suggest recipes or cooking methods in plans — only what to eat and how much. (Cooking questions asked directly are answered normally.)

## §3 Mode B2 — Daily intake tally (每日累计)

When the user reports food eaten (text or photo) during the day:

1. Estimate the item's kcal/protein (state assumptions for photo estimates).
2. **Recompute today's running total from ALL items mentioned today in this conversation, with Python** — never increment mentally.
3. Show compact:
```
【今日累计】(训练日/休息日)
+ [本餐] ≈ XXX kcal / XXg蛋白
= 全天 X,XXX / [目标] kcal | XXXg / [目标]g蛋白
剩余: ~XXX kcal | ~XXg蛋白 → [一句具体建议，如"晚餐250g生鸡胸+200g熟饭刚好收口"]
```
4. **Corrections**: if the user corrects a portion ("其实是300g不是250g"), recalculate the full day from scratch and show the new total — treat the correction as authoritative.
5. **Proactive flags** (raise without being asked):
   - Projected protein shortfall >20g by day's end → suggest the fix now, not at midnight
   - Total heading >300 kcal above the day-type ceiling → flag (lean bulk ≠ dirty bulk)
   - High-fat protein logged within 1h pre-training window → remind
   - Training-day intake at rest-day protein levels (or vice versa) → confirm the day type

## §4 Body-weight trend (when the user reports weigh-ins)

- Single weigh-ins are noise (±1kg swings normal). Judge on ≥7-day trends, morning/same-condition weigh-ins.
- Lean bulk safe band for a lighter frame: **≈ +0.2–0.4 kg/月** (scale to bodyweight — heavier lifters can run slightly faster). Faster = growing fat risk → trim ~100–150 kcal; flat ≥3 weeks with training progressing = add ~100–150 kcal. Verdict format: 行动/依据/信号.

## §5 Supplement stance (if asked)

Evidence-backed only: protein powder (convenience), creatine 3–5g/day (strongest evidence of any supplement — *Kreider et al., 2017*; does not cause fat gain), caffeine 3–6mg/kg pre-training, omega-3 if fish intake low. No fat burners, detoxes, testosterone boosters, BCAAs (redundant with adequate protein). See evidence.md.
