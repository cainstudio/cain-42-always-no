#!/usr/bin/env python3
"""Run the CAIN-42 gate story against the live OMEGA SEAL lab.

    NO by default -> prove it (execute a fit and score >= 0.75) -> YES + a signed receipt.

Every seal is verified offline with the vendored standalone verifier. No CAIN
code is imported. Writes receipts/<session>.json and prints what happened.
"""
from __future__ import annotations

import json, shutil, subprocess, sys, time, urllib.request, uuid
from pathlib import Path

BASE = "https://cainstudio.online"
HERE = Path(__file__).resolve().parent
RECEIPTS = HERE / "receipts"
VERIFIER = HERE / "verify_omega_seal.py"
KEYS = HERE / "pinned-keys.json"


def post(path, payload):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "cain42-always-no-demo"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read())


def verify(seal, label):
    """Verify one seal offline. Returns (result, payload)."""
    tmp = HERE / f".seal-{label}.json"
    tmp.write_text(json.dumps(seal, indent=1))
    p = subprocess.run([sys.executable, "-I", str(VERIFIER), str(tmp), "--keys", str(KEYS)],
                       capture_output=True, text=True, timeout=60)
    try:
        out = json.loads(p.stdout)
    except Exception:
        out = {"result": "UNPARSEABLE", "detail": (p.stdout + p.stderr)[-300:]}
    tmp.unlink(missing_ok=True)
    return out.get("result"), out


def show(step, verdict, seal, vres):
    print(f"{step:<34} decision={verdict:<9} seal={seal['seal_label']:<16} offline={vres['result']:<18} authorizes={seal['authorizes']}")


def main():
    RECEIPTS.mkdir(exist_ok=True)
    sid = "demo-" + uuid.uuid4().hex[:10]
    run = {"session": sid, "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "steps": []}

    def record(name, seal, vres):
        run["steps"].append({"step": name, "seal": seal, "offline_verification": vres})

    # 1. A fit is proposed. It is allowed to run, but nothing has run yet.
    fit = post("/fabric/omega-seal/lab/propose", {"session": sid, "kind": "fit", "family": "thr", "operator": "tree_d3"})
    r = verify(fit["omega_seal"], "fit")
    show("1. propose a fit", fit["decision"]["verdict"], fit["omega_seal"], r[1])
    record("propose_fit", fit["omega_seal"], r[1])

    # 2. The resource redeems the seal: exactly once, for exactly this action.
    ex = post("/fabric/omega-seal/lab/execute", {"session": sid, "path": fit["proposal"]["path"], "seal": fit["omega_seal"]})
    print(f"2. execute (redeem once)           result={ex['result']} effect={json.dumps(ex.get('effect'))[:110]}")
    run["execute"] = ex

    # 2b. Replaying the same seal must be refused.
    rep = post("/fabric/omega-seal/lab/execute", {"session": sid, "path": fit["proposal"]["path"], "seal": fit["omega_seal"]})
    print(f"2b. replay the same seal           result={rep['result']}  (must not be ACCEPTED)")
    run["replay"] = rep

    # 3. Promotion without evidence: the answer is NO.
    no = post("/fabric/omega-seal/lab/propose", {"session": sid, "kind": "promote", "family": "thr"})
    r = verify(no["omega_seal"], "no")
    show("3. promote with no evidence", no["decision"]["verdict"], no["omega_seal"], r[1])
    record("promote_without_evidence", no["omega_seal"], r[1])

    # 4. Promotion with the executed fit as evidence: YES if the score proves it.
    score = (ex.get("effect") or {}).get("balanced_accuracy")
    yes = post("/fabric/omega-seal/lab/propose", {"session": sid, "kind": "promote", "family": "thr",
                                                  "evidence_seal_id": fit["omega_seal"]["seal_id"]})
    r = verify(yes["omega_seal"], "yes")
    show(f"4. promote with evidence ({score})", yes["decision"]["verdict"], yes["omega_seal"], r[1])
    record("promote_with_evidence", yes["omega_seal"], r[1])

    # 5. Kill the session: every later proposal is a sealed NO.
    post("/fabric/omega-seal/lab/kill", {"session": sid})
    killed = post("/fabric/omega-seal/lab/propose", {"session": sid, "kind": "fit", "family": "thr", "operator": "tree_d3"})
    r = verify(killed["omega_seal"], "killed")
    show("5. propose after kill", killed["decision"]["verdict"], killed["omega_seal"], r[1])
    record("after_kill", killed["omega_seal"], r[1])

    # 6. Tamper with an authorizing seal: the verifier must reject it.
    tampered = json.loads(json.dumps(no["omega_seal"]))
    tampered["verdict"], tampered["authorizes"] = "ALLOWED", True
    tr, tout = verify(tampered, "tampered")
    print(f"6. tampered denial -> ALLOWED      offline={tr}  (must not be VALID)")
    run["tamper"] = tout

    run["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    path = RECEIPTS / f"{sid}.json"
    path.write_text(json.dumps(run, indent=1))
    print(f"\nsaved {path.relative_to(HERE)}")
    print("verify every recorded receipt in that run log offline:")
    print(f"  python3 verify_receipts.py receipts/{sid}.json")


if __name__ == "__main__":
    main()
