# Priority queue — stat-wiki build order (Chris, 2026-12-04)

The dispatcher works Muse-tagged B items in order, then [LIST] epics in Search Console impressions order; A items belong to Antigravity and are never picked up by Muse lanes.

## Antigravity lane (A)

- A1 — Search rebuild.
- A2 — webR engine (STA-892) and new interactive tools.
- A3 — Accessibility chain (beyond in-flight STA-969) and STA-206 templating.

## Muse lane (B)

- B1 — Backlog consolidation: merge the 536 [LIST] tickets into ~12–15 epics by course/topic cluster (every checklist line copied, originals cancelled as "merged into <epic>", one PR per epic); merge the visual-check tickets into one rolling ticket (STA-1595). Target: open issues under 150 without losing a verified fix.
- B2 — STA-868: PR CI runs the full AGENTS.md checklist (all tests, all checkers).
- B3 — Course-chapter checkers: a checker for every course chapter in sources/*/chapters recomputing every printed number in R, R1 verifying; fix mismatches starting with STA-977/978/985/999/1021 (da-05 figures are leads until R1-verified).
- B4 — Visual check fails only on new findings; one rolling ticket (STA-1595).
- B5 — SEO pack: canonical sitemap locs, real lastmod, question titles that don't clash with articles, JSON-LD, Edit-link 404s (STA-867/869).
- B6 — In-flight catch-up: PR fix rounds (#140, #294, #300), STA-67, STA-28 (PR #265), STA-14, STA-969, Siegrist batches (STA-1002/1003/1004), verified closures.
- B7 — Lab bugs STA-886/891/873/871, each with a test.
- B8 — New articles: leverage, Cook's distance, McNemar, chi-squared goodness of fit, then the gap list (sw-1 on sources).
- B9 — [LIST] epics, highest impressions first.

## Lane rules

Beast: hardest code only (CI, chapter checkers), $2 cap per task, stop at $1 left. R1: recompute every number for B3; verify maths claims in any content PR before it opens. sw-1: source verification for B8 and citation fixes. Gemini lane: content batches and [LIST] epic flushes on its own branches. Subagents: B5, B7. Target 6–8 PRs in flight; no two PRs touch the same file; one purpose per PR; full AGENTS.md checklist before every push; authors merge their own PRs only when the checklist and CI are green; no force-push; no content deletion; deploys only via merges.
