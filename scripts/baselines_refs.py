"""J3 baselines taken from the proposal's references (docs/proposal/Sherlocks.pdf), on the held-out `final` set.

Like B1-B4, every baseline starts from the same sentence, parsed claim and located figure as the proposed system
(runs/local/fin_final_all_tools), so only the way the verdict is made differs, and all use the same Qwen3-VL-4B.

    B6  DePlot + LLM          [6] Liu et al. (DePlot): the chart is turned into a table by DePlot, and the LLM
                              judges the sentence from that table (text only, one call).
    B6q Qwen table + LLM      the same two-stage recipe with Qwen's own chart-to-table output instead of DePlot.
    B7  Self-ensembling       [5] Berkane et al.: one VLM reads each value K = 4 times at temperature 0.7 (the zoomed
                              crop reader; whole-table samples at T 0.7 ran to the token limit, ~20 h for `final`);
                              the median is the value, the spread between samples the uncertainty, NOT calibrated.
                              Decided with the same fixed-factor rule as B5 (factor 2, chosen on test + dev), so
                              B7 vs B5 isolates "four samples of one model" vs "four different tools".
    B8  CoT self-consistency  [4] Verma & Mishra / [7] Wang et al.: the VLM reasons step by step (read the value,
                              compare, decide) five times at temperature 0.7, and the majority answer is the verdict
                              (always answers, as in [4]).

    python scripts/baselines_refs.py --which b6,b6q,b8      # cheap ones
    python scripts/baselines_refs.py --which b7             # ~1 h on the laptop
Results: runs/local/fin_final_all_tools/B6.jsonl ... and results/baselines_refs.json / .md
"""
from __future__ import annotations

import argparse
import json
import time
from collections import Counter
from pathlib import Path

from chart_claim_verifier.baselines.vlm_baselines import _decidable, _figure_path, _verdict, _with
from chart_claim_verifier.calibration.store import ConstantTable
from chart_claim_verifier.config import load_config
from chart_claim_verifier.evaluation.metrics import join, summarize
from chart_claim_verifier.generator.build import load_truth
from chart_claim_verifier.pipeline import Context, load_traces, run_split, save_traces
from chart_claim_verifier.schemas import Report

RUN = Path("runs/local/fin_final_all_tools")
CFG = "configs/exp/local_real.yaml"
PICK = ("wrong_flag_rate", "coverage", "accuracy_when_decided", "missed_errors", "detection_limit_delta50",
        "catch_rate_by_delta", "n_flagged")

FROM_TABLE = """Here is a data table that was extracted from a chart in a student's lab report, and a sentence from the
same report.

Table (series | x | value):
{table}

Sentence: "{sentence}"

Does the table support the number in the sentence? Allow for normal rounding.
Answer only with JSON: {{"verdict": "SUPPORTED" or "REFUTED"}}"""

COT = """Here is a chart from a student's lab report and a sentence from the same report.

Sentence: "{sentence}"

Check the sentence step by step: 1) find the line or bar the sentence talks about, 2) read its value at the point the
sentence names, 3) compute what the sentence claims (a value, a difference or a relative change), 4) compare,
allowing for normal rounding. Keep the reasoning short. End with one line of JSON:
{{"verdict": "SUPPORTED" or "REFUTED"}}"""


def table_text(tab: dict) -> str:
    rows = [f"{s} | {x} | {v:g}" for s, xs in tab.items() for x, v in xs.items()]
    return "\n".join(rows[:200])


def last_json_verdict(raw: str):
    i = raw.rfind("{")
    return _verdict(raw[i:] if i >= 0 else raw)[0]


