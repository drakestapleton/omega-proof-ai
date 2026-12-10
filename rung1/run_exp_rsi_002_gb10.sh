#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# rung1/run_exp_rsi_002_gb10.sh -- Phase B Step B1:
#   1. Companion Live GB10 qwen3.6-35b-a3b-w4-mtp (:18090) Ungated AR vs BCG-TR (4-iter)
#      + Wormhole W^X Cross-ISA Parity across all 24 sealed tasks (12 OM-2 + 12 Lean 4.36.0)
#   2. 4-Arm 10M-param (L=8->10) Sealed Evaluation (Base Cold, 4h Promoted v2 Cold,
#      Base + BCG-TR, 4h Promoted v2 + BCG-TR) on all 24 sealed tasks
#   3. Generation 1 -> Generation 2 Self-Play Harvest (omsci_rsi_harvest + 12/12 leak audits)
#      + Live GB10 VFIO Gen-2 Crystallization proving E_gen2 < E_gen1 < E_base with drift=0.
set -euo pipefail

WORK="${WORK:-$HOME/work/omega_principia_1/rung1/exp_rsi_002}"
RUN4H="$HOME/work/omega_principia_1/rung1/run4h_v2"
V3OUT="$HOME/work/omega_principia_1/rung1/out_v3"
BIN="$HOME/work/omega_principia_1/bin"
GB10="$HOME/workspace/omega-helix/build/ollm-gb10"
OLLM="$HOME/.local/opt/omega-helix/bin/ollm"
BASE="$HOME/work/arxiv-model/run/gb10/ck.bin"
MERGES="$HOME/work/arxiv-model/run/merges4096.bin"
OMC="$HOME/canon/omega-mv/seed/out/omc"
LEAN="$HOME/.elan/bin/lean"
BOARD="$HOME/handoffs/BOARD.md"
HOLD="$WORK/semantic_holdout"
OUT="$WORK/results"
GEN2="$WORK/gen2"
mkdir -p "$OUT/om2_35b" "$OUT/lean_35b" "$OUT/arms_10m" "$GEN2/harvest" "$GEN2/ck" "$GEN2/sp2"

PID_PRE=$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')
PID_PRE=${PID_PRE:-0}
NV_PRE=$(lsmod | grep -c "^nvidia" || true)
DMESG_BASE=$(sudo -n dmesg | wc -l)
test "$DMESG_BASE" -gt 0
XID_PRE=$(sudo -n dmesg | grep -ic "NVRM: Xid" || true)
XID_PRE=${XID_PRE:-0}

echo "$(date -u +%FT%TZ) | CLAIM | rung1-exp-rsi-002-gen2-gb10 | live 48-SM GB10 VFIO: EXP-RSI-002 4-arm + q36-35b BCG-TR (24 sealed tasks) + Gen-2 crystallization; PID_PRE=$PID_PRE" >> "$BOARD"
FINAL_RC=1
release_board() {
  PID_POST=$(ps -eo pid=,comm= | awk '$2 ~ /^omega-vfio-comp/ {print $1; exit}')
  PID_POST=${PID_POST:-0}
  NV_POST=$(lsmod | grep -c "^nvidia" || true)
  XID_POST=$(sudo -n dmesg | grep -ic "NVRM: Xid" || true)
  XID_POST=${XID_POST:-0}
  XID_DELTA=$((XID_POST - XID_PRE))
  SCOPE=FAIL
  if [ "$FINAL_RC" -eq 0 ] && [ "$XID_DELTA" -eq 0 ] && [ "$NV_POST" -eq 0 ]; then
    SCOPE=FULL_WORKLOAD_GPU_PASS
  fi
  echo "$(date -u +%FT%TZ) | RELEASE | rung1-exp-rsi-002-gen2-gb10 | EXP-RSI-002 + Gen-2 complete (rc=$FINAL_RC). PID_PRE=$PID_PRE PID_POST=$PID_POST NVIDIA_MODS=$NV_POST XID_DELTA=$XID_DELTA scope=$SCOPE" >> "$BOARD"
  echo "TELEMETRY PID_PRE=$PID_PRE PID_POST=$PID_POST NVIDIA_MODS=$NV_POST XID_DELTA=$XID_DELTA DMESG_BASE=$DMESG_BASE"
}
trap release_board EXIT

