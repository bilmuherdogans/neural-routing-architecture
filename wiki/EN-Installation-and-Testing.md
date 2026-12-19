🌐 [Türkçe](TR-Kurulum-ve-Testler) · **English**

# Installation and Testing

This page covers what you need to run the NRA repository, the installation steps (PowerShell and bash), downloading the weights file for the ResNet-50-eye webcam demo, and how to run the tests. The repository is a research prototype (TRL 3): dependencies are in `requirements.txt` (core) and `requirements-demo.txt` (webcam demo); the code lives under `src/` and is installed as a package through `pyproject.toml`; there is no continuous integration. Some files are intentionally not distributed (private camera data, live memory states, large intermediate states, externally installed packages); as a result, 5 of the webcam demo's 9 tests and some measurement scripts do not run without these files. Details are in the final section, "Files not in the repository".

## Requirements

| Component | What for | Note |
|---|---|---|
| Python 3.11 or later | Everything | The project was developed and tested with Python 3.13 (simulation report: "Python 3.13, numpy, scipy"). The commands on this page were tried with Python 3.13.7 |
| `numpy`, `scipy` | The `src/nra/` core, the comparison baselines, the core of the webcam demos | Required |
| `pytest` | `tests/` and `src/comparison/tests/` | For tests |
| `matplotlib` | Figure and article generators (`apps/webcam-demo/article/`, `docs/management-review/charts/`) | Only for generating figures |
| `torch`, `torchvision`, `Pillow` | The ResNet-50 eye (`apps/webcam-demo/eye.py`, `eye_server.py`, port 8766) and measurement scripts that generate images (`experiments/v02-measurements/multi_object_generate.py`) | Only for the eye demo. In the trial for this page, `torch 2.10.0+cpu` and `torchvision 0.25.0+cpu` were installed; the CPU build is sufficient |
| `resnet50-0676ba61.pth` | ResNet-50 weights | Not in the repository; the download step is below |
| `concept_formation==0.3.9`, `faiss-cpu==1.16.0` | Only for cross-checking the comparison baselines (`src/comparison/crosscheck/`) | Optional; installed under `src/comparison/_vendor/` |

The eight-feature webcam demo (`apps/webcam-demo/server.py`, port 8765) needs no external dependencies: the standard library, numpy, scipy and the `nra` package in the repository are enough.

## Installation

### PowerShell (Windows)

```powershell
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
# Only for the ResNet-50-eye demo:
python -m pip install -r requirements-demo.txt
```

### bash (Linux, macOS, Git Bash)

```bash
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
# Only for the ResNet-50-eye demo:
python -m pip install -r requirements-demo.txt
```

The code lives under `src/` (`src/nra/`, `src/comparison/`). `python -m pip install -e .` installs both packages in editable mode, so `python -m nra.…` and `python -m comparison.…` work; run commands from the repository root so that output paths such as `results/…` land in the right place. `python -m pytest` runs the core suite (`tests/`) and the comparison suite (`src/comparison/tests/`). Without the editable install the tests still run (`pyproject.toml` and `tests/conftest.py` add `src/` to the path), and the webcam demo and the experiment scripts add `src/` to `sys.path` themselves.

If output containing Turkish characters raises a code-page error in the Windows console, switch output to UTF-8:

```powershell
$env:PYTHONIOENCODING = "utf-8"
```

```bash
export PYTHONIOENCODING=utf-8
```

The comparison runs were done with `PYTHONDONTWRITEBYTECODE=1` (protocol Appendix C-16: so that nothing is written under `src/nra/__pycache__`); if you want to do the same, set this environment variable as well.

### Downloading the ResNet-50 weights

The eye demo expects the weights at `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` (`eye.py`, `WEIGHTS`). The file is torchvision's ResNet-50 weights (about 97.8 MB; source `download.pytorch.org`). `eye.py` reads the file only with `torch.load(..., weights_only=True)` and does not retrain ResNet.

PowerShell:

```powershell
New-Item -ItemType Directory -Force apps/webcam-demo\eye_model | Out-Null
Invoke-WebRequest -Uri https://download.pytorch.org/models/resnet50-0676ba61.pth -OutFile apps/webcam-demo\eye_model\resnet50-0676ba61.pth
Get-FileHash apps/webcam-demo\eye_model\resnet50-0676ba61.pth -Algorithm SHA256
```

