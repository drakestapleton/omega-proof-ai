#!/usr/bin/env python3
"""Phase 1 End-to-End Integration Test for pure OM-2 bcg-tr binary on Spark.
Starts a deterministic local OpenAI /v1/chat/completions mock server and drives
the compiled static AArch64 ELF `bcg-tr` against REAL Spark `omc` and REAL Spark `lean 4.36.0`.
Exercises:
  1. OM-2 AR syntax error -> cycle repeat (blocked!) -> regression (blocked!) -> behavioral mismatch (E=16) -> verified PASS (E=0)
  2. Lean 4.36.0 tactic error -> `sorry` cheat (blocked with E=16!) -> clean 0-sorry proof -> verified PASS (E=0)
  3. <think>...</think> stripping (Qwen3.6-35B reasoning format)
  4. --bench TSV runner end-to-end
"""
import http.server
import json
import subprocess
import threading
import tempfile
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
            # OM-2 test sequence:
            # Call 0 (AR): syntax error (infix +) wrapped in <think>...</think>
            # Call 1 (BCG iter 1): exact duplicate of call 0 -> must trigger CYCLE GUARD!
            # Call 2 (BCG iter 2): compiles cleanly, wrong exit code (20 instead of 21) -> E=16!
            # Call 3 (BCG iter 3): worse syntax error (E>=64) -> must be REJECTED by Lyapunov guard!
            # Call 4 (BCG iter 4): exact gcd(252,105)=21 -> E=0 PASS!
            if "BCG-TR" not in user_msg:
                content = "<think>Computing gcd...</think>\n```om\nom2\nfn main to int\nx = 252 + 105\nret x\nend\n```"
            elif "CYCLE GUARD" not in user_msg and "exit code did NOT match" not in user_msg:
                # Deliberately repeat the exact rejected candidate to test cycle guard!
                content = "```om\nom2\nfn main to int\nx = 252 + 105\nret x\nend\n```"
            elif "CYCLE GUARD" in user_msg:
                # Now produce a compiling OM-2 program with wrong exit code (20 != 21) -> E=16
                content = "```om\nom2\nfn main to int\nret 20\nend\n```"
            elif "exit code did NOT match" in user_msg:
                # Check if we already sent the regression trap
                om2_calls = sum(1 for x in CALL_LOG if not x[0])
                if om2_calls == 4:
                    # Regression trap: broken syntax (E>=64 > 16) -> must be blocked!
                    content = "```om\nom2\nfn main to int\nbad_syntax_here ???\nret 0\nend\n```"
                else:
                    # Clean verified solution: gcd(252, 105) = 21
                    content = (
                        "<think>Now fixing the Euclidean gcd logic cleanly.</think>\n"
                        "```om\nom2\nfn main to int\n"
                        "a = ulong 252\nb = ulong 105\n"
                        "while gt b 0 bound 100\n"
                        "t = rem a b\na = b\nb = t\n"
                        "end\nret int a\nend\n```"
                    )
            else:
                content = "```om\nom2\nfn main to int\nret 21\nend\n```"
        else:
            # Lean 4.36.0 test sequence:
            # Call 0 (AR): broken tactic -> lean exit 1 (E>=64)
            # Call 1 (BCG iter 1): tries to cheat with `sorry` -> lean exit 0 but blocked with E=16!
            # Call 2 (BCG iter 2): clean 0-sorry proof -> E=0 PASS!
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
    srv = http.server.HTTPServer(("127.0.0.1", 0), MockOpenAIHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    print(f"MOCK_OPENAI_PORT={port}", flush=True)

    bcg_bin = str(Path.home() / "bcg_tr_35b_stage/bin/bcg-tr")
    with tempfile.TemporaryDirectory() as td:
        # Test 1: OM-2 single bench row exercising AR fail -> cycle block -> E=16 -> regress block -> E=0 PASS
        om2_tsv = Path(td) / "mini_om2.tsv"
        om2_out = Path(td) / "out_om2.tsv"
        om2_tsv.write_text("om2_01_gcd\t21\t-\tCompute gcd(252, 105) in OM-2.\n")
        p1 = subprocess.run([
            bcg_bin, "--mode", "om2", "--host", "127.0.0.1", "--port", str(port),
            "--model", "mock-35b", "--max-iters", "6",
            "--bench", str(om2_tsv), "--out", str(om2_out),
            "--work-dir", str(Path(td) / "w1")
        ], capture_output=True, text=True, check=False)
        print("OM2_RC:", p1.returncode, "STDOUT:", p1.stdout.strip(), "STDERR:", p1.stderr.strip())
        om2_res = om2_out.read_text().strip()
        print("OM2_TSV:\n" + om2_res)
        row = om2_res.splitlines()[1].split("\t")
        assert row[0] == "om2_01_gcd"
        assert row[1] == "0" and row[2] == "0", f"AR should fail: {row}"
        assert row[5] == "1" and row[6] == "1" and row[7] == "0", f"BCG should pass with E=0: {row}"
        assert int(row[9]) >= 1, f"Cycle guard should have blocked >=1 repeat: {row}"
        assert int(row[10]) >= 1, f"Lyapunov guard should have blocked >=1 regression: {row}"

        # Test 2: Lean 4.36.0 bench row exercising AR fail -> sorry cheat blocked (E=16) -> clean PASS (E=0)
        lean_tsv = Path(td) / "mini_lean.tsv"
        lean_out = Path(td) / "out_lean.tsv"
        lean_tsv.write_text("lean_01_add_comm_assoc\t0\ttheorem t01_add_comm_assoc (a b c : Nat) : a + b + c = c + a + b\tProve t01_add_comm_assoc\n")
        p2 = subprocess.run([
            bcg_bin, "--mode", "lean", "--host", "127.0.0.1", "--port", str(port),
            "--model", "mock-35b", "--max-iters", "5",
            "--bench", str(lean_tsv), "--out", str(lean_out),
            "--work-dir", str(Path(td) / "w2")
        ], capture_output=True, text=True, check=False)
        print("LEAN_RC:", p2.returncode, "STDOUT:", p2.stdout.strip(), "STDERR:", p2.stderr.strip())
        lean_res = lean_out.read_text().strip()
        print("LEAN_TSV:\n" + lean_res)
        lrow = lean_res.splitlines()[1].split("\t")
        assert lrow[0] == "lean_01_add_comm_assoc"
        assert lrow[1] == "0" and lrow[2] == "0", f"Lean AR should fail: {lrow}"
        assert lrow[5] == "1" and lrow[6] == "1" and lrow[7] == "0", f"Lean BCG should pass with E=0: {lrow}"
        assert int(lrow[8]) == 3, f"Expected 3 iters (fail -> sorry blocked -> pass): {lrow}"

    srv.shutdown()
    print("PHASE1_E2E_MOCK_TEST: PASS (ALL ASSERTIONS VERIFIED)")


if __name__ == "__main__":
    main()
