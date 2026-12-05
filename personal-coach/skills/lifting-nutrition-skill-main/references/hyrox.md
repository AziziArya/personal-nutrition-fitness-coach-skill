# Hyrox & Conditioning — Station 7/8、划船、Power/Velocity Work、课表编排

Typical Hyrox priorities: **Station 7** (200m weighted walking lunges) and **Station 8** (wall balls, 100 reps in race). Both are leg-endurance + power under fatigue, arriving at the END of the race — so training must build capacity that survives 7 prior stations, not just fresh-state strength. (Adjust to the user's actual priority stations from their profile.)

## §1 Station 7 — Weighted Walking Lunges (200m)

- **Competition relevance beats machine isolation**: weighted walking lunges themselves are the highest-transfer movement (specificity principle — strong). Leg press / machine work builds the base; lunges convert it.
- Progression path: bodyweight distance → add load (dumbbells/vest) at shorter distance → extend distance at load → race-weight × 200m unbroken.
- Progress ONE variable at a time (load OR distance), ~10–20% jumps.
- Key quality cues: knee tracking, torso upright, continuous stepping rhythm (race rules: rear knee touches, no pausing at top with grounded knee).
- Program on leg day as a finisher or as a standalone conditioning piece — not before heavy compounds.

## §2 Station 8 — Wall Balls

- Demands: squat endurance + shoulder endurance + rhythm under high HR.
- Build with EMOM/interval sets (e.g. 15–20 reps per minute × rising rounds) rather than single max sets — race requires 100 reps with strategic breaks.
- Shoulder day pressing volume carries over; note this link when reviewing shoulder sessions.
- Watch-for: squat depth degrading late in sets = the signal to cap the set, not push through with partials.

## §3 Rowing (Concept2 PM5)

- **Target ladder**: use the user's own baseline pace → their stated intermediate goal → long-term north star (e.g. 2km sub-10:00, which mathematically requires 2:30/500m average — a different league from an intermediate goal; treat it as multi-season, not next-block). Pull the actual numbers from the profile.
- **Sanity-check rule**: pace, distance, and total time must reconcile — verify with Python before drawing conclusions from any rowing screenshot. If the numbers don't reconcile (misread screenshot, different distance, watts vs split confusion), ask the user rather than assuming.
- **Technique principle**: "low frequency, high power" — 18–22 strokes/min with FULL leg drive, not short high-cadence strokes. Review every rowing screenshot against: stroke rate in band? Watts/split improving at same rate?
- Sequencing: legs → hips → arms on the drive; arms → hips → legs on recovery; drive:recovery ≈ 1:2.
- Session review structure: avg split, stroke rate, drive length/watts if shown → verdict on whether power-per-stroke or rate discipline is the limiter → one specific drill (e.g. capped-rate intervals: 4×500m @ r20, target split).

## §4 Power / Velocity Mode

Established assessment (keep consistent): **supplementary tool for explosive lower-body Hyrox work, NOT the primary lean-bulk stimulus.** (Applies to any velocity-based / "power mode" machine setting.)
- Best used on: leg press / squat-pattern machines for concentric speed work — moves the force-velocity curve toward power, which serves lunges under fatigue and wall-ball rhythm.
- Dosage: low reps (3–6), full recovery, stop when speed drops. Place BEFORE heavy strength work or on separate conditioning days — never as fatigued finisher.
- Hypertrophy volume still comes from conventional progressive overload (progression.md §2); don't let power-mode sessions cannibalize those sets.

## §5 Concurrent Training — 编排规则

The interference effect is real but small and manageable with scheduling (*Wilson et al., 2012* — moderate):
- **Hard conditioning (rowing intervals, lunge/wall-ball circuits) and leg day: separate by ≥24h**, ideally 48h. Worst arrangement: hard rowing the day before or after heavy legs.
- Easy/Z2 work (easy row, easy run, easy swim <30 min) can sit next to any lift day — it aids recovery. On combined training days, adjust calories upward.
- Same-day doubles: lift first if the priority is strength/hypertrophy; conditioning first only on dedicated Hyrox-priority days.
- Easy/recovery shoes for Z2 runs; save racing/plated shoes for race day or high-intensity sessions.
- Weekly skeleton to sanity-check against (4 lift days + conditioning): conditioning slots on rest days or appended as low-interference finishers; at least 1 full rest day.

## §6 Review Output Shape (Scene C)

```
【Hyrox/体能复盘】
📊 数据: [pace/splits/stroke rate/load/distance as available — Python-verified]
🎯 对标: [vs current intermediate goal or station demand]
⚙️ 技术判断: [rate discipline / power per stroke / movement quality]
✅ 下次目标:
  1. 行动 / 依据 / 信号
```