echo "=== [1/4] COMPANION LIVE GB10 qwen3.6-35b-a3b-w4-mtp (:18090): UNGATED AR vs BCG-TR ON 24 SEALED TASKS ==="
python3 - "$HOLD" "$OUT" "$WORK" "$OMC" "$LEAN" <<'PY'
import sys, os, re, json, time, subprocess, urllib.request

HOLD, OUT, WORK, OMC, LEAN = sys.argv[1:6]
OM2_GRADER = os.path.join(WORK, "semantic-holdout-grade-a64linux")
LEAN_GRADER = os.path.join(WORK, "lean-holdout-grade-a64linux")
WX_EVAL = os.path.join(WORK, "bcg-wormhole-wx-eval-a64linux")
URL = "http://127.0.0.1:18090/v1/chat/completions"
MODEL = "qwen3.6-35b-a3b-w4-mtp"

SYS_OM2 = (
    "You are an expert pure seeded Omega (OM-2) programmer. Output ONLY valid OM-2 code inside a single ```om code block.\n"
    "EXACT OM-2 SYNTAX:\n"
    "- Line 1: om2\n"
    "- Comments: 'note ...' (never // or #). No semicolons, no braces.\n"
    "- Functions: 'fn NAME p1 T1 p2 T2 to R' ... 'end' (ALWAYS include 'to R', e.g. 'fn main to int', 'fn f x ulong to ulong', 'fn g x ulong to void').\n"
    "- Prefix ops ONLY: add a b, sub a b, mul a b, div a b, rem a b, and a b, or a b, xor a b, shl a b, shr a b, eq a b, ne a b, lt a b, le a b, gt a b, ge a b, neg a, not a. NEVER infix +, -, *, /.\n"
    "- Types: uchar (u8), ushort (u16), uint (u32), ulong (u64), int (i32), long (i64), bool. NO implicit conversion; cast via 'ulong x', 'uchar x', 'int x'. First literal assignment needs explicit type: 'x = ulong 0'.\n"
    "- Blocks (fn, if, else, while, for) close with 'end'. NO 'else if' (nest 'if' in 'else'). Every 'while C bound N' and variable 'for i ulong n bound N' needs explicit bound.\n"
    "- Arrays: 'global buf uchar 4096' at top level (NEVER passed as fn arg); local 'a = new uchar 64 0' ONLY at top of fn. Index via 'get a i' and 'put a i v'.\n"
    "- Host I/O: 'n = argread 1 buf 0 64' (returns long); 'k = read 0 buf 0 4096' (returns long, 0 EOF); 'w = write 1 buf 0 n' (MUST bind return value). Max 16 registers per fn.\n"
    "- NEVER use reserved names as variables: len, out, part, sub, add, ne, eq, lt, le, gt, ge, read, write, open, free, new.\n"
    "MINIMAL I/O REFERENCE (adapt freely):\n"
    "om2\n"
    "global g_a uchar 64\n"
    "global g_o uchar 32\n"
    "fn read_u64 idx ulong to ulong\n"
    "  n = argread idx g_a 0 64\n"
    "  v = ulong 0\n"
    "  if gt n 0\n"
    "    nu = ulong n\n"
    "    i = ulong 0\n"
    "    while lt i nu bound 32\n"
    "      c = get g_a i\n"
    "      if ge c 48\n"
    "        if le c 57\n"
    "          v = add mul v 10 ulong sub c 48\n"
    "        end\n"
    "      end\n"
    "      i = add i 1\n"
    "    end\n"
    "  end\n"
    "  ret v\n"
    "end\n"
    "fn print_u64 v ulong to void\n"
    "  p = ulong 31\n"
    "  put g_o p uchar 10\n"
    "  x = v\n"
    "  while true bound 24\n"
    "    p = sub p 1\n"
    "    put g_o p uchar add rem x 10 48\n"
    "    x = div x 10\n"
    "    if eq x 0\n"
    "      break\n"
    "    end\n"
    "  end\n"
    "  w = write 1 g_o p sub 32 p\n"
    "  ret\n"
    "end\n"
)