def b6(traces, reports, llm, tool) -> list:
    out, no_table = [], 0
    for t in traces:
        if not _decidable(t):
            out.append(t)
            continue
        fig = next(f for f in reports[t.report_id].figures if f.figure_id == t.figure_id)
        try:
            tab = tool.table(fig)
        except Exception:                                   # no table: the two-stage recipe has nothing to judge
            no_table += 1
            out.append(_with(t, "NOT_SURE", f"{tool.name} gave no table"))
            continue
        v = _verdict(llm.generate(FROM_TABLE.format(table=table_text(tab), sentence=t.sentence),
                                  max_new_tokens=30)[0])[0]
        out.append(_with(t, v or "CONSISTENT", f"{tool.name} + LLM" + ("" if v else " (unparseable -> default)")))
    print(f"[{tool.name}] {no_table} claims without a table", flush=True)
    return out


def b8(traces, reports, llm, n=5) -> list:
    out = []
    for t in traces:
        if not _decidable(t):
            out.append(t)
            continue
        img = _figure_path(reports[t.report_id], t.figure_id)
        votes = [last_json_verdict(r) for r in llm.generate(COT.format(sentence=t.sentence), [img], temperature=0.7,
                                                            max_new_tokens=220, n=n)]
        top = Counter(v for v in votes if v).most_common(1)
        out.append(_with(t, top[0][0] if top else "CONSISTENT", f"B8 votes={dict(Counter(votes))}"))
    return out


def b7(k: int = 4, reader: str = "vlm_crop") -> tuple[list, list, dict]:
    names = [f"{reader}@s{i}" for i in range(1, k + 1)]
    cfg = load_config(CFG, tools={"enabled": names}, agent={"fixed_order": names, "policy": "all_tools"},
                      decision={"batch_check": False}, paths={"runs_dir": "runs/local"})
    ctx = Context(cfg)
    ids = json.loads((RUN / "truths.json").read_text())
    raw, final, truths, stats = run_split(ctx, "final", ConstantTable(2.0, 1.0), "all_tools", reports=ids)
    return final, truths, stats


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--which", default="b6,b6q,b8")
    a = ap.parse_args()
    cfg = load_config(CFG)
    ctx = Context(cfg)
    off = Context(cfg, offline=True)
    traces = load_traces(RUN / "traces_raw.jsonl")
    ids = json.loads((RUN / "truths.json").read_text())
    truths = [load_truth(Path(cfg["paths"]["data_dir"]) / r.rsplit("_", 1)[0] / r) for r in ids]
    reports = {r: Report.model_validate_json((ctx.work / r.rsplit("_", 1)[0] / r / "report.json").read_text())
               for r in ids}
    path = Path("results/baselines_refs.json")
    res = json.loads(path.read_text()) if path.exists() else {}
    which = a.which.split(",")
    for key, fn, fname in (("b6", lambda: b6(traces, reports, ctx.llm, off.tools(["deplot"])["deplot"]), "B6"),
                           ("b6q", lambda: b6(traces, reports, ctx.llm, off.tools(["vlm_table"])["vlm_table"]), "B6q"),
                           ("b8", lambda: b8(traces, reports, ctx.llm), "B8")):
        if key not in which:
            continue
        t0 = time.perf_counter()
        out = fn()
        secs = time.perf_counter() - t0
        save_traces(RUN / f"{fname}.jsonl", out)
        res[fname] = {k: summarize(join(out, truths))[k] for k in PICK}
        res[fname]["model_minutes"] = round(secs / 60, 1)
        print(fname, json.dumps(res[fname], default=str), flush=True)
        path.write_text(json.dumps(res, indent=1, default=str))
    if "b7" in which:
        t0 = time.perf_counter()
        out, tr, stats = b7()
        secs = time.perf_counter() - t0
        save_traces(RUN / "B7.jsonl", out)
        res["B7"] = {k: summarize(join(out, tr))[k] for k in PICK}
        res["B7"].update({"model_minutes": round(secs / 60, 1), "calls_by_tool": stats["calls_by_tool"]})
        print("B7", json.dumps(res["B7"], default=str), flush=True)
        path.write_text(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
