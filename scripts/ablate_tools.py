"""J1 tool ablation: the frozen method (configs/exp/local_real.yaml) with only some of the four tools.

For every subset of {ocr_pixel, deplot, vlm_table, vlm_crop} the margins are re-fitted on the same calibration charts
with only those tools, and the six evaluation sets are replayed from the reading cache (no model is called):

    python scripts/ablate_tools.py run  --subset ocr_pixel,deplot          # one subset, all six sets
    python scripts/ablate_tools.py all  --jobs 3                          # every subset of 1-4 tools
    python scripts/ablate_tools.py table                                  # pooled results -> results/ablate_tools.md

Two and more tools use the main policy (P3, informed planner) and also P0 (read every tool of the subset).
One tool cannot pass the main rule (every verdict needs two readings), so single tools are run twice:
as is (everything goes to the TA) and with the rule relaxed to one reading (min_readings 1, margins fitted for one
reading), to show what a single reader would do without a cross-check.
Calibration files go to calibration_tables/ablate_tools and runs to runs/ablate_tools: the frozen tables are untouched.
"""
from __future__ import annotations

import argparse
import itertools
import json
import subprocess
import sys
from pathlib import Path

from chart_claim_verifier.config import load_config
from chart_claim_verifier.evaluation.metrics import bootstrap, coverage, join, summarize, wrong_flag_rate
from chart_claim_verifier.generator.build import load_truth
from chart_claim_verifier.pipeline import Context, calibrate, load_table, load_traces, run_split, save_traces

TOOLS = ["ocr_pixel", "deplot", "vlm_table", "vlm_crop"]
SPLITS = ["test", "dev", "holdout", "holdout2", "holdout3", "final"]
CAL_DIR, RUN_DIR = "calibration_tables/ablate_tools", "runs/ablate_tools"


def config(sub: list[str], one_reading: bool = False) -> dict:
    over = {"tools": {"enabled": list(sub)}, "agent": {"fixed_order": list(sub)},
            "paths": {"calibration_dir": CAL_DIR, "runs_dir": RUN_DIR}}
    if one_reading:
        over["decision"] = {"min_readings": 1}
        over["calibration"] = {"min_k": 1}
    return load_config("configs/exp/local_real.yaml", **over)


def tag(sub: list[str], one_reading: bool = False) -> str:
    return "+".join(sub) + ("@1" if one_reading else "")


def run_subset(sub: list[str], one_reading: bool = False) -> None:
    cfg = config(sub, one_reading)
    Path(CAL_DIR).mkdir(parents=True, exist_ok=True)
    ctx = Context(cfg, offline=True)
    name = "_".join(sub) + ("_one" if one_reading else "")
    if not (Path(CAL_DIR) / f"{name}.json").exists():
        _, extras = calibrate(ctx, name=name)
        misses = sum("offline_miss" in e.get("_fail", {}).values() for e in json.loads(
            (Path(CAL_DIR) / f"{name}.errors.json").read_text()))
        print(f"[{tag(sub, one_reading)}] calibrated, {extras['n_points']} points, {misses} offline misses", flush=True)
    table = load_table(ctx, name)
    import chart_claim_verifier.pipeline as pl
    pl_load_profile = pl.load_profile
    pl.load_profile = lambda c, n=None: pl_load_profile(c, name)          # the profile of this subset's own file
    policies = ["all_tools"] if len(sub) == 1 else ["informed", "all_tools"]
    for pol in policies:
        for split in SPLITS:
            out = Path(RUN_DIR) / tag(sub, one_reading) / f"{split}_{pol}"
            if (out / "metrics.json").exists():
                continue
            raw, final, truths, stats = run_split(ctx, split, table, pol)
            save_traces(out / "traces_raw.jsonl", raw)
            save_traces(out / "traces.jsonl", final)
            (out / "truths.json").write_text(json.dumps([t["report_id"] for t in truths]))
            m = {"rule_plus_batch_check": summarize(join(final, truths)), "split": split, "policy": pol,
                 "tools": sub, "one_reading": one_reading,
                 "calls_by_tool": stats["calls_by_tool"], "offline_misses": stats["offline_misses"]}
            (out / "metrics.json").write_text(json.dumps(m, indent=1, default=str))
            print(f"[{tag(sub, one_reading)}] {split} {pol}: coverage {m['rule_plus_batch_check']['coverage']:.3f} "
                  f"wrong flags {m['rule_plus_batch_check']['wrong_flag_rate']:.3f} misses {stats['offline_misses']}",
                  flush=True)


