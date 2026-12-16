🌐 [Türkçe](TR-Deneyleri-Yeniden-Uretme) · **English**

# Reproducing Experiments

This page explains how to re-run the experiments that the reports in the repository rely on: entry points and their arguments, seed rules, where outputs are written, the workflow of the comparison protocol, the independent verification scripts and the 0.2 measurement scripts. Command forms are taken from the argument parsers and docstrings of the source files. What was actually run while writing this wiki is stated separately: the quick experiment suite and the summary table, and the core and comparison tests. Full experiments take hours on a multi-core machine, and some of them depend on files that are not in the repository. The results are simulation measurements of a research prototype (TRL 3); their interpretation is on the [[Results and Evaluation|EN-Results-and-Evaluation]] page.

## Before you start

- All commands are run from the repository root. Installation: [[Installation and Testing|EN-Installation-and-Testing]].
- **Do not overwrite the stored results.** Most runners write under `results/…` by default and reuse or overwrite existing files. When reproducing, pass an empty folder with `--out` (`yeniden/…` in the examples below). The comparison runner's output path is fixed; run it in a separate copy of the repository.
- On Windows, set `PYTHONIOENCODING=utf-8` for Turkish output. The comparison runs were done with `PYTHONDONTWRITEBYTECODE=1` (protocol Appendix C-16).
- The runners use a process pool via `ProcessPoolExecutor`; the number of workers directly affects memory and run time. The comparison runner and some of the arms set `OMP_NUM_THREADS` and similar variables to 1 (one thread per process).

## Seed rules

Under specification Section 15.5, parameters are chosen on development seeds, testing is done on separate seeds, and test seeds are run once. The seed sets are fixed in code; several runners reject a seed that does not match the phase (`envelope_dyn_exp._check_seed`, `src/comparison/seeds.py`).

| Set | Seeds | Used by |
|---|---|---|
| Development | 1000–1003 | Parameter selection (`results/dev_tuning/`), `coverage`, `lift_bounds`, `search_arm_exp dev`, `envelope_dyn_exp dev`, the development phase of the comparison, `experiments/v02-measurements/p4_synthetic.py` |
| Main test | 2000–2004 | `nra.experiments` (`TEST_SEEDS`); the figures in the simulation report |
| Search-arm test | 3000–3004 | `search_arm_exp test` |
| Envelope-update test | 4000–4004 | `envelope_dyn_exp test`, `experiments/independent-checks/verify_envdyn_merges.py` |
| Unit tests | Outside the reserved sets (simulation report: in the range 3001–7003) | `tests/` |
| Comparison: smoke | 801–803 | `src/comparison/smoke/` (not results) |
| Comparison: unit | 810–829 | `src/comparison/tests/` |
| Comparison: new test | 9000–9009 (once); reserve 9100–9109 | The test phase of the comparison |

The comparison protocol does not use already-seen seeds (2000–2004, 3000–3004, 4000–4004); only 2000 is used, for an exact reproduction of two stored results, to confirm that the setup is built correctly.

## Main experiment suite: `nra.experiments`

[`src/nra/experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py), the experiments of specification Section 15.

```bash
python -m nra.experiments --out yeniden/run_full --workers 8
python -m nra.experiments --out yeniden/quick --quick --workers 4
python -m nra.experiments --out yeniden/hops --suite hops
python -m nra.report yeniden/run_full > yeniden/run_full/summary.md
```

| Argument | Meaning |
|---|---|
| `--out` | Output folder (`<job>.json` for each job, plus `meta.json` and `progress.log`) |
| `--quick` | Short version: one seed (2000), 4 jobs (constructed 100 and 1,000 concepts, learning with 3,000 encounters in 100 categories, retention of old knowledge) |
| `--workers` | Number of processes; if omitted, the number of CPUs minus 2 |
| `--only` | Comma-separated job types, for example `constructed,learned` |
| `--suite hops` | Only the two hop counts (constructed graphs) |

Jobs in the full suite: constructed graphs with N ∈ {100, 1,000, 10,000} concepts × 5 seeds; learned graphs with 10,000 encounters in 100 categories × 5 seeds and 40,000 encounters in 1,000 categories × 3 seeds; retention of old knowledge × 3 seeds. The outputs used in the report are under `results/run_full/` (including `summary.md`) and `results/hops_merged/`. [`src/nra/report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py) writes summary tables as Markdown from the job JSON files in a folder.