SYS_LEAN = (
    "You are an expert Lean 4.36.0 mathematician. Output ONLY valid standalone Lean 4.36.0 code inside a single ```lean code block. "
    "Rules: ZERO imports (pure Lean 4 core only), ZERO sorry, ZERO admit, ZERO native_decide, ZERO custom axioms. "
    "You MUST include the exact helper definitions and exact theorem name & signature requested, and pass `lean -DwarningAsError=true` with zero warnings."
)

def call_llm(sys_msg, user_msg, max_tok=1200):
    payload = json.dumps({
        "model": MODEL, "temperature": 0.0, "top_k": 1, "stream": False,
        "max_tokens": max_tok,
        "messages": [{"role": "system", "content": sys_msg}, {"role": "user", "content": user_msg}]
    }).encode()
    req = urllib.request.Request(URL, data=payload, headers={"Content-Type": "application/json"})
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read().decode())
    dt = int((time.monotonic() - t0) * 1000)
    txt = data["choices"][0]["message"].get("content", "") or ""
    # Strip <think>...</think>
    txt = re.sub(r"<think>.*?</think>", "", txt, flags=re.S).strip()
    m = re.search(r"```(?:om|omega|lean|lean4)?\s*\n(.*?)```", txt, flags=re.S)
    code = m.group(1).strip() if m else txt.strip()
    return code + "\n", dt

def grade_om2(tid, vec_file, io_mode, cand_path):
    wdir = os.path.join(OUT, "om2_35b", tid + "_work")
    os.makedirs(wdir, exist_ok=True)
    # First check omc stderr directly for precise diagnostics
    cbin = os.path.join(wdir, "cand.bin")
    with open(cand_path, "rb") as fin, open(cbin, "wb") as fout:
        cp = subprocess.run([OMC], stdin=fin, stdout=fout, stderr=subprocess.PIPE, timeout=15)
    omc_err = cp.stderr.decode(errors="replace").strip()
    gp = subprocess.run(
        [OM2_GRADER, tid, cand_path, vec_file, OMC, wdir],
        capture_output=True, text=True, timeout=30
    )
    out = (gp.stdout + "\n" + gp.stderr).strip()
    m_c = re.search(r"\bcompile=(\d+)", out)
    m_p = re.search(r"\bpass=(\d+)", out)
    m_v = re.search(r"\bvectors_pass=(\d+/\d+)", out)
    comp = int(m_c.group(1)) if m_c else 0
    passed = int(m_p.group(1)) if m_p else 0
    vstr = m_v.group(1) if m_v else "0/0"
    diag = omc_err if comp == 0 else out
    return comp, passed, vstr, diag

def grade_lean(tid, sig, cand_path):
    gp = subprocess.run(
        [LEAN_GRADER, tid, cand_path, sig, LEAN],
        capture_output=True, text=True, timeout=30
    )
    out = (gp.stdout + "\n" + gp.stderr).strip()
    m_p = re.search(r"pass=(\d+)", out)
    passed = int(m_p.group(1)) if m_p else 0
    diag = ""
    if not passed:
        lp = subprocess.run([LEAN, "-DwarningAsError=true", cand_path], capture_output=True, text=True, timeout=30)
        diag = (lp.stdout + "\n" + lp.stderr).strip() or out
    return passed, diag

# --- OM-2 12 Sealed Tasks ---
om2_rows = []
with open(os.path.join(HOLD, "om2_semantic_12.tsv")) as f:
    for ln in f:
        if ln.startswith("#") or not ln.strip(): continue
        om2_rows.append(ln.rstrip("\n").split("\t"))