def all_jobs() -> list[tuple[list[str], bool]]:
    jobs = []
    for k in (4, 3, 2, 1):
        for sub in itertools.combinations(TOOLS, k):
            jobs.append((list(sub), False))
            if k == 1:
                jobs.append((list(sub), True))
    return jobs


def pooled(run_tag: str, pol: str, cost: dict) -> dict | None:
    rows, calls, misses = [], {}, 0
    for split in SPLITS:
        d = Path(RUN_DIR) / run_tag / f"{split}_{pol}"
        if not (d / "metrics.json").exists():
            return None
        ids = json.loads((d / "truths.json").read_text())
        truths = [load_truth(Path("data/local/generated") / r.rsplit("_", 1)[0] / r) for r in ids]
        rows += join(load_traces(d / "traces.jsonl"), truths)
        m = json.loads((d / "metrics.json").read_text())
        misses += m["offline_misses"]
        for t, n in m["calls_by_tool"].items():
            calls[t] = calls.get(t, 0) + n
    s = summarize(rows)
    lo, hi = bootstrap(rows, wrong_flag_rate)
    clo, chi = bootstrap(rows, coverage)
    # model time: calls x measured seconds per call (per figure for the table tools, per value for the crop tool)
    secs = sum(n * cost.get(t, 0) for t, n in calls.items())
    return {"coverage": s["coverage"], "cov_ci": (clo, chi), "wrong_flags": s["wrong_flag_rate"], "wf_ci": (lo, hi),
            "n_flagged": s["n_flagged"], "missed": s["missed_errors"], "accuracy": s["accuracy_when_decided"],
            "minutes_per_200": secs / 60 / len(rows) * 200 if rows else 0, "calls": calls, "misses": misses,
            "n": len(rows)}


def table() -> None:
    prof = json.loads(Path("calibration_tables/local/ocr_pixel_deplot_vlm_table_vlm_crop.profile.json").read_text())
    cost = {"ocr_pixel": prof["cost"]["ocr_pixel"]["seconds_per_figure"],
            "deplot": prof["cost"]["deplot"]["seconds_per_figure"],
            "vlm_table": prof["cost"]["vlm_table"]["seconds_per_figure"],
            "vlm_crop": prof["cost"]["vlm_crop"]["seconds_per_read"]}
    short = {"ocr_pixel": "OCR", "deplot": "DePlot", "vlm_table": "Q-table", "vlm_crop": "Q-crop"}
    lines = ["| Tools | Policy | Coverage | Wrong flags | Flags | Missed errors | Right when decided | Model min / 200 claims |",
             "|---|---|---|---|---|---|---|---|"]
    res = {}
    for sub, one in all_jobs():
        for pol in (["all_tools"] if len(sub) == 1 else ["informed", "all_tools"]):
            p = pooled(tag(sub, one), pol, cost)
            if p is None:
                continue
            res[f"{tag(sub, one)}|{pol}"] = p
            name = " + ".join(short[t] for t in sub) + (" (one reading allowed)" if one else "")
            lines.append(f"| {name} | {'P3' if pol == 'informed' else 'P0'} | {p['coverage']:.1%} "
                         f"[{p['cov_ci'][0]:.1%}, {p['cov_ci'][1]:.1%}] | {p['wrong_flags']:.1%} "
                         f"[{p['wf_ci'][0]:.1%}, {p['wf_ci'][1]:.1%}] | {p['n_flagged']} | {p['missed']:.1%} | "
                         f"{p['accuracy']:.1%} | {p['minutes_per_200']:.1f} |")
    Path("results/ablate_tools.json").write_text(json.dumps(res, indent=1, default=str))
    Path("results/ablate_tools.md").write_text("# J1 tool ablation (six sets pooled, 1,205 claims)\n\n" + "\n".join(lines) + "\n")
    print("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "all", "table"])
    ap.add_argument("--subset", default=None)
    ap.add_argument("--one-reading", action="store_true")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    if a.cmd == "run":
        run_subset(a.subset.split(","), a.one_reading)
    elif a.cmd == "table":
        table()
    else:
        procs, jobs = [], all_jobs()
        while jobs or procs:
            while jobs and len(procs) < a.jobs:
                sub, one = jobs.pop(0)
                cmd = [sys.executable, __file__, "run", "--subset", ",".join(sub)] + (["--one-reading"] if one else [])
                procs.append(subprocess.Popen(cmd))
            procs[0].wait()
            procs = [p for p in procs if p.poll() is None]
        table()


if __name__ == "__main__":
    main()
