# Kuon GPU Usage

**How busy is the GPU if you leave your own worker out?** This small Python
utility aggregates Windows GPU Engine samples while excluding a set of process
IDs. It is useful when a background job shares a machine with interactive apps.

The calculation uses only the Python standard library. The optional live example
uses Windows and `pywin32`. Nothing here starts or stops other processes.

## Example

Save [kuon_gpu_usage.py](kuon_gpu_usage.py) alongside your script, or run this
example from the checkout.

```python
from kuon_gpu_usage import external_gpu_usage

sample = {
    "pid_10_luid_0x00000000_0x00000001_phys_0_eng_0_engtype_3D": 55,
    "pid_11_luid_0x00000000_0x00000001_phys_0_eng_0_engtype_3D": 10,
    "pid_20_luid_0x00000000_0x00000001_phys_0_eng_0_engtype_3D": 12,
    "pid_30_luid_0x00000000_0x00000001_phys_0_eng_0_engtype_3D": 8,
    "pid_40_luid_0x00000000_0x00000001_phys_0_eng_1_engtype_Compute_0": 15,
}

assert external_gpu_usage(sample, set()) == 85
assert external_gpu_usage(sample, {10, 11}) == 20
```

These are synthetic readings. After excluding worker 10 and child 11, the
3D engine has 12 + 8 = 20% activity. A second engine has 15%. The function
returns the busier engine's 20%. Adding percentages across engines would give
a misleading 35%.

## Try it

Using Python 3.11 or newer, run the offline test suite on any platform.

```sh
python -m unittest -v test_gpu_usage
```

On Windows, with `pywin32` installed in the active Python environment, run
[the one-second sampling example](sample_windows.py).

```powershell
python sample_windows.py
```

The example initially includes every process. Set `excluded` to a set of integer
PIDs to exclude your worker. Supply child PIDs separately and refresh them
when processes exit or restart.

## Interpreting the result

- Pass one fresh mapping of instance names to finite numeric percentages.
  The function groups contributions by the engine key between the PID and
  `_engtype_`. It clamps negative contributions to zero and caps the result at 100.
- A selected counter with NaN or either infinity raises `ValueError`. Discard the invalid reading and take a fresh sample. Excluded processes and unselected engines are skipped before numeric conversion.
- Engine names match the substrings 3D, Compute, CUDA or Graphics, or the exact
  name VR, case-insensitively. Copy and video engines are normally excluded.
- The result is the maximum across matching engines and adapters. It cannot
  tell you how much VRAM is free, which GPU is busiest, or whether a job can run.
- Empty input, unrecognized names and fully excluded workloads all yield zero.
  Verify sample availability and counter names before interpreting zero as idle.
  Keep collection errors separate from valid readings. Avoid using this value
  as the sole condition for scheduling work.

## 日本語

WindowsのGPU使用率から、指定したプロセスの寄与を除いて集計します。
同じエンジンの値を足し、最も使用率が高いエンジンの値を返します。
子プロセスも除く場合は、そのPIDも指定してください。

サンプルが空の場合や、対象エンジンが見つからない場合も結果は0になります。
空きVRAMやジョブの起動可否は別途確認してください。
集計対象の値がNaNや無限大なら `ValueError` になります。計測し直し、無効な値を空き時間として扱わないでください。

Issues with minimal synthetic examples are welcome. Keep machine details and
process lists private. Prepared with AI assistance. [MIT License](LICENSE).