**Tried for this wiki:** `--quick --workers 4` finished the 4 jobs into an empty folder in about 1 minute; the constructed-graph table in the `nra.report` summary matched the structure of the seed-2000 values in the stored `results/run_full/summary.md` (for example, at 1,000 concepts, equivalence 1.0000 and V_total 82.2; the protocol's setup check also expects the value 82.2 for seed 2000).

Run time: according to the simulation report, learned-graph runs with 20 jobs in parallel took 120–210 s at 100 categories and 200–560 s at 1,000 categories. The run time of the full suite was not measured for this wiki; choose the number of workers according to your machine's cores and memory.

### Other `results/` folders

| Folder | How it was produced |
|---|---|
| `results/oracle/` | `python results/oracle/oracle_script.py <N> <seed>` — oracle-bound diagnosis (the file's own argument format) |
| `results/dev_tuning/` | Parameter grids on development seeds; the scripts are inside the folder (`dev2.py`, `agg.py`); summary in `summary.txt` |

The scripts in these two folders were not run for this wiki.

## Separate experimental arms

These arms do not change the production path. The command forms were verified against the argument parsers (`--help`); the runs themselves were not repeated for this wiki.

### Lift lower confidence bound

```bash
python -m nra.coverage --out yeniden/coverage --seeds 1000 1001 1002 1003
python -m nra.lift_bounds --out yeniden/lift_bounds --seeds 1000 1001 1002 1003
```

Both accept an optional `--scenes`; the number of workers equals the number of seeds. They are run only on development worlds. Stored outputs: `results/coverage/`, `results/lift_bounds/`. According to the stored logs, each seed took about 150–170 s.

### Search-core arm

```bash
python -m nra.search_arm_exp dev  --out yeniden/search_arm --workers 16
python -m nra.search_arm_exp test --out yeniden/search_arm --workers 16
python -m nra.search_arm_exp seen --out yeniden/search_arm --workers 16
python -m nra.search_arm_exp test --out yeniden/search_arm --arms dive
```

- `dev`: selects the number of partitions G (8 … 128) and the batch size b (2, 4, 8) on development seeds; the choice is written to `frozen_choices.json`.
- `test` (3000–3004) and `seen` (2000–2004): read `frozen_choices.json` from the same folder; `dev` must have been run first. Output: `<phase>_rows.json`, `<phase>_summary.md` (suffix `_dive` for `--arms dive`).
- Stored choice: `results/search_arm/frozen_choices.json`.

### Envelope-update arm

```bash
python -m nra.envelope_dyn_exp dev  --out yeniden/envelope_dyn --workers 10
python -m nra.envelope_dyn_exp test --out yeniden/envelope_dyn --workers 10
```

- Reads the search arm's frozen choice (`G`, `b`) from `search_arm/frozen_choices.json`, a **sibling** of the `--out` folder. In the example above this means `yeniden/search_arm/frozen_choices.json`; the search arm must have been run first under the same parent folder (or the stored file must be copied there).
- `dev` (1000–1003): measures three policies and writes the choice to `frozen_choice.json`; refuses to run if the file already exists.
- `test` (4000–4004): reads `frozen_choice.json` and writes `test_verdict.json`; refuses to run if `test_rows.json` already exists ("test seeds are run once").
- Setups: S1 (constructed graph, N ∈ {1,000, 10,000}) and S2 (graph learned from scratch). According to the stored logs, each of the 10,000-concept S1 jobs took about 930–1,060 s.

## Comparison protocol (`src/comparison/`)

Protocol: [`src/comparison/PROTOCOL.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/PROTOCOL.md) (approved on 16 November 2026). Report: [`docs/reports/comparison-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/comparison-report.tr.md). Arms: NRA-Ü (the production box envelope, level by level), NRA-D (tight envelope, best 8 branches per round), exhaustive search, COBWEB/CLASSIT, HNSW, COBWEB/CLASSIT + HNSW. Learning streams: 100 categories and 10,000 encounters; 1,000 categories and 40,000 encounters.

### Rebuilding the report from stored results

This is the shortest path; it runs no experiments and reads the stored raw files:

```bash
python -m pytest src/comparison/tests -q   # 22 unit tests
python -m comparison.analysis                 # results/comparison/test/summary.json and summary.md
python -m comparison.audit                # independent recomputation → test/independent_audit.json
python -m comparison.write_report              # comparison-report.tr.md
```

Caveats:

- These three scripts **overwrite** files in the repository (`summary.json`, `experiments/independent-checks.json` and the report). To see changes, take a copy first or work in a separate copy of the repository.
- `rapor_yaz` writes the report to the repository **root** (`comparison-report.tr.md`), whereas the copy in the repository is under `docs/`.
- `audit.py` recomputes the main figures from the raw per-seed files without using the analysis code, and checks the discipline conditions (seeds, failed jobs, freeze time, file hashes). According to the report's record, 276 checks found no discrepancy.
- The comparison unit tests gave `22 passed` (about 20 s) while this wiki was being written. `analiz`, `denetim` and `rapor_yaz` were not run for this wiki because they modify repository files.

### Running the experiments from scratch

Runner: [`src/comparison/run.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/run.py) and its continuation [`run2.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/run2.py). Each job writes one JSON file; an existing file is not re-run (it resumes where it left off). Outputs are always written under `results/comparison/<phase>/`. The number of workers is set with the `KARS_ISCI` environment variable (default 14).

The steps from the docstrings, in protocol order:

```bash
python -m comparison.run dogrula                                  # setup check (seed 2000)
python -m comparison.run arama-nra    gelistirme
python -m comparison.run arama-hnsw1  gelistirme
python -m comparison.run arama-hnsw2  gelistirme
python -m comparison.run ogrenme-nra  gelistirme <K> <n_enc>
python -m comparison.run cobweb1      gelistirme <K> <n_enc>
python -m comparison.run cobweb2      gelistirme <K> <n_enc>
python -m comparison.run on-sec
python -m comparison.run birlesim     gelistirme <K> <n_enc>
python -m comparison.run dondur
python -m comparison.run arama-nra    sinama
python -m comparison.run sinama-hnsw
python -m comparison.run ogrenme-nra  sinama <K> <n_enc>
python -m comparison.run birlesim     sinama <K> <n_enc>
python -m comparison.run cobweb-ek    sinama <K> <n_enc>
```

(`gelistirme` = development phase, `sinama` = test phase.) The `<K> <n_enc>` pairs are the protocol's two streams: `100 10000` and `1000 40000`. There is also a `cobweb-ek-izgara` step (an additional COBWEB grid during development).

Things to know:

- **The combination step reads NRA's saved states.** The learning job saves these states as `results/comparison/<phase>/durum/*.pkl`; these files are not in the repository. To re-run the combination alongside the stored results, the `ogrenme-nra` step of the same phase must be run first. Because the job is skipped if the learning JSON already exists, you must remove that job's JSON from the copy of the repository to regenerate the state.
- **`dondur` runs once.** If `results/comparison/frozen_choices.json` exists, it stops with the error "dondurulmuş seçimler değiştirilemez" ("frozen choices cannot be changed"). The file also contains SHA-256 hashes of the `src/nra/` and `src/comparison/` sources; because the 0.2 extensions were added under `src/nra/` later, the hashes of the current sources may not match those at freeze time. This was not compared for this wiki.
- **Run time.** The protocol's estimated total run time is about 2.5–4 hours on a machine with 16 cores and 64 GB of memory. According to the stored test logs, with 5 workers, NRA learning jobs took about 70 s per seed at 100 categories and 110–160 s at 1,000 categories; combination jobs took 270–320 s at 100 categories.
- The cross-check (`src/comparison/crosscheck/`) needs optional packages; see [[Installation and Testing|EN-Installation-and-Testing]].

## Independent verification scripts (`experiments/independent-checks/`)

Scripts that recompute the reports' claims with separately written code. They are run directly as files (`python experiments/independent-checks/<script>.py …`) and write their results as `out_*.json` **into their own folder**; run them in a copy of the repository to avoid overwriting the stored outputs. The argument forms below are taken from the scripts' docstrings; the scripts were not run for this wiki.

| Script | Arguments | What it checks |
|---|---|---|
| `verify_nra.py` | `repro <type> <N> <seed> [n_enc]` · `size <N> <seed>` · `dag` · `alpha` | Reproduction of a stored experiment JSON with the current code; independent evidence + independent exhaustive search + hop counting; single counting in a multi-parent DAG (INV-7); growth exponents |
| `verify_owner.py` | — | Canonical owner in a multi-element `M` |
| `verify_envelope.py`, `verify_envelope2.py`, `verify_envelope3.py` | `<N> <seed>` or `alpha` (v3) | Envelope tightness and safety of the functional envelope |
| `verify_hybrid.py`, `verify_hybrid_order.py`, `verify_bestfirst_budget.py` | `<N> <seed>` or `table` | Search-order comparisons and the budgeted regime |
| `verify_search_arm.py`, `compare_search_arm.py`, `verify_dive.py` | `<N> <seed>` | Results of the search-core arm |
| `verify_envelope_dyn.py` | `verdict` · `repro S1\|S2 <N> <seed>` · `s1 <N> <seed> [n_enc]` · `s2 <seed> [n_enc]` | Verdict and reproduction of the envelope-update arm |
| `verify_envdyn_merges.py` | `[seeds]` (default 4000–4004) | Number of merges in the test runs |
| `verify_lift_bounds.py` | `abc` · `D <seed>` | Lift bounds |
| `lift_coverage.py`, `lift_bounds_preview.py`, `verify_selection.py` | — | Coverage pre-checks, selection |
| `verify_scene_counts.py` | `<seed>` | Scene counters (measurement for draft 14.9) |
| `verify_comparison_matching.py` | `[workers] [K] [n_enc] [yalniz_nra]` | The comparison's mapping rule (development seeds only) |
| `verify_comparison_root_lock.py`, `verify_comparison_selection.py` | — | The comparison's root lock and selection rule |

## 0.2 measurements (`experiments/v02-measurements/`)

Measurements of the 0.2 improvement package (P1–P6). The acceptance criteria and the SHA-256 hashes of the development/test sets were written to [`STAGE0_freeze.json`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/STAGE0_freeze.json) before measurement. The scripts do not touch the live camera memory; they write their results inside the folder. Not run for this wiki.

| Script | Arguments | Data required | Output |
|---|---|---|---|
| `p4_synthetic.py` | `<K> <n_enc> [seeds]` (1000–1003 only) | None (synthetic world) | `p4_sentetik_<K>.json` |
| `multi_object_generate.py` | `<output.npz> [BASE]` (0: development, 7: test) | ResNet-50 weights | `cok_nesne*.npz` |
| `multi_object_exam.py` | `<npz> <output>` | `cok_nesne*.npz` | Test result |
| `measure.py` | `gelistirme\|sinama [arms]` | `phone_regression.npz` and `cok_nesne*.npz` | `olc_<phase>.json` |
| `measure_demo.py` | `<npz>` | `cok_nesne*.npz` | The application's combined answer, 0.1.0 and 0.2 arms |
| `p1_pre_measurement.py`, `nra2048_measurement.py`, `nra2048_second_round.py`, `sample_memory_measurement.py` | — | `phone_regression.npz` (and some also `cok_nesne*.npz`) | JSON and logs |
| `calibration_wide.py` | `<proxy_showings.npz> <output folder>` | Proxy showings | Calibration at 128 and 256 dimensions |
| `summary.py` | stdin | Output of `measure.py` | Short lines |

The private phone recording (`apps/webcam-demo/test_data/phone_regression.npz`) and `cok_nesne*.npz` are not in the repository. The synthetic object files can be regenerated with `multi_object_generate.py` (ResNet weights are required); whether a regenerated file matches the hashes in `STAGE0_freeze.json` has not been tested. Measurements that depend on the phone recording cannot be reproduced without it. According to its docstring, the 1,000-category run of `p4_synthetic.py` took 141 s with 0.1.0 and 806 s with P4 on.

## Summary of outputs

| Experiment | Stored output | Report |
|---|---|---|
| Main suite | `results/run_full/`, `results/hops_merged/` | [Simulation report](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.1-simulation-report.tr.md) |
| Oracle, development grids | `results/oracle/`, `results/dev_tuning/` | Simulation report |
| Lift bound | `results/coverage/`, `results/lift_bounds/` | Simulation report |
| Search and envelope-update arms | `results/search_arm/`, `results/envelope_dyn/` | Simulation report |
| Comparison | `results/comparison/` | [Comparison report](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/comparison-report.tr.md) |
| Independent verification | `experiments/independent-checks/out_*.json` | Simulation and comparison reports |
| 0.2 measurements | `experiments/v02-measurements/*.json`, `*.log` | [Improvement proposal](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.2-improvement-proposal.tr.md) |
| Test outputs | `docs/management-review/test-output-pytest.txt`, `test-output-unittest.txt` | [Evidence register](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/management-review/NRA_EVIDENCE_REGISTER.md) |

(The linked reports are in Turkish.)

## See also

- [[Installation and Testing|EN-Installation-and-Testing]] — dependencies, tests, files not in the repository
- [[Code Guide|EN-Code-Guide]] — what each module and script does
- [[Results and Evaluation|EN-Results-and-Evaluation]] — measured results
- [[Specification and Invariants|EN-Specification-and-Invariants]] — the Section 15.5 seed rule and the approval rule
- [[Status and Limitations|EN-Status-and-Limitations]]
- [[References|EN-References]]
- [[Home|EN-Home]]
