"""Compare the same industrial facility with solar disabled and enabled. Run from any directory."""
import csv
from pathlib import Path

from opendssdirect import dss

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
MODEL = ROOT / "Microgrid_baseline.dss"
BUSES = ("MainBus", "CriticalBus", "NonCriticalBus")


def simulate(solar):
    # Compile from scratch for each case so neither time nor stored energy carries over.
    dss.Text.Command(f'Compile "{MODEL}"')
    dss.Text.Command("Edit PVSystem.PV1 Enabled=" + ("Yes" if solar else "No"))
    dss.Text.Command("Set Mode=Daily StepSize=1h Number=1")
    dss.Solution.DblHour(0)
    rows = []
    for hour in range(1, 25):
        dss.Solution.Solve()
        if not dss.Solution.Converged() or dss.Solution.DblHour() != hour:
            raise RuntimeError(f"Check solve at hour {hour}, solar={solar}")
        if abs(dss.Storages.puSOC() - 0.80) > 1e-6:
            raise RuntimeError("Battery state of charge changed during the solar comparison")
        # OpenDSS uses a negative sign for power delivered by the source.
        grid = -dss.Circuit.TotalPower()[0]
        if grid < 0:
            raise ValueError("This study assumes no exports. Separate imports from exports first.")
        row = dict(hour=hour, grid_kW=grid, pv_kW=dss.PVsystems.kW() if solar else 0.0,
                   losses_kW=dss.Circuit.Losses()[0] / 1000)
        for bus in BUSES:
            dss.Circuit.SetActiveBus(bus)
            # Magnitude of the first actual line-to-line voltage phasor, in volts.
            row[bus + "_V_AB"] = abs(complex(*dss.Bus.VLL()[:2]))
        rows.append(row)
    return rows


def daily(rows, key):
    # Each row represents one hour.
    return sum(row[key] for row in rows) * 1.0


def main():
    OUT.mkdir(exist_ok=True)
    baseline, solar = simulate(False), simulate(True)
    summaries = []
    with (OUT / "hourly.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["case", *baseline[0]])
        writer.writeheader()
        for label, rows in [("No solar", baseline), ("Solar", solar)]:
            for row in rows:
                writer.writerow(dict(case=label, **row))
            peak = max(rows, key=lambda r: r["grid_kW"])
            vmin = min(rows, key=lambda r: r["MainBus_V_AB"])
            summaries.append(dict(case=label, import_kWh=daily(rows, "grid_kW"),
                                  pv_kWh=daily(rows, "pv_kW"), losses_kWh=daily(rows, "losses_kW"),
                                  peak_import_kW=peak["grid_kW"], peak_hour=peak["hour"],
                                  min_MainBus_V_AB=vmin["MainBus_V_AB"], min_hour=vmin["hour"]))
            print(f"{label}: {daily(rows, 'grid_kW'):.2f} kWh imported, "
                  f"peak {peak['grid_kW']:.2f} kW (hour {peak['hour']}), "
                  f"minimum main bus {vmin['MainBus_V_AB']:.2f} V (hour {vmin['hour']})")
    with (OUT / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows(summaries)
    base = daily(baseline, "grid_kW")
    saved = base - daily(solar, "grid_kW")
    print(f"Decrease in imports: {saved:.2f} kWh ({100*saved/base:.2f}%)")
    print(f"PV output: {daily(solar, 'pv_kW'):.2f} kWh")
    print(f"Decrease in network losses: {daily(baseline, 'losses_kW') - daily(solar, 'losses_kW'):.2f} kWh")


if __name__ == "__main__":
    main()
