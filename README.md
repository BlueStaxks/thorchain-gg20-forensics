# THORChain GG20 threshold-signature incident (May 2026): report and verification code

This repository holds the final report on the May 2026 THORChain vault drain and every script that produced or re-checked a number in it, so that anyone can verify the results.

**Report:** [`report/THORChain_GG20_final_report.pdf`](report/THORChain_GG20_final_report.pdf)
"The THORChain GG20 Threshold-Signature Incident and the Limits of Failure-Based Detection", Hyeongrae Jo, final report, 11 December 2026.

## What the report claims

In May 2026 a newly churned validator drained about $10.7M from a GG20 threshold-signature vault after 864 signing failures over about two and a half days. The published analyses name "failures concentrated on one validator" as the early-warning signal. The report reconstructs the attack from the public incident reports and the deployed code (thornode v3.18.0, tss-lib v0.1.6) and shows that this signal depends heavily on how the attacker combines the leaked residues:

| Attacker | Failures needed | Where |
|---|---|---|
| Chinese remainder theorem, waiting for one identical signing set to recur 16 times (fits the reported 864) | about 16 / p_max, mean 847 at κ = 6 | §4.3, §4.4, Table 6 |
| Same, but steering the set when the attacker is leader | 24 to 265 | §4.3, Table 6 |
| Lattice reduction (hidden number problem) across different sets | 26 to 31 | §4.1.2, §4.5 |
| Lattice with two or three primes leaked per MtA run | 9 to 16 | §4.5 |

Nothing here touches a live network. All scripts are self-contained simulations of the signer-selection model and of the arithmetic of the attack, on randomly generated keys.

## Layout

```
report/              final report (PDF)
simulations/         scripts behind the numbers in the report text and tables
  earlier_models/    first versions of the model, superseded, kept for the record
figures/             data generation and drawing code for Figures 1 to 7
  data/              JSON written by fig_data.py
  png/               figures as used in the report
independent_check/   a second implementation written from scratch to re-check the report
```

## Which script backs which part of the report

| Report | Claim | Script | Saved output |
|---|---|---|---|
| §3.3, §4.1.1 | 17 primes in 65537..65657, product 273 bits, 16 smallest exceed q; C(17,11) = 12,376; 16n = 288; 864 / 60 h = 14.4 per hour | `independent_check/arith.py` | `independent_check/results.txt` |
| §3.4 | Residue recovery at real size (2048-bit N) with a = N/m for one, two, three primes | `simulations/v5_claims_check.py recover` | printed |
| §4.1.2, Fig. 3 | LLL recovers x_B from d samples: d = 15 never, d = 16 sometimes, d ≥ 17 always | `simulations/lattice_hnp_check.py`, `figures/fig_data.py lll`, `independent_check/lll.py` | `figures/data/lll.json`, `results.txt` |
| §4.1.2, §4.5 | Two primes per run need d = 9, three need d = 6; fixed prime 65537 | `simulations/v5_claims_check.py lattice`, `independent_check/lll.py` | `simulations/v5_claims_check_results.txt` |
| §4.2, Fig. 4 | Signing-set distribution and p_max for each jitter κ (0.668, 0.057, 0.0174 at κ = 0, 4, 6) | `simulations/sec4_recurrence_check.py`, `figures/fig_data.py sets`, `independent_check/sim.py pmax` | `figures/data/sets.json`, `results.txt` |
| §4.3, Eq. (38), Fig. 5 | Failures needed by CRT, CRT with leader steering, and lattice, for κ = 0..8 (300 runs each; 24, 268, 878 for CRT at κ = 0, 4, 6) | `simulations/sec4_unified_model.py`, `figures/fig_data.py sec4` | `simulations/sec4_unified_results.json`, `figures/data/sec4.json` |
| §4.3, §4.4, Table 6 | κ = 6 CRT mean 847 ± 3 over 3,000 runs (p10 to p90 631 to 1,068); n = 19 about 860 | `independent_check/crt6.py` | `results.txt` |
| §4.4, Table 6 | Random response order: CRT about 60,000, lattice about 27; n = 19 check; how the CRT attacker's failures are spent (about 526 distinct sets, 73% seen once) | `simulations/sec4_extra_runs.py`, `simulations/sec4_recurrence_check.py`, `simulations/lattice_attacker_count.py`, `independent_check/sim.py random` | printed, `results.txt` |
| §4.4, Fig. 6 | One κ = 6 session sequence: CRT finishes at 861, lattice at 30 | `figures/fig_data.py traj` | `figures/data/traj.json` |
| §4.5, Fig. 7 | Lattice variants against κ: 17 primes 26 to 31, two primes 13 to 16, three primes 9 to 11, single prime 31, 106, about 1,600, never at κ = 6, 2, 1, 0 | `simulations/v5_claims_check.py fail`, `figures/fig_data.py fail`, `independent_check/sim.py grid` | `v5_claims_check_results.txt`, `figures/data/fail.json`, `results.txt` |

