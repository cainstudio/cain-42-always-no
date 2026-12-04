# What backs this repository

| Element | Where it comes from |
|---|---|
| The rule "every recorded decision carries an OMEGA SEAL; `authorizes=true` only for an unqualified YES; redeemable once before `expires_at`" | `GET https://cainstudio.online/fabric/omega-seal` |
| Live decision path | `POST /fabric/omega-seal/lab/propose` → sealed decision; `POST /execute` → redeem; `POST /kill` → sealed NO |
| Standalone verifier | `verify_omega_seal.py`, published at `/proof/bundle/omega-seal/`, vendored here unmodified |
| Pinned key | `pinned-keys.json`, copied from `/fabric/omega-seal` on 2026-12-04 |
| Adversarial boundary evidence (27/27 cases, 0 unauthorized effects; 0 effects after kill) | [`e102-persistent-organism-2026-11-19`](https://github.com/cainstudio/cain-42-rsi-evidence/tree/main/bundles/e102-persistent-organism-2026-11-19) |
| PBFT-notarized evidence heads (3-of-4) | [`cain-42-pbft-cluster`](https://github.com/cainstudio/cain-42-pbft-cluster) |
| Competitive position, including what CAIN cannot claim | [`cain-42-competitive-landscape`](https://github.com/cainstudio/cain-42-competitive-landscape) |

The run log is a point-in-time recording; the seals in it can be re-verified later, and the YES ones will report `EXPIRED_AUTHENTIC` rather than `VALID`. That is the correct behaviour, not a failure.
