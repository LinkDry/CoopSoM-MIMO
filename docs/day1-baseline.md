# Day 1: OPV2V perception baseline

Frozen, uncompressed PointPillars Attentive Fusion, upstream OpenCOOD `31ba16025da27ffe4e336f011290dfbc66f9a1f1`. No communication. OPV2V `test-012.zip`, 128 candidate pairs, eight excluded by the default 70 m rule, 120 evaluated pairs across 16 scenes. A0 keeps ego voxels only; A1 uses both agents. Same head, paired union GT (1,862 boxes), OpenCOOD BEV IoU and global score sorting.

| Metric | A0 | A1 |
|---|---:|---:|
| AP@0.5 (%) | 78.88 | 93.02 |
| AP@0.7 (%) | 67.53 | 86.20 |
| Forward p50 / p95 (ms) | 11.40 / 12.67 | 20.80 / 22.76 |
| Peak allocated (MiB) | 237.02 | 385.42 |

Paired A1−A0: **+18.68 AP@0.7 points**, positive in 16/16 scenes. Shared allocator peak reserved: 1,410 MiB. Both use the same dual-agent CPU preparation, p50 310.81 ms. Geometry: 16 frames inspected, maximum independent-transform difference `5.68e-14`, maximum shared-box center difference `6.13e-14 m`. These are implementation checks on perfect simulator poses. Results are a limited test subset, not full OPV2V. [Manifest](../results/day1/manifest.json) · [metrics and environment](../results/day1/summary.json).

## Reproduction (Windows)

Obtain OpenCOOD at the pinned revision separately; point `COOPSOM_ASSETS` to its parent directory, outside this checkout. Use Python 3.11, PyTorch 2.11.0+cu128, NumPy 1.26.4, `spconv-cu120==2.3.6` (CPU voxelizer), `cumm-cu120==0.4.11`, Matplotlib 3.8.4, Shapely 2.0.7 and the normal LiDAR dependencies (Open3D, PyYAML, SciPy, OpenCV, numba, Cython). Install the CUDA PyTorch wheel first and pin NumPy last; the upstream Windows Cython box-overlap extension is built outside its checkout via `scripts/build_opencood_cpu.py` with MSVC. No sparse convolution CUDA kernel is called.

Get the official `pointpillar_attentive_fusion.zip` from the OpenCOOD model zoo (UCLA Box file `1621110356814`); place it in `$env:COOPSOM_ASSETS/assets`. Archive SHA1 `fa47b3573186469b3d0415e9ad8fc3d96220e869`; `latest.pth` SHA256 `f6df2f5434119392f0b3eb14dec8c2f99f15063a9058b625c06dc39de261a77c`. Use only verified publisher assets. The data script extracts the selected LiDAR/YAML members of the official archive (Box file `1621736219709`) and checks ZIP CRC on all members. It does not redistribute OpenCOOD, data, weights or compiled extensions.

```powershell
$env:COOPSOM_ASSETS = 'E:/Research/CoopSoM-MIMO-Day1'
$env:PYTHONHASHSEED = '0'
$env:PYTHONDONTWRITEBYTECODE = '1'
$py = "$env:COOPSOM_ASSETS/venv/Scripts/python.exe"
& $py scripts/build_opencood_cpu.py
& $py scripts/read_test_split.py 8
& $py scripts/day1.py --data "$env:COOPSOM_ASSETS/opv2v-test012-8per-scene" --manifest results/day1/manifest.json --out runs/day1
```
