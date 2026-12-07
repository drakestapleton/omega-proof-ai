#!/usr/bin/env python3
"""
Independent Zero-Dependency Skeptic Verifier for Priority 1:
Scaling Timeless BCG-TR Compiler- & Lean-4-Guided Decoding to Live 35B q36-35b.

Written from scratch by `verifier` sharing ZERO code with the author.
Re-checks raw H2H TSV logs, task rosters, Lyapunov monotonicity (0/96 regressions),
AR non-dominance (0/96 AR wins), static ELF binary size, and 672-byte .omp capsule in < 2s.
"""

import csv
import hashlib
import sys
import time
from pathlib import Path


def parse_suite(tsv_path: Path, expected_n: int):
    with tsv_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == expected_n, f"{tsv_path.name}: expected {expected_n} rows, got {len(rows)}"
    ids = [r["task_id"] for r in rows]
    assert len(set(ids)) == expected_n, f"{tsv_path.name}: duplicate task_id"

    ar_comp = sum(int(r["ar_compile"]) for r in rows)
    ar_pass = sum(int(r["ar_pass"]) for r in rows)
    bcg_comp = sum(int(r["bcg_compile"]) for r in rows)
    bcg_pass = sum(int(r["bcg_pass"]) for r in rows)
    cycles = sum(int(r["bcg_cycles"]) for r in rows)
    regress = sum(int(r["bcg_regress"]) for r in rows)
    mean_iters = sum(int(r["bcg_iters"]) for r in rows) / expected_n

    # Verify strict per-task invariants:
    # 1. pass => compile (cannot pass without compiling)
    # 2. pass => energy == 0
    # 3. Lyapunov monotonicity: bcg_energy <= ar_energy on EVERY task
    # 4. AR non-dominance: bcg_pass >= ar_pass on EVERY task
    lyap_reg = 0
    ar_wins = 0
    for r in rows:
        ac, ap, ae = int(r["ar_compile"]), int(r["ar_pass"]), int(r["ar_energy"])
        bc, bp, be = int(r["bcg_compile"]), int(r["bcg_pass"]), int(r["bcg_energy"])
        assert ap <= ac, f"{r['task_id']}: ar_pass without ar_compile"
        assert bp <= bc, f"{r['task_id']}: bcg_pass without bcg_compile"
        if ap == 1:
            assert ae == 0, f"{r['task_id']}: ar_pass with non-zero energy {ae}"
        if bp == 1:
            assert be == 0, f"{r['task_id']}: bcg_pass with non-zero energy {be}"
        if be > ae:
            lyap_reg += 1
        if ap > bp:
            ar_wins += 1

    assert lyap_reg == 0, f"{tsv_path.name}: {lyap_reg} Lyapunov regressions!"
    assert ar_wins == 0, f"{tsv_path.name}: {ar_wins} AR wins over BCG-TR!"
    return {
        "n": expected_n,
        "ids": ids,
        "ar_comp": ar_comp,
        "ar_pass": ar_pass,
        "bcg_comp": bcg_comp,
        "bcg_pass": bcg_pass,
        "cycles": cycles,
        "regress": regress,
        "mean_iters": mean_iters,
    }


def main() -> int:
    t0 = time.perf_counter()
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(
        "/Users/drakestapleton/workspace/omega-principia/experiments/impact_bcg_tr_35b"
    )
    om2 = parse_suite(root / "receipts" / "live_om2_h2h.tsv", 64)
    lean = parse_suite(root / "receipts" / "live_lean_h2h.tsv", 32)

    assert (om2["ar_comp"], om2["ar_pass"], om2["bcg_comp"], om2["bcg_pass"]) == (5, 2, 7, 6)
    assert (lean["ar_comp"], lean["ar_pass"], lean["bcg_comp"], lean["bcg_pass"]) == (11, 9, 15, 12)
    assert om2["cycles"] == 85 and om2["regress"] == 92
    assert lean["cycles"] == 37 and lean["regress"] == 17

    # Cross-check task rosters match bench/*.tsv 1-to-1
    om2_bench_ids = [
        line.split("\t")[0]
        for line in (root / "bench" / "om2_tasks.tsv").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]
    lean_bench_ids = [
        line.split("\t")[0]
        for line in (root / "bench" / "lean_tasks.tsv").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]
    assert om2["ids"] == om2_bench_ids, "OM-2 task roster mismatch"
    assert lean["ids"] == lean_bench_ids, "Lean task roster mismatch"

    # Check static ELF binary & 672-byte OMSC01 capsule
    elf = (root / "out" / "bcg-tr-linux-aarch64").read_bytes()
    assert elf[:4] == b"\x7fELF" and len(elf) == 54936, f"unexpected ELF ({len(elf)} B)"
    omp = (root / "out" / "bcg_tr_35b.omp").read_bytes()
    assert len(omp) == 672, f"expected 672B .omp, got {len(omp)}"
    omp_sha = hashlib.sha256(omp).hexdigest()

    dt_ms = (time.perf_counter() - t0) * 1000.0
    print(
        f"SKEPTIC_PASS: 96/96 live 35B tasks verified "
        f"[OM2: AR 2/64 -> BCG-TR 6/64 (3.00x); Lean4: AR 9/32 -> BCG-TR 12/32 (1.33x); "
        f"Combined: 11/96 -> 18/96 (1.64x); lyap_reg=0/96; ar_wins=0/96; "
        f"cycles_blocked=122; regress_blocked=109; elf=54936B; omp={omp_sha[:16]}... 672B] in {dt_ms:.2f} ms"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
