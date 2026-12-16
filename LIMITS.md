# Limits — read before citing this demo

- **The key is vendor-generated.** `pinned-keys.json` pins CAIN-42's gateway decision key. It proves integrity and authorship by that key, not third-party identity. No CA, no external attestation.
- **The seal is valid for 30 seconds.** A recorded YES verifies as `EXPIRED_AUTHENTIC` after the window. That is authentic, but no longer redeemable. Recorded NO seals stay `VALID` (they never authorized anything).
- **Single use needs the ledger.** Offline verification cannot know whether a seal was spent. Only `POST /fabric/omega-seal/redeem` can.
- **The lab is constructed.** The E157 sweep organism runs on constructed task families (`conj3`, `thr`, `parity3`, `dnf2`, `tree3`, `interval`); the fit effect is a score on one constructed task, not a customer workload.
- **The lab has rules:** per-session budget 40 fits; a promotion requires an **executed** fit scoring **≥ 0.75**; demo tenants and records are pruned after about an hour; 60 requests/minute per IP.
- **The demo is not a security audit.** It exercises the decision and receipt path. It does not prove the boundary is unbreakable, the cluster is independent, or the model is intelligent.
- **No customer, no revenue claim, no AGI.** External verification of CAIN-42: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine; run output not public yet). AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.
