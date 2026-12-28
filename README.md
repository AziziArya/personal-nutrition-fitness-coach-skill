<div align="center">

# 🥗 Personal Nutrition & Fitness Coach — a Claude skill

**One coach instead of eighteen skills:** talk naturally about food, pantry, recipes, shopping, workouts and weekly reviews —
the skill detects the intent, applies a teen-safety layer first and answers in one consistent coach voice.

[![tests](https://github.com/AziziArya/personal-nutrition-fitness-coach-skill/actions/workflows/tests.yml/badge.svg)](https://github.com/AziziArya/personal-nutrition-fitness-coach-skill/actions/workflows/tests.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Claude](https://img.shields.io/badge/Claude-skill-D97757?logo=anthropic&logoColor=white)

<img src="docs/social-preview.png" alt="Personal Nutrition & Fitness Coach — a Claude skill — overview" width="760">

</div>

## ✨ At a glance

| | |
|---|---|
| **What** | a Claude custom skill that routes 18 nutrition/fitness sub-skills behind one coach |
| **Safety** | teen-safety layer checked before every answer |
| **Languages** | Persian by default for Persian messages, otherwise the user's language |
| **Quality** | 62 script tests + 33 static checks |

[English](#english) · [فارسی](#فارسی)

---

## English

**One coach instead of eighteen skills.** `personal-coach` is a Claude custom skill that lets a user talk naturally
about food, meals, pantry contents, recipes, shopping lists, workouts, energy and weekly reviews. It detects the
intent, applies a teen-safety layer first, and answers in one consistent coach voice (Persian by default if the user
writes Persian, otherwise the user's language).

### What it really is (honest status)
- A **Claude Web custom skill** (`personal-coach/SKILL.md` + references + helper scripts).
- The 18 original skills are **bundled as reading material** in `personal-coach/skills/`. Claude has no API to run
  another skill, so the coach *reads* them and follows the allowed parts itself. They are **not executed**.
- The 14 Cook skills need the **Cook MCP server** (a local server, not verified as a remote connector) and some need a
  cook.md login and a paid plan. Without them the coach uses standalone procedures and says clearly that nothing was
  saved or officially validated.
- Three **helper scripts** (standard-library Python) do the arithmetic and checks that must not be guessed:
  `scale_recipe.py`, `shopping_merge.py`, `cooklang_check.py` (a heuristic checker for the 7 documented Cooklang
  rules; **not** the official validator).
- **Not verified:** upload and behavior inside a live Claude Web conversation (no live runtime was available).

### Features
- Intent routing: food ideas, pantry → recipe ideas → meal plan, scaling, shopping list, recipe text → Cooklang text, workouts, check-ins, weekly review.
- **Teen mode by default:** no calorie/macro targets, TDEE, deficits, cut/bulk, weight-loss plans, goal weights, body measurements, supplements, maximal lifts, training through pain, or punishment exercise. Red flags (disordered eating, pain, dizziness) trigger a care protocol.
- **No invented numbers:** exact amounts scale; approximate ones (a handful, a pinch, "کمی", "یک مشت") stay as written and are never converted to numbers or grams; timers never scale; unknown servings → the coach asks.
- Honest about persistence: nothing is "saved"; a copy-paste Profile Card is offered instead.

### Install on Claude Web
1. `python tools/package.py` → creates `dist/personal-coach.zip` (one top-level folder `personal-coach/`).
2. Claude → Settings → Capabilities/Skills → upload the ZIP. Enable code execution if you want the helper scripts to run.
3. Chat naturally, e.g. "امروز بعد از مدرسه چی بخورم؟" or "این دستور برای ۴ نفره، برای ۷ نفرش کن".
Tip: don't install the 18 original skills separately; they are already bundled and some would trigger without the safety layer.

### Repository layout
```
personal-coach/        the skill (upload this folder, zipped)
  SKILL.md             coordinator: pipeline, teen mode, honesty rules
  references/          safety, routing, registry, nutrition, training, Cooklang rules, onboarding, reports, test scenarios
  scripts/             scale_recipe.py, shopping_merge.py, cooklang_check.py
  assets/              profile-card.md
  skills/              the 18 original skills (third-party; see THIRD_PARTY_NOTICES.md)
tests/                 test_scripts.py, static_checks.py
tools/package.py       builds dist/personal-coach.zip
docs/                  architecture.md, testing.md
```

### Tests
```
pip install -r requirements.txt
python tests/test_scripts.py     # 62 checks on the helper scripts
python tests/static_checks.py    # 33 static checks (dead references, bundle integrity, rules present)
```
See `docs/testing.md` for exactly what was and was not verified.

### Limitations
Cook MCP, `cooklang://` resources, cook.md login and paid features are unavailable unless your session really has them.
The coach gives general educational guidance, not medical advice, and does not replace a doctor, dietitian or trusted adult.

### License
MIT for the files written for this repository (see `LICENSE`). The 18 folders in `personal-coach/skills/` are third-party
works with their own terms: **read `THIRD_PARTY_NOTICES.md`** (one of them, `personal-trainer`, has no license information).

---

## فارسی

**یک مربی به‌جای هجده Skill.** `personal-coach` یک Skill سفارشی برای Claude است. کاربر طبیعی درباره‌ی غذا، برنامه‌ی غذایی،
مواد موجود در خانه، دستور غذا، لیست خرید، تمرین، انرژی و مرور هفتگی حرف می‌زند. مربی قصد را تشخیص می‌دهد، اول لایه‌ی ایمنی
نوجوان را اعمال می‌کند و با یک لحن واحد جواب می‌دهد.

### وضعیت واقعی (صادقانه)
- یک **Skill سفارشی برای Claude Web** است (`personal-coach/SKILL.md` + referenceها + scriptهای کمکی).
- ۱۸ Skill اصلی به‌صورت **مرجع قابل خواندن** داخل `personal-coach/skills/` هستند. Claude API‌ای برای اجرای Skill دیگر ندارد؛
  پس مربی آن‌ها را **می‌خواند** و بخش‌های مجاز را خودش دنبال می‌کند. این Skillها **اجرا نمی‌شوند**.
- ۱۴ Skill مربوط به Cook به **Cook MCP server** نیاز دارند (سرور محلی؛ اتصال از راه دور تأیید نشده) و بعضی به login در cook.md و
  حساب پولی. بدون این‌ها مربی روال مستقل خودش را به‌کار می‌برد و صریح می‌گوید چیزی ذخیره یا به‌طور رسمی validate نشده.
- سه **script کمکی** (پایتون بدون وابستگی) محاسبه‌ها و بررسی‌هایی را انجام می‌دهند که نباید حدس زده شوند:
  `scale_recipe.py`، `shopping_merge.py`، `cooklang_check.py` (بررسی heuristic برای ۷ قاعده‌ی مستند Cooklang؛ **نه** validator رسمی).
- **تأیید نشده:** آپلود و رفتار داخل یک چت زنده‌ی Claude Web (runtime زنده در دسترس نبود).

### قابلیت‌ها
- مسیریابی قصد: ایده‌ی غذا، pantry ← ایده‌ی دستور ← برنامه‌ی غذایی، scale، لیست خرید، متن دستور ← متن Cooklang، تمرین، check-in، مرور هفتگی.
- **حالت نوجوان به‌صورت پیش‌فرض:** بدون هدف کالری/ماکرو، TDEE، کسری کالری، cut/bulk، برنامه‌ی کاهش وزن، وزن هدف، اندازه‌گیری بدن، مکمل،
  بلند کردن حداکثر، تمرین با درد یا تمرین تنبیهی. نشانه‌های خطر (اختلال خوردن، درد، سرگیجه) پروتکل مراقبت را فعال می‌کنند.
- **بدون عدد ساختگی:** مقدار دقیق scale می‌شود؛ مقدار تقریبی (یک مشت، یک پنس، «کمی») همان‌طور که نوشته شده می‌ماند و هرگز به عدد یا گرم تبدیل
  نمی‌شود؛ زمان‌ها scale نمی‌شوند؛ تعداد نفرات اصلی نامشخص ← مربی می‌پرسد.
- درباره‌ی ذخیره‌سازی صادق است: چیزی «ذخیره نمی‌شود»؛ به‌جایش یک Profile Card قابل کپی می‌دهد.

### نصب روی Claude Web
۱. `python tools/package.py` ← فایل `dist/personal-coach.zip` ساخته می‌شود (یک پوشه‌ی ریشه‌ی `personal-coach/`).
۲. Claude ← Settings ← Capabilities/Skills ← آپلود ZIP. اگر می‌خواهی scriptها اجرا شوند، code execution را روشن کن.
۳. طبیعی حرف بزن؛ مثلاً «امروز بعد از مدرسه چی بخورم؟» یا «این دستور برای ۴ نفره، برای ۷ نفرش کن».
نکته: ۱۸ Skill اصلی را جداگانه نصب نکن؛ داخل بسته هستند و بعضی‌شان بدون لایه‌ی ایمنی فعال می‌شوند.

### تست‌ها
```
pip install -r requirements.txt
python tests/test_scripts.py     # ۶۲ بررسی روی scriptهای کمکی
python tests/static_checks.py    # ۳۳ بررسی ایستا
```
جزئیات «چه چیزی تأیید شد و چه چیزی نشد» در `docs/testing.md` است.

### محدودیت‌ها
Cook MCP، منابع `cooklang://`، login در cook.md و امکانات پولی فقط وقتی هستند که session واقعاً داشته باشد.
مربی راهنمایی آموزشی عمومی می‌دهد، نه مشاوره‌ی پزشکی، و جای پزشک، متخصص تغذیه یا یک بزرگسال مورد اعتماد را نمی‌گیرد.

### لایسنس
فایل‌هایی که برای این ریپو نوشته شده‌اند: MIT (`LICENSE`). ۱۸ پوشه‌ی `personal-coach/skills/` آثار دیگران با شرایط خودشان هستند:
**`THIRD_PARTY_NOTICES.md` را بخوان** (یکی از آن‌ها، `personal-trainer`، هیچ اطلاعات لایسنسی ندارد).

---

**Arya Azizi** — AI & ML engineer · [aryahub.ir](https://aryahub.ir) · [GitHub](https://github.com/AziziArya) — if this project is useful to you, a ⭐ helps others find it.