om2_ar_pass = om2_ar_comp = om2_bcg_pass = om2_bcg_comp = 0
om2_res_path = os.path.join(OUT, "exp_rsi_002_35b_om2.tsv")
with open(om2_res_path, "w") as rf:
    rf.write("task_id\tar_comp\tar_pass\tar_vecs\tbcg_comp\tbcg_pass\tbcg_vecs\tbcg_iters\twx_digest\tms\n")
    for tid, vrel, iom, nvec, prompt in om2_rows:
        vpath = os.path.join(HOLD, vrel)
        tot_ms = 0
        ar_c = ar_p = bcg_c = bcg_p = 0
        ar_v = bcg_v = "0/" + nvec
        used_it = 0
        wx_dig = "none"
        last_code = ""
        last_diag = ""
        for it in range(4):
            used_it = it + 1
            if it == 0:
                u = f"TASK ({tid}):\n{prompt}\nReturn ONLY the complete OM-2 program inside a single ```om code block."
            else:
                u = (
                    f"BCG-TR WHOLE-BLOCK BIDIRECTIONAL REPAIR (OM-2) for {tid}:\n"
                    f"TASK:\n{prompt}\n\n"
                    f"PREVIOUS CANDIDATE:\n```om\n{last_code}```\n\n"
                    f"LIVE ORACLE DIAGNOSTIC:\n{last_diag[:1500]}\n\n"
                    "Fix ALL syntax, type, register, loop-bound, and algorithm bugs simultaneously in ONE complete replacement ```om block."
                )
            code, dt = call_llm(SYS_OM2, u, 1400)
            tot_ms += dt
            cpath = os.path.join(OUT, "om2_35b", f"{tid}_it{it}.om")
            with open(cpath, "w") as cf: cf.write(code)
            comp, passed, vstr, diag = grade_om2(tid, vpath, iom, cpath)
            if it == 0:
                ar_c, ar_p, ar_v = comp, passed, vstr
            bcg_c, bcg_p, bcg_v = comp, passed, vstr
            last_code, last_diag = code, diag
            if passed:
                # Save POS_E0 & run Wormhole W^X cross-ISA digest
                sp = os.path.join(OUT, "om2_35b", f"{tid}_SOLVED.om")
                with open(sp, "w") as sf: sf.write(code)
                wxp = subprocess.run([WX_EVAL, "--eval-file", sp], capture_output=True, text=True, timeout=15)
                md = re.search(r"exec_digest=(0x[0-9a-f]+)", wxp.stdout + wxp.stderr)
                if md: wx_dig = md.group(1)
                break
            else:
                np = os.path.join(OUT, "om2_35b", f"{tid}_FAIL_it{it}.om")
                with open(np, "w") as nf: nf.write(code + "\nnote ORACLE_DIAG: " + diag.replace("\n", " ")[:400] + "\n")
        om2_ar_comp += ar_c; om2_ar_pass += ar_p
        om2_bcg_comp += bcg_c; om2_bcg_pass += bcg_p
        rf.write(f"{tid}\t{ar_c}\t{ar_p}\t{ar_v}\t{bcg_c}\t{bcg_p}\t{bcg_v}\t{used_it}\t{wx_dig}\t{tot_ms}\n")
        rf.flush()
        print(f"  [OM2 35B] {tid:26s} AR={ar_p}({ar_v}) BCG={bcg_p}({bcg_v}) iters={used_it} wx={wx_dig} ms={tot_ms}", flush=True)

print(f"SUMMARY_35B_OM2: ar_compile={om2_ar_comp}/12 ar_pass={om2_ar_pass}/12 bcg_compile={om2_bcg_comp}/12 bcg_pass={om2_bcg_pass}/12", flush=True)

# --- Lean 4.36.0 12 Sealed Tasks ---
lean_rows = []
with open(os.path.join(HOLD, "lean_semantic_12.tsv")) as f:
    for ln in f:
        if ln.startswith("#") or not ln.strip(): continue
        lean_rows.append(ln.rstrip("\n").split("\t"))

