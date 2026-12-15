import unittest

from kuon_gpu_usage import external_gpu_usage


def instance(pid, engine=0, kind="3D", adapter=1):
    return f"pid_{pid}_luid_0x00000000_0x{adapter:08x}_phys_0_eng_{engine}_engtype_{kind}"


class EngineUsageTests(unittest.TestCase):
    def test_simultaneous_workloads(self):
        sample = {
            instance(10): 55.0,  # worker
            instance(11): 10.0,  # worker child
            instance(20): 12.0,
            instance(30): 8.0,
            instance(40, 1, "Compute_0"): 15.0,
        }
        self.assertEqual(external_gpu_usage(sample, set()), 85.0)
        self.assertEqual(external_gpu_usage(sample, {10, 11}), 20.0)
        self.assertEqual(external_gpu_usage(sample, {10, 11, 20, 30}), 15.0)

    def test_same_engine_index_on_separate_adapters(self):
        sample = {instance(1): 21, instance(2, adapter=2): 49}
        self.assertEqual(external_gpu_usage(sample, set()), 49)

    def test_pid_is_matched_as_an_integer(self):
        sample = {instance(1): 40, instance(12): 12.5}
        self.assertEqual(external_gpu_usage(sample, {1}), 12.5)

    def test_all_workers_excluded(self):
        self.assertEqual(external_gpu_usage({instance(7): 54}, {7}), 0)

    def test_included_engine_types(self):
        for kind in ("3D", "Compute_0", "CUDA", "graphics", "VR"):
            with self.subTest(kind=kind):
                self.assertEqual(external_gpu_usage({instance(1, kind=kind): 7}, set()), 7)

    def test_video_and_copy_engines_ignored(self):
        for kind in ("Copy", "VideoDecode", "VideoEncode"):
            with self.subTest(kind=kind):
                self.assertEqual(external_gpu_usage({instance(1, kind=kind): 95}, set()), 0)

    def test_clamps_the_sum(self):
        self.assertEqual(external_gpu_usage({instance(1): 65, instance(2): 40}, set()), 100)

    def test_negative_samples_do_not_cancel_work(self):
        self.assertEqual(external_gpu_usage({instance(1): -10, instance(2): 13}, set()), 13)

    def test_empty_or_unrecognized_input_returns_zero(self):
        self.assertEqual(external_gpu_usage({}, set()), 0)
        self.assertEqual(external_gpu_usage({"_Total": 90}, set()), 0)

    def test_rejects_nonfinite_values_on_included_engines(self):
        for value in (float("nan"), float("inf"), float("-inf"), "NaN", "1e999"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                external_gpu_usage({instance(1): 20, instance(2): value}, set())

    def test_ignores_invalid_samples_outside_the_selection(self):
        sample = {
            instance(1): float("inf"),
            instance(2, kind="VideoDecode"): float("nan"),
            instance(3): 4.5,
        }
        self.assertEqual(external_gpu_usage(sample, {1}), 4.5)

    def test_validate_even_after_a_full_engine(self):
        for invalid in (float("nan"), float("inf"), float("-inf")):
            first = "pid_7_0_engtype_3D"
            with self.assertRaises(ValueError):
                external_gpu_usage({first: 100, "pid_7_1_engtype_3D": invalid}, set())
            other = {first: 100, "pid_8_1_engtype_3D": invalid}
            self.assertEqual(external_gpu_usage(other, {8}), 100)

    def test_saturation_does_not_hide_a_bad_sample(self):
        for kind in ("3D", "CUDA", "VR", "compute_0", "GRAPHICS"):
            sample = {instance(1): 100, instance(2, 1, kind): "-Infinity"}
            for items in (sample.items(), reversed(sample.items())):
                with self.subTest(kind=kind), self.assertRaises(ValueError):
                    external_gpu_usage(dict(items), set())

    def test_selection_happens_before_parsing_values(self):
        sample = {
            "_Total": None,
            instance(10): "not sampled",
            instance(11, kind="Copy"): "not sampled",
            instance(12, kind="Compute_0"): "12.5",
            instance(13, kind="Compute_0"): -1,
            instance(14, 1): 10,
        }
        self.assertEqual(external_gpu_usage(sample, {10}), 12.5)

    def test_invalid_numeric_text_raises(self):
        with self.assertRaises(ValueError):
            external_gpu_usage({instance(7): "missing"}, set())
