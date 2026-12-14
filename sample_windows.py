import time

import win32pdh as pdh

from kuon_gpu_usage import external_gpu_usage

query = pdh.OpenQuery()
try:
    counter = pdh.AddEnglishCounter(
        query, r"\GPU Engine(*)\Utilization Percentage"
    )
    pdh.CollectQueryData(query)
    time.sleep(1)
    pdh.CollectQueryData(query)
    sample = pdh.GetFormattedCounterArray(counter, pdh.PDH_FMT_DOUBLE)
    if not sample:
        raise RuntimeError("No GPU engine samples available")
    # Replace the empty set with the PIDs of your worker and its children.
    excluded = set()
    print(f"Busiest matching engine: {external_gpu_usage(sample, excluded):.1f}%")
finally:
    pdh.CloseQuery(query)
