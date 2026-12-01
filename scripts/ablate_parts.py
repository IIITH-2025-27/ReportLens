"""J2 part ablations: the frozen method (configs/exp/local_real.yaml, P3, four tools) with one part switched off.
Replayed from the reading cache on the six evaluation sets (no model call; a reading that was never taken is
counted as an offline miss and the claim then has one reading fewer).

    python scripts/ablate_parts.py all          # every variant
    python scripts/ablate_parts.py table        # pooled results -> results/ablate_parts.md

Variants (what is removed):
    full                the frozen method, replayed (must match the headline numbers)
    retrieval_nearest   no figure retrieval: the figure printed nearest to the sentence
    retrieval_oracle    perfect retrieval: the true figure (an upper bound, not a usable system)
    one_pair            no "measure again": at most two tool calls per claim (max_tool_calls 2)
    no_pair_gate        the planner may pair tools that are often wrong together (max_wrong_agree 1.0)
    no_accept_cap       accept even when the margin is wider than 3% of the axis (max_accept_margin 1.0)
    three_readings      every verdict needs three readings instead of two (min_readings 3)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from chart_claim_verifier.config import load_config
from chart_claim_verifier.evaluation.metrics import join, summarize
from chart_claim_verifier.pipeline import Context, load_table, run_split, save_traces

sys.path.insert(0, str(Path(__file__).parent))
from ablate_tools import SPLITS, pooled  # noqa: E402

RUN_DIR = "runs/ablate_parts"
VARIANTS = {
    "full": ({}, "ours"),
    "retrieval_nearest": ({}, "nearest"),
    "retrieval_oracle": ({}, "oracle"),
    "one_pair": ({"decision": {"max_tool_calls": 2}}, "ours"),
    "no_pair_gate": ({"agent": {"informed": {"max_wrong_agree": 1.0}}}, "ours"),
    "no_accept_cap": ({"decision": {"max_accept_margin": 1.0}}, "ours"),
    "three_readings": ({"decision": {"min_readings": 3}}, "ours"),
}
LABEL = {
    "full": "Proposed system (P3, four tools)",
    "retrieval_nearest": "No retrieval: nearest figure",
    "retrieval_oracle": "Perfect retrieval (true figure, upper bound)",
    "one_pair": "No re-measuring: at most 2 tool calls",
    "no_pair_gate": "No pair gate in the planner",
    "no_accept_cap": "No cap on the accept margin",
    "three_readings": "Three readings per verdict instead of two",
}


def run_variant(name: str) -> None:
    over, retrieval = VARIANTS[name]
    cfg = load_config("configs/exp/local_real.yaml", paths={"runs_dir": RUN_DIR}, **over)
    ctx = Context(cfg, offline=True)
    table = load_table(ctx)
    for split in SPLITS:
        out = Path(RUN_DIR) / name / f"{split}_informed"
        if (out / "metrics.json").exists():
            continue
        raw, final, truths, stats = run_split(ctx, split, table, "informed", retrieval=retrieval)
        save_traces(out / "traces_raw.jsonl", raw)
        save_traces(out / "traces.jsonl", final)
        (out / "truths.json").write_text(json.dumps([t["report_id"] for t in truths]))
        m = {"rule_plus_batch_check": summarize(join(final, truths)), "split": split, "variant": name,
             "calls_by_tool": stats["calls_by_tool"], "offline_misses": stats["offline_misses"]}
        (out / "metrics.json").write_text(json.dumps(m, indent=1, default=str))
        print(f"[{name}] {split}: coverage {m['rule_plus_batch_check']['coverage']:.3f} wrong flags "
              f"{m['rule_plus_batch_check']['wrong_flag_rate']:.3f} misses {stats['offline_misses']}", flush=True)


def table() -> None:
    import ablate_tools
    ablate_tools.RUN_DIR = RUN_DIR
    prof = json.loads(Path("calibration_tables/local/ocr_pixel_deplot_vlm_table_vlm_crop.profile.json").read_text())
    cost = {"ocr_pixel": prof["cost"]["ocr_pixel"]["seconds_per_figure"],
            "deplot": prof["cost"]["deplot"]["seconds_per_figure"],
            "vlm_table": prof["cost"]["vlm_table"]["seconds_per_figure"],
            "vlm_crop": prof["cost"]["vlm_crop"]["seconds_per_read"]}
    lines = ["| Variant | Coverage | Wrong flags | Flags | Missed errors | Right when decided | Model min / 200 | Offline misses |",
             "|---|---|---|---|---|---|---|---|"]
    res = {}
    for name in VARIANTS:
        p = ablate_tools.pooled(name, "informed", cost)
        if p is None:
            continue
        res[name] = p
        lines.append(f"| {LABEL[name]} | {p['coverage']:.1%} [{p['cov_ci'][0]:.1%}, {p['cov_ci'][1]:.1%}] | "
                     f"{p['wrong_flags']:.1%} [{p['wf_ci'][0]:.1%}, {p['wf_ci'][1]:.1%}] | {p['n_flagged']} | "
                     f"{p['missed']:.1%} | {p['accuracy']:.1%} | {p['minutes_per_200']:.1f} | {p['misses']} |")
    Path("results/ablate_parts.json").write_text(json.dumps(res, indent=1, default=str))
    Path("results/ablate_parts.md").write_text("# J2 part ablations (six sets pooled, 1,205 claims)\n\n" + "\n".join(lines) + "\n")
    print("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "all", "table"])
    ap.add_argument("--variant", default=None)
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    if a.cmd == "run":
        run_variant(a.variant)
    elif a.cmd == "table":
        table()
    else:
        jobs, procs = list(VARIANTS), []
        while jobs or procs:
            while jobs and len(procs) < a.jobs:
                procs.append(subprocess.Popen([sys.executable, __file__, "run", "--variant", jobs.pop(0)]))
            procs[0].wait()
            procs = [p for p in procs if p.poll() is None]
        table()


if __name__ == "__main__":
    main()
