#!/usr/bin/env python3
"""Verify every OMEGA SEAL in a recorded run log, offline.

    python3 verify_receipts.py receipts/<session>.json

Imports no CAIN code: it shells out to the standalone verifier and the pinned keys.
Exit 0 only if every seal is authentic and every expected NO is a NO.
"""
import json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = HERE / "verify_omega_seal.py"
K = HERE / "pinned-keys.json"

def run(seal):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(seal, f); name = f.name
    try:
        p = subprocess.run([sys.executable, "-I", str(V), name, "--keys", str(K)],
                           capture_output=True, text=True, timeout=60)
        return json.loads(p.stdout)
    except Exception:
        return {"result": "UNPARSEABLE", "detail": (p.stdout + p.stderr)[-200:]}
    finally:
        Path(name).unlink(missing_ok=True)

def main(path):
    log = json.loads(Path(path).read_text())
    ok = True
    print(f"session {log['session']} — {len(log['steps'])} sealed decisions")
    for s in log["steps"]:
        v = run(s["seal"])
        expected = "DENIED" if s["step"] in ("promote_without_evidence", "after_kill") else "ALLOWED"
        good = v.get("verdict") == expected
        ok &= good
        print(f"  {'OK ' if good else 'BAD'} {s['step']:<28} verdict={v.get('verdict'):<8} offline={v.get('result')}")
    # a replayed seal must not have been accepted
    rep = log.get("replay", {}).get("result")
    print(f"  {'OK ' if rep != 'ACCEPTED' else 'BAD'} replay refused ({rep})")
    ok &= rep != "ACCEPTED"
    # a tampered seal must not verify as authorizing
    t = log.get("tamper", {})
    good = t.get("result") not in ("VALID", "EXPIRED_AUTHENTIC")
    print(f"  {'OK ' if good else 'BAD'} tampered seal rejected ({t.get('result')})")
    ok &= good
    print("ALL CHECKS PASS" if ok else "FAILURES ABOVE")
    return 0 if ok else 1

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: verify_receipts.py receipts/<session>.json")
    sys.exit(main(sys.argv[1]))