bash:

```bash
mkdir -p apps/webcam-demo/eye_model
curl -L -o apps/webcam-demo/eye_model/resnet50-0676ba61.pth https://download.pytorch.org/models/resnet50-0676ba61.pth
sha256sum apps/webcam-demo/eye_model/resnet50-0676ba61.pth
```

torchvision puts the first eight characters of the SHA-256 hash into the weights file's name; the hash of the downloaded file should start with `0676ba61`.

The calibration file (`apps/webcam-demo/eye_calibration_v1.npz`: 64×2048 projection, centre and scale) is in the repository. This calibration was computed not from real camera data but from proxy showings generated from local sample images.

### Optional: cross-check packages

The comparison baselines (COBWEB/CLASSIT and HNSW) were written within the project; the experiment figures come from this code. The two off-the-shelf packages are used only in the `src/comparison/crosscheck/` scripts, to confirm that this code is not a weak implementation. According to the protocol's Appendix C-1 record, the packages were installed without dependencies into the `src/comparison/_vendor/` folder, not into the general Python environment. `src/comparison/__init__.py` defines this folder under the name `PAKETLER` ("cross-check only"); `check_cobweb.py` and `check_hnsw.py` prepend it to `sys.path`. No other script uses this folder.

```bash
python -m pip install --target src/comparison/_vendor --no-deps concept_formation==0.3.9 faiss-cpu==1.16.0
python src/comparison/crosscheck/check_cobweb.py
python src/comparison/crosscheck/check_hnsw.py
```

`faiss-cpu` requires `numpy` and `packaging`; according to the protocol, the dependencies of `concept_formation` (`py-search`, `munkres`) were not needed for the cross-check and were not installed. The stored cross-check results are under `results/comparison/verification/` (`crosscheck_cobweb.json`, `crosscheck_hnsw.json`).

## Tests

### Core tests

```bash
python -m pytest tests
```

- 107 tests: 95 tests for 0.1.0 and 12 tests for the 0.2 extensions (`tests/test_ext_v02.py`).
- Expected result: `107 passed`. While this wiki was being written it took about 2.5 minutes on one machine; in the management review package's record the same suite took 367 seconds (`docs/management-review/test-output-pytest.txt`). Run time varies by machine.
- Add `-q` for shorter output. A single file: `python -m pytest tests/test_invariants.py -q` (INV-1 … INV-15).

| File | What it tests |
|---|---|
| `test_invariants.py` | One test per invariant (INV-1 … INV-15) and a full check of `INDEX` promotion |
| `test_v010.py` | Provisions specific to 0.1.0 (canonical owner, single counting, multi-parent online learning, the two hop counts) |
| `test_exact_equivalence.py` | In the exact regime, the same best candidate as exhaustive search for every query |
| `test_reproducibility.py` | Same seed → same learning path, counters and costs |
| `test_components.py` | Probability model, envelope bound, lift LCB, episodic memory, three-region rule |
| `test_search_arm.py`, `test_envelope_dyn.py`, `test_lift_bounds.py` | Separate experimental arms |
| `test_ext_v02.py` | 0.2 proposals (P1–P6) |

### Unit tests for the comparison baselines

```bash
python -m pytest src/comparison/tests -q
```

22 tests (COBWEB/CLASSIT, HNSW, the converter and the common scorer; seeds 810–829). While this wiki was being written it gave `22 passed` and took about 20 seconds.

### Webcam demo tests

PowerShell:

```powershell
cd apps/webcam-demo
python -m unittest test_learning test_api test_i18n
```

bash:

```bash
cd apps/webcam-demo
python -m unittest test_learning test_api test_i18n
```

Add `-v` for verbose output. Expected result with the files in the repository:

```text
Ran 9 tests
OK (skipped=5)
```

- `test_learning.py` contains 8 tests; 4 of them are skipped without the private camera recording `test_data/phone_regression.npz` (the phone regression and 0.2 tests).
- `test_api.py` contains 1 test; it is skipped without the private camera photo `test_data/phone.jpg`. According to the test's skip message, the test runs if any JPEG image of a single object is placed there; because this test passes the image through the real ResNet model, the weights file is also required.
- The remaining 4 tests (covering synthetic single-object teaching, discrimination, indecision, bounds, save/load) passed without the weights file while this wiki was being written.
- The tests do not modify the user's memory; teachings are written to temporary folders.

