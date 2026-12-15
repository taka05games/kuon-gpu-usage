import math
import re


def external_gpu_usage(values, excluded_pids):
    engines = {}
    for name, value in values.items():
        match = re.match(r'pid_(\d+)_(.+)_engtype_(.+)', name)
        if not match or int(match[1]) in excluded_pids:
            continue
        kind = match[3].lower()
        if not any(x in kind for x in ('3d', 'compute', 'cuda', 'graphics')) and kind != 'vr':
            continue
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("non-finite gpu usage value")
        key = match[2]
        engines[key] = engines.get(key, 0) + max(0, number)
    return min(100, max(engines.values(), default=0))