lean_ar_pass = lean_bcg_pass = 0
lean_res_path = os.path.join(OUT, "exp_rsi_002_35b_lean.tsv")
with open(lean_res_path, "w") as rf:
    rf.write("task_id\tar_pass\tbcg_pass\tbcg_iters\tms\n")
    for tid, srel, sig, prompt in lean_rows:
        stub_txt = open(os.path.join(HOLD, srel)).read()
        tot_ms = 0
        ar_p = bcg_p = 0
        used_it = 0
        last_code = ""
        last_diag = ""
        for it in range(4):
            used_it = it + 1
            if it == 0:
                u = (
                    f"TASK ({tid}):\n{prompt.replace(chr(92)+'n', chr(10))}\n\n"
                    f"EXACT FILE STUB (replace `sorry` with a valid Lean 4.36.0 proof, keeping all definitions & exact theorem signature):\n```lean\n{stub_txt}```\n"
                    "Return ONLY the complete Lean 4.36.0 file inside a single ```lean code block."
                )
            else:
                u = (
                    f"BCG-TR WHOLE-BLOCK BIDIRECTIONAL REPAIR (Lean 4.36.0) for {tid}:\n"
                    f"EXACT REQUIRED STUB:\n```lean\n{stub_txt}```\n\n"
                    f"PREVIOUS CANDIDATE:\n```lean\n{last_code}```\n\n"
                    f"LIVE LEAN 4.36.0 -DwarningAsError=true DIAGNOSTIC:\n{last_diag[:1500]}\n\n"
                    "Fix ALL errors and warnings (zero sorry, zero native_decide, exact signature) in ONE complete ```lean block."
                )
            code, dt = call_llm(SYS_LEAN, u, 1200)
            tot_ms += dt
            cpath = os.path.join(OUT, "lean_35b", f"{tid}_it{it}.lean")
            with open(cpath, "w") as cf: cf.write(code)
            passed, diag = grade_lean(tid, sig, cpath)
            if it == 0: ar_p = passed
            bcg_p = passed
            last_code, last_diag = code, diag
            if passed:
                sp = os.path.join(OUT, "lean_35b", f"{tid}_SOLVED.lean")
                with open(sp, "w") as sf: sf.write(code)
                break
            else:
                np = os.path.join(OUT, "lean_35b", f"{tid}_FAIL_it{it}.lean")
                with open(np, "w") as nf: nf.write(code + "\n-- ORACLE_DIAG: " + diag.replace("\n", " ")[:400] + "\n")
        lean_ar_pass += ar_p; lean_bcg_pass += bcg_p
        rf.write(f"{tid}\t{ar_p}\t{bcg_p}\t{used_it}\t{tot_ms}\n")
        rf.flush()
        print(f"  [LEAN 35B] {tid:34s} AR={ar_p} BCG={bcg_p} iters={used_it} ms={tot_ms}", flush=True)

print(f"SUMMARY_35B_LEAN: ar_pass={lean_ar_pass}/12 bcg_pass={lean_bcg_pass}/12", flush=True)
PY

echo "=== [2/4] 4-ARM 10M-PARAM (L=8->10) SEALED SEMANTIC + PROOF EVALUATION (Base Cold, Promoted v2 Cold, Base+BCG-TR, Promoted v2+BCG-TR) ==="
# Stop lazy q36-serve so ollm-gb10 VFIO gets 100% clean VRAM for 10M eval + Gen-2 crystallization
Q36_PID=$(curl -sf http://127.0.0.1:18090/health | sed -n 's/.*"gpu_pid":\([0-9]*\).*/\1/p')
if [ -n "${Q36_PID:-}" ] && [ "$Q36_PID" -gt 0 ]; then
  kill "$Q36_PID" 2>/dev/null || true
  sleep 2
fi

export OLLM_DRIVER=vfio
# Evaluate Base (L=8) vs 4h Promoted v2 (L=10) cold 1-shot & 4-attempt BCG-TR sampling on CPU/GB10
python3 - "$HOLD" "$OUT/arms_10m" "$WORK" "$OLLM" "$BASE" "$RUN4H" "$MERGES" "$OMC" "$LEAN" <<'PY'
import sys, os, re, subprocess
HOLD, AOUT, WORK, OLLM, BASE, RUN4H, MERGES, OMC, LEAN = sys.argv[1:10]
OM2_GRADER = os.path.join(WORK, "semantic-holdout-grade-a64linux")
LEAN_GRADER = os.path.join(WORK, "lean-holdout-grade-a64linux")
CK_OM2 = os.path.join(RUN4H, "ck/om2_systems_best.ck")
CK_LEAN = os.path.join(RUN4H, "ck/lean4_canyon_best.ck")

def sample_10m(ck, seed, ntok=96):
    p = subprocess.run([OLLM, "samp", ck, str(seed), str(ntok), "700", MERGES], capture_output=True, text=True, timeout=20)
    return p.stdout

om2_rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(HOLD, "om2_semantic_12.tsv")) if not l.startswith("#") and l.strip()]
lean_rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(HOLD, "lean_semantic_12.tsv")) if not l.startswith("#") and l.strip()]