## Starting the webcam demos

> **To test NRA, use the Eye demo (ResNet-50): `python eye_server.py` in `apps/webcam-demo`, or double-click `start.cmd`, then open http://localhost:8766.** The eight-number demo on port 8765 is an older experiment kept for reference; it is not the one to test with.

```bash
cd apps/webcam-demo
python eye_server.py      # ResNet-50 eye: http://localhost:8766
python server.py          # older eight-feature demo: http://localhost:8765
```

On Windows, `apps/webcam-demo\start.cmd` starts the eye server. The servers are reachable only from this computer (`127.0.0.1` and `::1`); the port can be changed with the `PORT` environment variable. Do not open the HTML file directly; open the page from the server's address. Usage: [[Webcam Demo Guide|EN-Webcam-Demo-Guide]].

## Files not in the repository

The following files are **intentionally not distributed**. Some are personal camera data, some are states created at run time, and some are large intermediate files or externally installed binary packages.

| File or folder | What | Why it is missing | Effect |
|---|---|---|---|
| `apps/webcam-demo/test_data/phone_regression.npz` | ResNet features of the recorded phone sequence (24 teachings + 1 separate query) | Private camera data | 4 webcam tests are skipped; the phone measurements under `experiments/v02-measurements/` (`measure.py`, `nra2048_*.py`, `sample_memory_measurement.py`, `p1_pre_measurement.py`) do not run |
| `apps/webcam-demo/test_data/phone.jpg` | Single-object photo | Private camera photo | `test_api.py` is skipped |
| `goz_durum.pkl`, `durum.pkl` and `*.bak` backups | Live memory states of the webcam demos | Personal working state | The demos start with an empty memory on first launch |
| `goz_ornekler.f32`, `goz_ornekler.jsonl` | Separate logging of 2048 features is off by default. | Personal camera data | `NRA_LOG_SAMPLES=1` |
| `resimler/`, `goz_resimler/` | Thumbnails of the showings | Personal photos | None; recreated through use |
| `deney_kayitlari/` | Experiment-mode logs of the eye page | Personal experiment logs | None |
| `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` | ResNet-50 weights | Large external binary file | Downloaded with the step above |
| `experiments/v02-measurements/cok_nesne.npz`, `cok_nesne_sinama.npz` | ResNet features of the 48 + 12 synthetic objects (not images) | Large intermediate data | `measure.py`, `measure_demo.py`, `multi_object_exam.py`, `p1_pre_measurement.py` do not run. Can be regenerated with `multi_object_generate.py` (ResNet weights required); the frozen hashes are in `STAGE0_freeze.json`. Whether a regenerated file matches these hashes was not tested for this wiki |
| `results/comparison/<phase>/durum/*.pkl` | NRA states saved by the comparison's learning job | Large intermediate simulation states | The combination job (`kos birlesim …`) reads these states; the learning job must be re-run first |
| `src/comparison/_vendor/` | `faiss-cpu` and `concept_formation` | Externally installed binary packages | Only the cross-check scripts are affected; installed with the step above |

General rule: the webcam demo's photos, saved features, live memory states and experiment logs, large intermediate simulation states (`*.pkl`) and externally installed binary packages are not in the repository. The stored experiment results (JSON, log and summary files under `results/`), however, are in the repository; the figures in the reports can be read from these files.

## See also

- [[Code Guide|EN-Code-Guide]] — folders and modules
- [[Reproducing Experiments|EN-Reproducing-Experiments]] — experiment commands, seeds and run times
- [[Webcam Demo Guide|EN-Webcam-Demo-Guide]] — step-by-step use of the demo
- [[Vision Eye and Memory|EN-Vision-Eye-and-Memory]] — the ResNet eye and the exemplar memory
- [[Specification and Invariants|EN-Specification-and-Invariants]] — the invariants the tests rely on
- [[FAQ|EN-FAQ]]
- [[Home|EN-Home]]
