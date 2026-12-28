# Industrial microgrid solar study

How much can a 250 kW solar array reduce the peak power an industrial facility draws from the grid?

In a 24-hour OpenDSS simulation, solar reduced **peak grid import by 161.20 kW (32.10%)** and **daily grid imports by 1,719.82 kWh (22.20%)**. The facility followed the same load profiles in both cases. With solar, the utility supplied its highest power at hour 19, after the inverter stopped producing.

[Technical report (PDF)](docs/technical-report.pdf) · [Electrical single-line diagram (PDF)](docs/E-001.pdf) · [Hourly data](results/hourly.csv) · [Run the study](#run-the-study)

![Grid imports fall sharply at midday with solar. The remaining peak is 341 kW at hour 19.](results/comparison.png)

## Results for one simulated day

| Measurement | Grid only | Grid with solar | Change |
| --- | ---: | ---: | ---: |
| Daily grid imports | 7,747.50 kWh | 6,027.68 kWh | −22.20% |
| Peak hourly grid import | 502.21 kW | 341.01 kW | −32.10% |
| Network energy losses | 25.47 kWh | 18.16 kWh | −28.71% |
| Minimum main bus voltage, A–B | 586.15 V | 587.24 V | +1.09 V |
| Solar generation | 0.00 kWh | 1,712.50 kWh | +1,712.50 kWh |

**Why did the peak move?** Without solar, grid imports differed by less than 0.06 kW across hours 12–14. At hour 13 the array supplied 250 kW, bringing grid import down to 251.17 kW. By hour 19, the facility still needed 340 kW. Available solar power had fallen to 25 kW, below the inverter’s 50 kW cut-out threshold. The grid supplied the entire load plus losses.

**Why did imports fall by more than solar production?** Generating power on site reduced upstream losses by 7.31 kWh. Adding those avoided losses to the 1,712.50 kWh of PV production accounts for the drop in imports to within 0.01 kWh.

[Daily results](results/summary.csv) · [Main bus voltage chart](results/voltage.png)

## Electrical model

A 13.8 kV utility feeds a 600 V bus through a 750 kVA delta–wye transformer. The seven balanced three-phase loads total 500 kW of connected capacity. Critical loads account for 200 kW and non-critical loads for 300 kW. Each group follows its own hourly demand profile.

[![AutoCAD Electrical drawing E-001 showing the utility, PV array, idle battery, two feeders and seven loads.](docs/E-001.png)](docs/E-001.pdf)

Both feeder switches stay closed in the simulations. The 250 kW / 1,250 kWh battery stays idle at 80% state of charge. Only the PV enable setting changes. The model uses assumed profiles and simplified feeder switches, so the results describe one grid-connected day. Annual savings, battery dispatch and outage resilience are outside the study.

## Run the study

The study was tested with Python 3.12 on Windows. From the repository root, use PowerShell to create a virtual environment, install the dependencies, run both cases and check the results. Confirm that the first command reports Python 3.12.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_study.py
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

On macOS or Linux, use a Python 3.12 installation and the equivalent commands.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_study.py
.venv/bin/python -m unittest discover -s tests
```

The run replaces the two CSVs and two charts in [results](results/). A successful run of the supplied model reports a 22.20% decrease in grid imports. The [four tests](tests/test_results.py) check hourly data, summary calculations, reference values and energy balance. If you change the model, expect the reference values to change.

### How the calculation works

1. [Microgrid_baseline.dss](Microgrid_baseline.dss) defines the circuit and all three daily profiles. Opening the model alone starts with PV enabled.
2. [compare.py](compare.py) recompiles the circuit for each case, explicitly disables or enables PV, and solves 24 one-hour power flows. It checks convergence, time progression, battery charge and the no-export assumption.
3. Each hourly row records grid import, PV output, network losses and A–B line-to-line voltage at each 600 V bus. The script multiplies power by the one-hour interval and sums the results to calculate daily energy. It uses unrounded readings to identify the peak hour.
4. [chart.py](chart.py) reads the hourly CSV and plots grid power, PV production and main bus voltage. [run_study.py](run_study.py) runs the comparison and plotting scripts in sequence.

## Project credits

Johnathan MacGregor · Electrical Engineering, Toronto Metropolitan University

The project uses OpenDSS, OpenDSSDirect.py, Python, Matplotlib and AutoCAD Electrical.