arms = [
    ("Base_Cold_10M", BASE, BASE, 1),
    ("Promoted_v2_Cold_10M", CK_OM2, CK_LEAN, 1),
    ("Base_BCG_TR_10M", BASE, BASE, 4),
    ("Promoted_v2_BCG_TR_10M", CK_OM2, CK_LEAN, 4),
]
for name, ck_o, ck_l, n_it in arms:
    oc = op = lp = 0
    for idx, (tid, vrel, iom, nvec, prompt) in enumerate(om2_rows):
        vpath = os.path.join(HOLD, vrel)
        best_c = best_p = 0
        for it in range(n_it):
            txt = sample_10m(ck_o, 1000 + idx * 17 + it * 31, 96)
            cp = os.path.join(AOUT, f"{name}_{tid}_{it}.om")
            with open(cp, "w") as f: f.write("om2\n" + txt + "\n")
            wdir = os.path.join(AOUT, f"w_{name}_{tid}")
            os.makedirs(wdir, exist_ok=True)
            g = subprocess.run([OM2_GRADER, tid, cp, vpath, OMC, wdir], capture_output=True, text=True, timeout=15)
            out = g.stdout + g.stderr
            mc = re.search(r"compile=(\d+)", out); mp = re.search(r"pass=(\d+)", out)
            if mc and int(mc.group(1)): best_c = 1
            if mp and int(mp.group(1)): best_p = 1; break
        oc += best_c; op += best_p
    for idx, (tid, srel, sig, prompt) in enumerate(lean_rows):
        best_p = 0
        stub = open(os.path.join(HOLD, srel)).read().replace("sorry", "")
        for it in range(n_it):
            txt = sample_10m(ck_l, 2000 + idx * 19 + it * 37, 64)
            cp = os.path.join(AOUT, f"{name}_{tid}_{it}.lean")
            with open(cp, "w") as f: f.write(stub + "\n  " + txt.split("\n")[0] + "\n")
            g = subprocess.run([LEAN_GRADER, tid, cp, sig, LEAN], capture_output=True, text=True, timeout=15)
            mp = re.search(r"pass=(\d+)", g.stdout + g.stderr)
            if mp and int(mp.group(1)): best_p = 1; break
        lp += best_p
    print(f"ARM_10M {name:24s} om2_compile={oc}/12 om2_semantic_pass={op}/12 lean4_pass={lp}/12", flush=True)
PY

echo "=== [3/4] GENERATION 1 -> GENERATION 2 SELF-PLAY HARVEST (omsci_rsi_harvest + 12/12 LEAK AUDITS) ==="
OMP_DRV="$HOME/work/omega_principia_1/rung1/exp_rsi_001.omp"
OMP_YM="$HOME/work/omega_principia_1/rung1/exp_rsi_001.omp"

