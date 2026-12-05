# Architecture

Pipeline (fixed order): **Safety → Context → Intent → Routing → Response**. Safety also runs again before sending.

- `personal-coach/SKILL.md` is the coordinator. It reads `references/*` on demand (progressive disclosure).
- **Orchestration is not execution.** Claude Web has no API to invoke another skill or start sub-agents. "Using" a bundled
  skill means: open `personal-coach/skills/<folder>/SKILL.ref.md`, then follow the parts allowed by `references/safety.md` §6.
  "Parallel" means two independent parts are reasoned about together in one answer.
- Bundle discovery is by fixed relative path from the folder containing `SKILL.md` (with a `find` fallback and a built-in-references fallback).
- Only three things are executable (need a code-execution tool): `scripts/scale_recipe.py`, `scripts/shopping_merge.py`, `scripts/cooklang_check.py`.
- Cook MCP tools and `cooklang://` resources are never assumed. If they genuinely appear in a session, the original skill workflow may be used.
- Nothing persists. The coach offers a copy-paste Profile Card and never says "saved".
- `nutrition-strategist` is bundled for transparency but excluded from runtime (finance/tax text, a mandatory-question gate, invalid frontmatter).