Figures 1 (attack overview) and 2 (MtA message flow) are diagrams drawn by `figures/figs.py` without data; Figures 3 to 7 are drawn from the JSON in `figures/data/`.

In the scripts the response-order jitter is sometimes named `sigma`; the report calls it κ.

`simulations/earlier_models/` holds the first versions of the model (`sec6_code_grounded_model.py`, `sec4_grid_run.py`). The final report does not quote their numbers. `sec4_unified_model.py` replaced them.

## Reproducing

Python 3.10 or newer. The scripts in `independent_check/` need only NumPy (`lll.py` and `arith.py` need nothing beyond the standard library). The lattice scripts in `simulations/` and `figures/fig_data.py lll|fail` need [fpylll](https://github.com/fplll/fpylll).

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

All seeds are fixed in the scripts, so the saved outputs come out again exactly (timings aside). Approximate run times on one laptop core are given.

```bash
cd simulations
python sec4_unified_model.py          # 15 s, rewrites sec4_unified_results.json (byte-identical)
python sec4_recurrence_check.py       # 25 s
python sec4_extra_runs.py             # 5 s
python lattice_attacker_count.py      # 1 s
python lattice_hnp_check.py           # 5 s, fpylll
python v5_claims_check.py lattice     # 3 s, fpylll
python v5_claims_check.py fail        # 16 s, fpylll
python v5_claims_check.py recover     # 20 s

cd ../figures
for p in lll sets sec4 traj fail; do python fig_data.py $p data/$p.json; done   # 1 min, byte-identical JSON
python figs.py data png               # byte-identical on rerun

cd ../independent_check
python arith.py
python sim.py pmax
python sim.py grid 1 300              # seed 1, 300 runs per κ
python sim.py random 1 100
python crt6.py                        # 10 s
python lll.py                         # pure-Python LLL, 10 to 15 minutes on 3 cores
```

`independent_check/results.txt` records the output of the independent pass. It was run against the previous draft of the report, and the differences it found are corrected in the final version: the κ = 6 CRT mean is quoted as 847 (3,000 runs) next to the 300-run value 878 of Fig. 5, the n = 19 value is about 860, and 16 / 0.057 is 281.

## The model in one paragraph

A vault has n = 18 members, the attacker A and 17 honest validators. A signing session is run by a leader, uniform over the members, together with the first t = ⌈2n/3⌉ − 1 = 11 members to answer. A always answers first; honest validator j answers at time j + κ·N(0, 1), so κ = 0 is a fixed order and large κ is a random order. Each failed session leaks one residue of w_j = λ_j·x_j per honest participant, and λ_j depends on the signing set. A CRT attacker therefore needs 16 sessions with one identical set; a lattice attacker needs 17 sessions with each validator under any sets. The sources for this model in thornode v3.18.0 and tss-lib v0.1.6 are listed in Table 5 of the report.

## Sources

The incident facts (dates, 864 failures, about 2.5 days, about $10.7M, the 17-prime modulus) come from the THORChain incident reports and the independent analyses cited in the report's reference list.
