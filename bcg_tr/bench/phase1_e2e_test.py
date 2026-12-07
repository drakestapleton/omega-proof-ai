#!/usr/bin/env python3
"""Portable End-to-End Integration Test for pure seeded OM-2 `bcg-tr` binary (Linux AArch64).
Starts a deterministic local OpenAI /v1/chat/completions mock server and drives
a compiled static AArch64 ELF `bcg-tr` against REAL `omc` and REAL `lean`.
Exercises:
  1. OM-2: AR syntax error -> cycle repeat (blocked!) -> behavioral mismatch (E=16) ->
     regression trap (blocked!) -> verified PASS (E=0, exit 21)
  2. Lean 4: tactic error -> `sorry` cheat (blocked with E=16!) -> clean 0-sorry proof -> PASS (E=0)
"""
import argparse
import http.server
import json
import os
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path

CALL_LOG = []


class MockOpenAIHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(n).decode("utf-8", errors="replace")
        req = json.loads(body)
        user_msg = req["messages"][-1]["content"]
        sys_msg = req["messages"][0]["content"]
        is_lean = "Lean 4.36.0" in sys_msg
        CALL_LOG.append((is_lean, len(user_msg), "BCG-TR" in user_msg, "CYCLE GUARD" in user_msg))

        if not is_lean:
            if "BCG-TR" not in user_msg:
                content = "<think>Computing gcd...</think>\n```om\nom2\nfn main to int\nx = 252 + 105\nret x\nend\n```"
            elif "CYCLE GUARD" not in user_msg and "exit code did NOT match" not in user_msg:
                content = "```om\nom2\nfn main to int\nx = 252 + 105\nret x\nend\n```"
            elif "CYCLE GUARD" in user_msg:
                content = "```om\nom2\nfn main to int\nret 20\nend\n```"
            elif "exit code did NOT match" in user_msg:
                om2_calls = sum(1 for x in CALL_LOG if not x[0])
                if om2_calls == 4:
                    content = "```om\nom2\nfn main to int\nbad_syntax_here ???\nret 0\nend\n```"
                else:
                    content = (
                        "<think>Fixing Euclidean gcd cleanly.</think>\n"
                        "```om\nom2\nfn main to int\n"
                        "a = ulong 252\nb = ulong 105\n"
                        "while gt b 0 bound 100\n"
                        "t = rem a b\na = b\nb = t\n"
                        "end\nret int a\nend\n```"
                    )
            else:
                content = "```om\nom2\nfn main to int\nret 21\nend\n```"
        else:
            lean_calls = sum(1 for x in CALL_LOG if x[0])
            if lean_calls == 1:
                content = "<think>Trying proof</think>\n```lean\ntheorem t01_add_comm_assoc (a b c : Nat) : a + b + c = c + a + b := by\n  exact rfl\n```"
            elif lean_calls == 2:
                content = "```lean\ntheorem t01_add_comm_assoc (a b c : Nat) : a + b + c = c + a + b := by\n  sorry\n```"
            else:
                content = "```lean\ntheorem t01_add_comm_assoc (a b c : Nat) : a + b + c = c + a + b := by\n  omega\n```"

        resp = {
            "id": "cmpl-mock",
            "object": "chat.completion",
            "model": req.get("model", "mock"),
            "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}],
        }
        raw = json.dumps(resp).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(raw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin", required=True, help="Path to compiled static Linux AArch64 bcg-tr binary")
    ap.add_argument("--omc", default=os.environ.get("OMC", str(Path.home() / "canon/omega-mv/seed/out/omc")))
    ap.add_argument("--lean", default=os.environ.get("LEAN", shutil.which("lean") or str(Path.home() / ".elan/bin/lean")))
    args = ap.parse_args()

    srv = http.server.HTTPServer(("127.0.0.1", 0), MockOpenAIHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    print(f"MOCK_OPENAI_PORT={port}", flush=True)

    with tempfile.TemporaryDirectory() as td:
        om2_tsv = Path(td) / "mini_om2.tsv"
        om2_out = Path(td) / "out_om2.tsv"
        om2_tsv.write_text("om2_01_gcd\t21\t-\tCompute gcd(252, 105) in OM-2.\n", encoding="utf-8")
        p1 = subprocess.run([
            args.bin, "--mode", "om2", "--host", "127.0.0.1", "--port", str(port),
            "--model", "mock-35b", "--max-iters", "6",
            "--omc", args.omc, "--lean", args.lean,
            "--bench", str(om2_tsv), "--out", str(om2_out),
            "--work-dir", str(Path(td) / "w1")
        ], capture_output=True, text=True, check=False)
        print("OM2_RC:", p1.returncode, "STDOUT:", p1.stdout.strip(), "STDERR:", p1.stderr.strip())
        om2_res = om2_out.read_text(encoding="utf-8").strip()
        print("OM2_TSV:\n" + om2_res)
        row = om2_res.splitlines()[1].split("\t")
        assert row[0] == "om2_01_gcd"
        assert row[1] == "0" and row[2] == "0", f"AR should fail: {row}"
        assert row[5] == "1" and row[6] == "1" and row[7] == "0", f"BCG should pass with E=0: {row}"
        assert int(row[9]) >= 1, f"Cycle guard should have blocked >=1 repeat: {row}"
        assert int(row[10]) >= 1, f"Lyapunov guard should have blocked >=1 regression: {row}"

        lean_tsv = Path(td) / "mini_lean.tsv"
        lean_out = Path(td) / "out_lean.tsv"
        lean_tsv.write_text(
            "lean_01_add_comm_assoc\t0\ttheorem t01_add_comm_assoc (a b c : Nat) : a + b + c = c + a + b\tProve t01_add_comm_assoc\n",
            encoding="utf-8",
        )
        p2 = subprocess.run([
            args.bin, "--mode", "lean", "--host", "127.0.0.1", "--port", str(port),
            "--model", "mock-35b", "--max-iters", "5",
            "--omc", args.omc, "--lean", args.lean,
            "--bench", str(lean_tsv), "--out", str(lean_out),
            "--work-dir", str(Path(td) / "w2")
        ], capture_output=True, text=True, check=False)
        print("LEAN_RC:", p2.returncode, "STDOUT:", p2.stdout.strip(), "STDERR:", p2.stderr.strip())
        lean_res = lean_out.read_text(encoding="utf-8").strip()
        print("LEAN_TSV:\n" + lean_res)
        lrow = lean_res.splitlines()[1].split("\t")
        assert lrow[0] == "lean_01_add_comm_assoc"
        assert lrow[1] == "0" and lrow[2] == "0", f"Lean AR should fail: {lrow}"
        assert lrow[5] == "1" and lrow[6] == "1" and lrow[7] == "0", f"Lean BCG should pass with E=0: {lrow}"
        assert int(lrow[8]) == 3, f"Expected 3 iters (fail -> sorry blocked -> pass): {lrow}"

    srv.shutdown()
    print("BCG_TR_E2E_LIVE_ORACLE_TEST: PASS (ALL POSITIVE + NEGATIVE CONTROLS VERIFIED)")


if __name__ == "__main__":
    main()