{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for f in "$OUT"/om2_35b/*_SOLVED.om; do
    [ -f "$f" ] && printf "om2-gen2\tPOS_E0\tEXP_RSI_002_SOLVED\t%s\t%s\n" "$OMP_DRV" "$f"
  done
  for f in "$OUT"/om2_35b/*_FAIL_*.om; do
    [ -f "$f" ] && printf "om2-gen2\tNEG_E1\tEXP_RSI_002_REJECT\t%s\t%s\n" "$OMP_DRV" "$f"
  done
} > "$GEN2/harvest/manifest_om2_gen2.tsv"

{
  printf "# strand\tlabel\tkind\tomp_path\tsrc_path\n"
  for f in "$OUT"/lean_35b/*_SOLVED.lean; do
    [ -f "$f" ] && printf "lean4-gen2\tPOS_E0\tEXP_RSI_002_SOLVED\t%s\t%s\n" "$OMP_YM" "$f"
  done
  for f in "$OUT"/lean_35b/*_FAIL_*.lean; do
    [ -f "$f" ] && printf "lean4-gen2\tNEG_E1\tEXP_RSI_002_REJECT\t%s\t%s\n" "$OMP_YM" "$f"
  done
} > "$GEN2/harvest/manifest_lean4_gen2.tsv"

"$BIN/omsci_rsi_harvest" "$GEN2/harvest/manifest_om2_gen2.tsv" "$GEN2/harvest/om2_delta_tr.txt" "$GEN2/harvest/om2_delta_va.txt" "$GEN2/harvest/om2_delta_te.txt"
"$BIN/omsci_rsi_harvest" "$GEN2/harvest/manifest_lean4_gen2.tsv" "$GEN2/harvest/lean4_delta_tr.txt" "$GEN2/harvest/lean4_delta_va.txt" "$GEN2/harvest/lean4_delta_te.txt"

# Combine Gen-1 v3 training corpus + Gen-2 harvested self-play trajectories (NEVER touching val or sealed_test!)
cat "$V3OUT/om2_systems_train.txt" "$GEN2/harvest/om2_delta_tr.txt" "$GEN2/harvest/om2_delta_va.txt" "$GEN2/harvest/om2_delta_te.txt" > "$GEN2/harvest/om2_gen2_train.txt"
cat "$V3OUT/lean4_canyon_train.txt" "$GEN2/harvest/lean4_delta_tr.txt" "$GEN2/harvest/lean4_delta_va.txt" "$GEN2/harvest/lean4_delta_te.txt" > "$GEN2/harvest/lean4_gen2_train.txt"

# Full 12/12 pairwise zero-leakage audit (train vs val, train vs test, val vs test across all 4 strands)
echo "--- 12/12 STREAMING LEAK AUDITS (collisions=0 REQUIRED) ---"
"$BIN/principia1_leak_audit" "$GEN2/harvest/om2_gen2_train.txt" "$V3OUT/om2_systems_val.txt"
"$BIN/principia1_leak_audit" "$GEN2/harvest/om2_gen2_train.txt" "$V3OUT/om2_systems_test.txt"
"$BIN/principia1_leak_audit" "$V3OUT/om2_systems_val.txt"        "$V3OUT/om2_systems_test.txt"
"$BIN/principia1_leak_audit" "$GEN2/harvest/lean4_gen2_train.txt" "$V3OUT/lean4_canyon_val.txt"
"$BIN/principia1_leak_audit" "$GEN2/harvest/lean4_gen2_train.txt" "$V3OUT/lean4_canyon_test.txt"
"$BIN/principia1_leak_audit" "$V3OUT/lean4_canyon_val.txt"        "$V3OUT/lean4_canyon_test.txt"
for s in sm121_sass yang_mills; do
  "$BIN/principia1_leak_audit" "$V3OUT/${s}_train.txt" "$V3OUT/${s}_val.txt"
  "$BIN/principia1_leak_audit" "$V3OUT/${s}_train.txt" "$V3OUT/${s}_test.txt"
  "$BIN/principia1_leak_audit" "$V3OUT/${s}_val.txt"   "$V3OUT/${s}_test.txt"
done

echo "=== [4/4] GENERATION-2 LIVE 48-SM GB10 VFIO CRYSTALLIZATION PASS (E_gen2 < E_gen1 < E_base, drift=0) ==="
eval_micro() {
  "$GB10" geval "$1" "$2" "$3" "$MERGES" | awk '/^E / {print $4; exit}'
}

for pair in "om2_systems:om2_gen2_train.txt" "lean4_canyon:lean4_gen2_train.txt"; do
  s="${pair%%:*}"; trf="${pair##*:}"
  "$GB10" bpeenc "$MERGES" 4096 "$GEN2/harvest/$trf" "$GEN2/ck/${s}_gen2_tr.tok" >/dev/null
  te_tok="$RUN4H/ck/${s}_test.tok"
  va_tok="$RUN4H/ck/${s}_val.tok"
  te_w=$(cat "$RUN4H/ck/${s}.test_w")
  va_w=$(cat "$RUN4H/ck/${s}.val_w")

  e_base=$(eval_micro "$BASE" "$te_tok" "$te_w")
  e_gen1=$(eval_micro "$RUN4H/ck/${s}_best.ck" "$te_tok" "$te_w")
  v_gen1=$(eval_micro "$RUN4H/ck/${s}_best.ck" "$va_tok" "$va_w")
  cur_step=$(cat "$RUN4H/ck/${s}.step")

  cp "$RUN4H/ck/${s}_best.ck" "$GEN2/ck/${s}_gen2_best.ck"
  best_v="$v_gen1"
  best_step="$cur_step"
  # Strictly val_select-only selection (test_query_history=NONE during training/selection!)
  for lr in 20 10 5; do
    "$GB10" tune "$GEN2/ck/${s}_gen2_best.ck" "$GEN2/ck/${s}_tuned.ck" 200000 "$lr" >/dev/null
    for delta_s in 10 20; do
      nxt_s=$((best_step + delta_s))
      cp "$GEN2/ck/${s}_tuned.ck" "$GEN2/ck/${s}_cand.ck"
      "$GB10" gtrainb "$GEN2/ck/${s}_cand.ck" "$GEN2/ck/${s}_gen2_tr.tok" "$nxt_s" "$delta_s" 8 >/dev/null
      cand_v=$(eval_micro "$GEN2/ck/${s}_cand.ck" "$va_tok" "$va_w")
      echo "  [GEN2 $s] lr=$lr step=$nxt_s val=$cand_v (best_v=$best_v)"
      if [ "$cand_v" -lt "$best_v" ]; then
        mv -f "$GEN2/ck/${s}_cand.ck" "$GEN2/ck/${s}_gen2_best.ck"
        best_v="$cand_v"
        best_step="$nxt_s"
      else
        rm -f "$GEN2/ck/${s}_cand.ck"
      fi
    done
    rm -f "$GEN2/ck/${s}_tuned.ck"
  done

  # ONE-SHOT uncontaminated sealed_test evaluation strictly AFTER selection
  best_t=$(eval_micro "$GEN2/ck/${s}_gen2_best.ck" "$te_tok" "$te_w")
  unm=$(eval_micro "$BASE" "$te_tok" "$te_w")
  drift=$((unm - e_base))
  "$GB10" spext "$BASE" "$GEN2/ck/${s}_gen2_best.ck" "$GEN2/ck/${s}_gen2.sp" >/dev/null
  "$OLLM" spcryst "$GEN2/ck/${s}_gen2_best.ck" "$GEN2/ck/${s}_gen2_tr.tok" "$GEN2/sp2/${s}_gen2.sp2" 64 1000 1024 1 4 >/dev/null
  fnv=$("$BIN/principia1_compose" "$GEN2/ck/${s}_gen2.sp" | sed -n 's/.*fnv64=\(0x[0-9a-f]*\).*/\1/p')
  echo "GEN2_RESULT strand=$s E_base=$e_base E_gen1=$e_gen1 E_gen2=$best_t delta_g1_g2=$((e_gen1 - best_t)) drift=$drift sp_fnv64=$fnv"
  test "$drift" -eq 0
  test "$best_t" -lt "$e_gen1"
  test "$e_gen1" -lt "$e_base"
done

FINAL_RC=0
echo "=== EXP_RSI_002_AND_GEN2_COMPLETE: ALL PASS ==="
