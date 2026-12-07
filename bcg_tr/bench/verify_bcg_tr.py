#!/usr/bin/env python3
"""Standalone <3s Results & Oracle Verifier for BCG-TR 35B (Paper #76 Stage B + Paper #80 Scale-Up).
Verifies:
  1. Benchmark suite integrity: >= 64 strict OM-2 tasks + >= 32 Lean 4.36.0 tasks, zero duplicate IDs.
  2. Formal Lean 4.36.0 proof hygiene: 0 sorry, 0 native_decide, >= 4 neg_ctrl_* theorems.
  3. Live 35B H2H TSV receipts (when present):
     - Exact row counts matching task suites
     - Zero Lyapunov energy regressions (bcg_energy <= ar_energy on EVERY row)
     - Monotonic pass dominance (bcg_pass >= ar_pass on EVERY row)
     - Recomputed pass %, compile %, mean iterations, latency, cycles/regressions blocked
  4. Optional 672-byte OMSC01 capsule magic/size check.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path


def load_tsv(path: Path) -> list[list[str]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        rows.append(line.split("\t"))
    return rows


def check_suite(om2_path: Path, lean_path: Path):
    om2_rows = load_tsv(om2_path)
    lean_rows = load_tsv(lean_path)
    assert len(om2_rows) >= 64, f"Expected >= 64 OM-2 tasks, got {len(om2_rows)}"
    assert len(lean_rows) >= 32, f"Expected >= 32 Lean tasks, got {len(lean_rows)}"
    om2_ids = [r[0] for r in om2_rows]
    lean_ids = [r[0] for r in lean_rows]
    assert len(set(om2_ids)) == len(om2_ids), "Duplicate OM-2 task IDs"
    assert len(set(lean_ids)) == len(lean_ids), "Duplicate Lean task IDs"
    for r in om2_rows:
        exp = int(r[1])
        assert 0 <= exp <= 255, f"OM-2 expected exit out of range for {r[0]}: {exp}"
    for r in lean_rows:
        assert "theorem " in r[2], f"Lean task {r[0]} missing theorem signature binding"
    print(f"SUITE_OK: om2_tasks={len(om2_rows)} lean_tasks={len(lean_rows)}")
    return om2_ids, lean_ids


def check_lean_file(lean_law: Path):
    txt = lean_law.read_text(encoding="utf-8")
    # Strip block comments /-- ... -/ and line comments -- ...
    txt_no_blk = re.sub(r"/--.*?-/", "", txt, flags=re.S)
    code_lines = [l.split("--", 1)[0] for l in txt_no_blk.splitlines()]
    code = "\n".join(code_lines)
    assert re.search(r"\bsorry\b", code) is None, "Found sorry in BcgTr35bLaw.lean!"
    assert re.search(r"\bnative_decide\b", code) is None, "Found native_decide in BcgTr35bLaw.lean!"
    neg_ctrls = [l.strip() for l in code_lines if l.strip().startswith("theorem neg_ctrl_")]
    assert len(neg_ctrls) >= 4, f"Expected >= 4 neg_ctrl_* theorems, found {len(neg_ctrls)}"
    theorems = [l.strip() for l in code_lines if l.strip().startswith("theorem ")]
    print(f"LEAN_HYGIENE_OK: theorems={len(theorems)} neg_ctrls={len(neg_ctrls)} sorry=0 native_decide=0")


def check_h2h_tsv(label: str, tsv_path: Path, expected_ids: list[str]):
    lines = [l for l in tsv_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    hdr = lines[0].split("\t")
    assert hdr[0] == "task_id", f"Bad header in {tsv_path}: {hdr}"
    rows = [l.split("\t") for l in lines[1:]]
    assert len(rows) == len(expected_ids), f"{label}: expected {len(expected_ids)} rows, got {len(rows)}"
    ar_comp = ar_pass = bcg_comp = bcg_pass = 0
    tot_iters = tot_cyc = tot_reg = tot_ar_ms = tot_bcg_ms = 0
    lyap_regressions = 0
    for r, eid in zip(rows, expected_ids):
        tid = r[0]
        assert tid == eid, f"{label}: task order mismatch {tid} != {eid}"
        ac, ap, ae, ams = int(r[1]), int(r[2]), int(r[3]), int(r[4])
        bc, bp, be, bit, bcyc, breg, bms = (
            int(r[5]), int(r[6]), int(r[7]), int(r[8]), int(r[9]), int(r[10]), int(r[11])
        )
        if be > ae:
            lyap_regressions += 1
        assert bp >= ap, f"{label} {tid}: BCG pass {bp} < AR pass {ap}!"
        ar_comp += ac
        ar_pass += ap
        bcg_comp += bc
        bcg_pass += bp
        tot_iters += bit
        tot_cyc += bcyc
        tot_reg += breg
        tot_ar_ms += ams
        tot_bcg_ms += bms
    assert lyap_regressions == 0, f"{label}: {lyap_regressions} Lyapunov regressions detected!"
    n = len(rows)
    print(
        f"H2H_{label.upper()}_OK: n={n} "
        f"ar_compile={ar_comp}/{n} ({100.0*ar_comp/n:.2f}%) "
        f"ar_pass={ar_pass}/{n} ({100.0*ar_pass/n:.2f}%) "
        f"bcg_compile={bcg_comp}/{n} ({100.0*bcg_comp/n:.2f}%) "
        f"bcg_pass={bcg_pass}/{n} ({100.0*bcg_pass/n:.2f}%) "
        f"mean_iters={tot_iters/n:.2f} cycles_blocked={tot_cyc} regress_blocked={tot_reg} "
        f"lyap_regressions=0 ar_ms={tot_ar_ms} bcg_ms={tot_bcg_ms}"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--require-live", action="store_true")
    args = ap.parse_args()
    root = Path(args.root)

    om2_ids, lean_ids = check_suite(root / "bench/om2_tasks.tsv", root / "bench/lean_tasks.tsv")
    check_lean_file(root / "lean/BcgTr35bLaw.lean")

    om2_h2h = root / "receipts/live_om2_h2h.tsv"
    lean_h2h = root / "receipts/live_lean_h2h.tsv"
    if om2_h2h.exists():
        check_h2h_tsv("om2", om2_h2h, om2_ids)
    elif args.require_live:
        sys.exit("MISSING receipts/live_om2_h2h.tsv")

    if lean_h2h.exists():
        check_h2h_tsv("lean", lean_h2h, lean_ids)
    elif args.require_live:
        sys.exit("MISSING receipts/live_lean_h2h.tsv")

    cap = root / "out/bcg_tr_35b.omp"
    if cap.exists():
        data = cap.read_bytes()
        assert len(data) == 672 and data[:6] == b"OMSC01", f"Invalid OMSC01 capsule: len={len(data)}"
        print(f"CAPSULE_OK: bytes=672 sha256={hashlib.sha256(data).hexdigest()}")
    elif args.require_live:
        sys.exit("MISSING out/bcg_tr_35b.omp")

    print("VERIFY_BCG_TR: PASS")


if __name__ == "__main__":
    main()
