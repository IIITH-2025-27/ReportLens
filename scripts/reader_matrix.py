"""K: every chart reader (base and the fine-tuned adapters) under the same checker settings, on the six evaluation sets.

    python scripts/reader_matrix.py run --reader B --setting gate05 [--live]   # one cell, six sets
    python scripts/reader_matrix.py table                                    # pooled table -> results/reader_matrix.md

Readers (only `vlm_table` changes; every other tool, the parser and the legend reader keep the base model):
    base  Qwen3-VL-4B, no adapter                         calibration_tables/local
    v1    first LoRA, 918 charts (C4)                     calibration_tables/local_lora
    avg   average of the seven parallel adapters (C9)     calibration_tables/local_lora2
    B     longer training, restarted (C9, final adapter)  calibration_tables/local_loraB
Each reader has its own calibration table and tool profile, fitted on the same calibration charts with that reader.

Settings (written before any result; nothing is chosen on these runs):
    gate05     main planner rule: a pair that agrees on a wrong value > 5% of the time is no cross-check (v3 default)
    gate03     stricter: > 3%
    neverpair  the two Qwen tools are never each other's cross-check (E9 / C11)
    gate05_lv90, gate05_lv975, neverpair_lv90, neverpair_lv975: the same with the flag margin at the 90th / 97.5th
               percentile instead of the 95th (a trade-off curve, not a candidate setting)
Base config: configs/exp/v3.yaml (the current main system). Replays use the reading cache; with --live a missing reading
is taken with the model (only needed for readers whose readings were not all taken before).
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

from chart_claim_verifier.config import load_config
from chart_claim_verifier.evaluation.metrics import join, summarize
from chart_claim_verifier.generator.build import load_truth
from chart_claim_verifier.pipeline import Context, load_table, load_traces, run_split, save_traces

SPLITS = ["test", "dev", "holdout", "holdout2", "holdout3", "final"]
RUN_DIR = Path("runs/reader_matrix")
READERS = {
    "base": (None, "calibration_tables/local"),
    "v1": ("checkpoints/lora_chart2table", "calibration_tables/local_lora"),
    "avg": ("checkpoints/lora_chart2table_v2", "calibration_tables/local_lora2"),
    "B": ("checkpoints/lora_chart2table_B", "calibration_tables/local_loraB"),
}
READER_LABEL = {"base": "Base Qwen3-VL-4B", "v1": "LoRA v1 (918 charts)", "avg": "LoRA v2, average of 7",
                "B": "LoRA v2, longer training B (final)"}
SETTINGS = {
    "gate05": {},
    "gate03": {"agent": {"informed": {"max_wrong_agree": 0.03}}},
    "neverpair": {"agent": {"informed": {"never_pair": [["vlm_table", "vlm_crop"]]}}},
    "gate05_lv90": {"decision": {"level_flag": 0.90}},
    "gate05_lv975": {"decision": {"level_flag": 0.975}},
    "neverpair_lv90": {"agent": {"informed": {"never_pair": [["vlm_table", "vlm_crop"]]}}, "decision": {"level_flag": 0.90}},
    "neverpair_lv975": {"agent": {"informed": {"never_pair": [["vlm_table", "vlm_crop"]]}}, "decision": {"level_flag": 0.975}},
}
SETTING_LABEL = {"gate05": "main rule (5% pair gate)", "gate03": "stricter pair gate (3%)",
                 "neverpair": "Qwen tools never paired", "gate05_lv90": "main rule, flag margin 90th pct",
                 "gate05_lv975": "main rule, flag margin 97.5th pct", "neverpair_lv90": "never paired, 90th pct",
                 "neverpair_lv975": "never paired, 97.5th pct"}


def config(reader: str, setting: str) -> dict:
    adapter, cal = READERS[reader]
    over = {"paths": {"calibration_dir": cal, "runs_dir": str(RUN_DIR)}, "models": {"lora_adapter": adapter}}
    for k, v in SETTINGS[setting].items():
        over.setdefault(k, {}).update(v)
    return load_config("configs/exp/v3.yaml", **over)


def run_cell(reader: str, setting: str, live: bool) -> None:
    cfg = config(reader, setting)
    ctx = Context(cfg, offline=not live)
    table = load_table(ctx)
    for split in SPLITS:
        out = RUN_DIR / f"{reader}__{setting}" / split
        if (out / "metrics.json").exists():
            continue
        raw, final, truths, stats = run_split(ctx, split, table, "informed")
        save_traces(out / "traces_raw.jsonl", raw)
        save_traces(out / "traces.jsonl", final)
        (out / "truths.json").write_text(json.dumps([t["report_id"] for t in truths]))
        m = {"summary": summarize(join(final, truths)), "split": split, "reader": reader, "setting": setting,
             "calls_by_tool": stats["calls_by_tool"], "offline_misses": stats["offline_misses"]}
        (out / "metrics.json").write_text(json.dumps(m, indent=1, default=str))
        s = m["summary"]
        print(f"[{reader} {setting}] {split}: coverage {s['coverage']:.3f} wrong flags {s['wrong_flag_rate']:.3f} "
              f"misses {stats['offline_misses']}", flush=True)


def rows_of(reader: str, setting: str, splits=SPLITS):
    rows, calls, misses = [], defaultdict(int), 0
    for split in splits:
        d = RUN_DIR / f"{reader}__{setting}" / split
        if not (d / "metrics.json").exists():
            return None, None, None
        ids = json.loads((d / "truths.json").read_text())
        truths = [load_truth(Path("data/local/generated") / r.rsplit("_", 1)[0] / r) for r in ids]
        rows += join(load_traces(d / "traces.jsonl"), truths)
        m = json.loads((d / "metrics.json").read_text())
        misses += m["offline_misses"]
        for t, n in m["calls_by_tool"].items():
            calls[t] += n
    return rows, calls, misses


def stats(rows) -> dict:
    flags = [r for r in rows if r.verdict == "MISMATCH"]
    claims = [r for r in rows if r.gold in ("correct", "error", "no_figure")]
    errs = [r for r in rows if r.gold == "error"]
    s = summarize(rows)
    return {"coverage": s["coverage"], "flags": len(flags), "wrong": sum(r.gold == "correct" for r in flags),
            "wfr": s["wrong_flag_rate"], "missed": sum(r.verdict == "CONSISTENT" for r in errs), "n_err": len(errs),
            "right": s["accuracy_when_decided"], "n": len(claims),
            "catch2": s["catch_rate_by_delta"].get(0.02), "handoff": s["handoff_rate"]}


def paired(rows_a, rows_b, n=2000, seed=0) -> dict:
    """Paired bootstrap over whole reports: 95% interval of (b - a) for coverage, wrong flags, missed errors."""
    by_a, by_b = defaultdict(list), defaultdict(list)
    for r in rows_a:
        by_a[r.report_id].append(r)
    for r in rows_b:
        by_b[r.report_id].append(r)
    ids, rng = sorted(by_a), random.Random(seed)
    d = defaultdict(list)
    for _ in range(n):
        pick = [rng.choice(ids) for _ in ids]
        a = stats([r for i in pick for r in by_a[i]])
        b = stats([r for i in pick for r in by_b[i]])
        d["coverage"].append(b["coverage"] - a["coverage"])
        d["wrong"].append(b["wrong"] - a["wrong"])
        d["missed"].append(b["missed"] - a["missed"])
    ci = lambda v: (sorted(v)[int(0.025 * n)], sorted(v)[int(0.975 * n) - 1])
    return {k: ci(v) for k, v in d.items()}


def cost_per_200(calls: dict, n: int) -> float:
    prof = json.loads(Path("calibration_tables/local/ocr_pixel_deplot_vlm_table_vlm_crop.profile.json").read_text())["cost"]
    c = {"ocr_pixel": prof["ocr_pixel"]["seconds_per_figure"], "deplot": prof["deplot"]["seconds_per_figure"],
         "vlm_table": prof["vlm_table"]["seconds_per_figure"], "vlm_crop": prof["vlm_crop"]["seconds_per_read"]}
    return sum(k * c.get(t, 0) for t, k in calls.items()) / 60 / n * 200


def table() -> None:
    base_rows, _, _ = rows_of("base", "gate05")
    out, res = [], {}
    head = ("| Reader | Checker setting | Decided | Wrong flags | Wrong-flag rate | Missed errors | Right when decided | "
            "Caught 2% errors | Model min / 200 | vs base, main rule: decided / wrong flags / missed (95% CI) |")
    out += [head, "|" + "---|" * 10]
    for setting in SETTINGS:
        for reader in READERS:
            rows, calls, misses = rows_of(reader, setting)
            if rows is None:
                continue
            s = stats(rows)
            fin, _, _ = rows_of(reader, setting, ["final"])
            sf = stats(fin)
            p = paired(base_rows, rows) if not (reader == "base" and setting == "gate05") else None
            cmp = "reference" if p is None else (
                f"{p['coverage'][0]:+.1%}..{p['coverage'][1]:+.1%} / {p['wrong'][0]:+d}..{p['wrong'][1]:+d} / "
                f"{p['missed'][0]:+d}..{p['missed'][1]:+d}")
            res[f"{reader}|{setting}"] = {"six_sets": s, "final": sf, "misses": misses, "paired_vs_base": p}
            out.append(f"| {READER_LABEL[reader]} | {SETTING_LABEL[setting]} | {s['coverage']:.1%} | {s['wrong']} of "
                       f"{s['flags']} | {s['wfr']:.1%} | {s['missed']} of {s['n_err']} | {s['right']:.1%} | "
                       f"{(s['catch2'] or 0):.0%} | {cost_per_200(calls, s['n']):.1f} | {cmp} |")
    Path("results/reader_matrix.json").write_text(json.dumps(res, indent=1, default=str))
    Path("results/reader_matrix.md").write_text("# K reader x setting matrix (six sets pooled, 1,205 claims)\n\n" +
                                                "\n".join(out) + "\n")
    print("\n".join(out))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "table"])
    ap.add_argument("--reader")
    ap.add_argument("--setting", default="gate05")
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args()
    if a.cmd == "run":
        run_cell(a.reader, a.setting, a.live)
    else:
        table()


if __name__ == "__main__":
    main()
