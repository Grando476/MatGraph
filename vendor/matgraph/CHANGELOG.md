# Changelog

Semantic versioning: **MAJOR** = a command, environment or look changed so existing documents may
break or render differently; **MINOR** = a new component or option, nothing existing changes;
**PATCH** = fixes and docs with no visible change. Newest first. Every merged change adds an entry.

## 1.0.0 - 2026-10-24

First version as a standalone library, extracted from the `mathpdf` harness repository
(`src/mathpdf/render/assets`, `state/diagram-registry.json`, `samples/diagrams`).

- Class `matgraph` (neobrutalist theme, Plus Jakarta Sans, LuaLaTeX) and package `matgraph-diagrams`.
- Six components: `number-line`, `parabola`, `line-graph`, `venn`, `nested-sets`, `split-set`.
- Registry, reference samples and golden renders; gate `tools/check.py`; kit generator `tools/build_kit.py`.
