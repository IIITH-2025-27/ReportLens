"""K extras on the reader matrix runs (runs/reader_matrix): why wrong flags happen, where, and a fair matched comparison.

    python scripts/reader_matrix_extra.py      -> results/reader_matrix_extra.md

  1. Which tools each wrong flag rests on (the readings the verdict used): both Qwen tools only, Qwen + another kind,
     or no Qwen tool.
  2. Per chart type (line / bar / grouped bar): decided and wrong flags.
  3. Catch rate by planted-error size (share of planted errors flagged).
  4. Matched comparison (the proposal's main measure): for each reader and pair rule, the flag-margin level
     (90th / 95th / 97.5th percentile) is CHOSEN on test + dev as the highest coverage with wrong flags <= 5%, then
     MEASURED on holdout, holdout2, holdout3 and final, which played no part in the choice.
"""
from __future__ import annotations

import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from reader_matrix import READER_LABEL, READERS, SETTING_LABEL, SETTINGS, rows_of, stats  # noqa: E402

QWEN = {"vlm_table", "vlm_crop"}
MAIN = ["gate05", "gate03", "neverpair"]


def attribution(rows) -> Counter:
    c = Counter()
    for r in rows:
        if r.verdict == "MISMATCH" and r.gold == "correct":
            used = set(r.trace.tool_values)
            c["both Qwen only" if used and used <= QWEN and len(used) >= 2 else
              "Qwen + other kind" if used & QWEN else "no Qwen tool"] += 1
    return c


def main() -> None:
    out = ["# K extras: why, where, and a matched comparison (six sets pooled unless stated)\n"]

    out += ["## 1. What each wrong flag rests on\n",
            "| Reader | Setting | Wrong flags | Both Qwen tools only | Qwen + other kind | No Qwen tool |", "|---|---|---|---|---|---|"]
    for setting in MAIN:
        for reader in READERS:
            rows, _, _ = rows_of(reader, setting)
            if rows is None:
                continue
            a = attribution(rows)
            out.append(f"| {READER_LABEL[reader]} | {SETTING_LABEL[setting]} | {sum(a.values())} | "
                       f"{a['both Qwen only']} | {a['Qwen + other kind']} | {a['no Qwen tool']} |")

    out += ["\n## 2. Per chart type (main rule)\n",
            "| Reader | Chart type | Claims | Decided | Wrong flags |", "|---|---|---|---|---|"]
    for reader in READERS:
        rows, _, _ = rows_of(reader, "gate05")
        if rows is None:
            continue
        by = defaultdict(list)
        for r in rows:
            by[r.chart_type].append(r)
        for ct in ("line", "bar", "grouped_bar"):
            s = stats(by[ct])
            out.append(f"| {READER_LABEL[reader]} | {ct} | {s['n']} | {s['coverage']:.1%} | {s['wrong']} of {s['flags']} |")

    out += ["\n## 3. Share of planted errors flagged, by size (main rule)\n",
            "| Reader | 2% | 5% | 10% | 20% | 50% |", "|---|---|---|---|---|---|"]
    from chart_claim_verifier.evaluation.metrics import summarize
    for reader in READERS:
        rows, _, _ = rows_of(reader, "gate05")
        if rows is None:
            continue
        cr = summarize(rows)["catch_rate_by_delta"]
        out.append(f"| {READER_LABEL[reader]} | " + " | ".join(f"{cr.get(d, float('nan')):.0%}"
                                                              for d in (0.02, 0.05, 0.1, 0.2, 0.5)) + " |")

    out += ["\n## 4. Matched comparison: margin level chosen on test + dev (wrong flags <= 5%), measured on the four later sets\n",
            "| Reader | Pair rule | Level chosen | test + dev: decided / wrong-flag rate | Later sets: decided | Later sets: wrong flags | Later sets: missed |",
            "|---|---|---|---|---|---|---|"]
    for reader in READERS:
        for rule in ("gate05", "neverpair"):
            levels = {"0.90": f"{rule}_lv90", "0.95": rule, "0.975": f"{rule}_lv975"}
            cand = []
            for lv, setting in levels.items():
                dev_rows, _, _ = rows_of(reader, setting, ["test", "dev"])
                if dev_rows is None:
                    break
                s = stats(dev_rows)
                cand.append((lv, setting, s))
            if len(cand) < 3:
                continue
            ok = [c for c in cand if c[2]["wfr"] <= 0.05] or [min(cand, key=lambda c: c[2]["wfr"])]
            lv, setting, s = max(ok, key=lambda c: c[2]["coverage"])
            later, _, _ = rows_of(reader, setting, ["holdout", "holdout2", "holdout3", "final"])
            t = stats(later)
            out.append(f"| {READER_LABEL[reader]} | {SETTING_LABEL[rule]} | {lv} | {s['coverage']:.1%} / {s['wfr']:.1%} | "
                       f"{t['coverage']:.1%} | {t['wrong']} of {t['flags']} ({t['wfr']:.1%}) | {t['missed']} of {t['n_err']} |")
    Path("results/reader_matrix_extra.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
