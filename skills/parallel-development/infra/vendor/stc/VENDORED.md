# VENDORED — 简明技术中文 (Simplified Technical Chinese, STC)

Vendored copy of the upstream community draft, pulled so the convergence loop's
Chinese-prose gate (`infra/scripts/stc_adapter.py`) runs with zero external arm
step (no package-manager distribution exists; the checker is zero-dependency
stdlib, Python 3.9+).

- Source: <https://github.com/mzopedia/simplified-technical-chinese>
- Upstream commit: `c33a9377fd8d23c667f3fc19f09289b49322ac11` (2026-10-04)
- Upstream state: draft 0.1 — thresholds (操作句 25 字 / 描述句 40 字 / 定语 15 字)
  are UNCALIBRATED upstream values; this repo treats STC findings as advisory
  (rule 4), never blocking.

## File → license mapping

| File | License |
| --- | --- |
| `tools/check.py` | MIT (`LICENSE`) |
| `规范.md`, `词表.md` (text) | CC BY 4.0 (`LICENSE-CC-BY-4.0`) |

Layout preserved from upstream: `check.py` resolves its default vocab at
`../词表.md` relative to itself.

## Updating

Re-copy `tools/check.py` + `规范.md` + `词表.md` from a newer upstream commit,
update the commit line above, and re-run
`python3 infra/test/smoke_gates.py` (smoke_stc) — the smoke fixture asserts a
known violation, so rule-number drift surfaces immediately.
