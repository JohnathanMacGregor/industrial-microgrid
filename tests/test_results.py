"""Regression checks for the supplied one-day study. Uses only the standard library."""
import csv
import math
from pathlib import Path
import unittest


RESULTS = Path(__file__).resolve().parents[1] / "results"


def read_csv(name):
    with (RESULTS / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class TestStudyResults(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hourly = read_csv("hourly.csv")
        cls.summary = read_csv("summary.csv")

    def test_hourly_data(self):
        self.assertEqual(len(self.hourly), 48)
        for case in ("No solar", "Solar"):
            rows = [row for row in self.hourly if row["case"] == case]
            self.assertEqual([int(row["hour"]) for row in rows], list(range(1, 25)))
            for row in rows:
                self.assertGreaterEqual(float(row["grid_kW"]), 0)
                self.assertGreaterEqual(float(row["losses_kW"]), 0)
                self.assertTrue(0 <= float(row["pv_kW"]) <= 250)
                for bus in ("MainBus", "CriticalBus", "NonCriticalBus"):
                    volts = float(row[bus + "_V_AB"])
                    self.assertTrue(math.isfinite(volts) and volts > 0)

    def test_summary_matches_hourly_readings(self):
        self.assertEqual([s["case"] for s in self.summary], ["No solar", "Solar"])
        for summary in self.summary:
            rows = [r for r in self.hourly if r["case"] == summary["case"]]
            for power, energy in (("grid_kW", "import_kWh"), ("pv_kW", "pv_kWh"),
                                  ("losses_kW", "losses_kWh")):
                self.assertAlmostEqual(sum(float(r[power]) for r in rows),
                                       float(summary[energy]), places=6)
            peak = max(rows, key=lambda r: float(r["grid_kW"]))
            minimum = min(rows, key=lambda r: float(r["MainBus_V_AB"]))
            self.assertEqual(peak["hour"], summary["peak_hour"])
            self.assertEqual(minimum["hour"], summary["min_hour"])
            self.assertAlmostEqual(float(peak["grid_kW"]), float(summary["peak_import_kW"]))
            self.assertAlmostEqual(float(minimum["MainBus_V_AB"]), float(summary["min_MainBus_V_AB"]))

    def test_reference_day(self):
        expected = {
            "No solar": (7747.50, 502.21, 25.47, 586.15, 0.00),
            "Solar": (6027.68, 341.01, 18.16, 587.24, 1712.50),
        }
        metrics = ("import_kWh", "peak_import_kW", "losses_kWh", "min_MainBus_V_AB", "pv_kWh")
        self.assertEqual(len(self.summary), 2)
        for row in self.summary:
            for key, reference in zip(metrics, expected[row["case"]]):
                with self.subTest(case=row["case"], metric=key):
                    self.assertAlmostEqual(float(row[key]), reference, delta=0.01)

    def test_energy_balance(self):
        baseline, solar = self.summary
        avoided = float(baseline["import_kWh"]) - float(solar["import_kWh"])
        loss_change = float(baseline["losses_kWh"]) - float(solar["losses_kWh"])
        self.assertAlmostEqual(avoided, float(solar["pv_kWh"]) + loss_change, delta=0.02)


if __name__ == "__main__":
    unittest.main()
