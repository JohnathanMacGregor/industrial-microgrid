"""Plot hourly power and voltage from the saved comparison CSV."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

out = Path(__file__).resolve().parent / "results"
with (out / "hourly.csv").open(encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
hours = list(range(1, 25))
def series(case, key):
    selected = [r for r in rows if r["case"] == case]
    if [int(r["hour"]) for r in selected] != hours:
        raise ValueError("Expected exactly 24 consecutive hours per case")
    return [float(r[key]) for r in selected]

base = series("No solar", "grid_kW")
pv = series("Solar", "pv_kW")
solar = series("Solar", "grid_kW")
ink, teal, gold = "#233449", "#007369", "#EBA536"
fig, ax = plt.subplots(figsize=(10, 5.3))
fig.subplots_adjust(left=.08, right=.97, bottom=.15, top=.76)
fig.text(.08,.90,"Grid demand with and without solar",
         weight="bold", color=ink, fontsize=18)
ax.set_axisbelow(True)
ax.grid(axis="y",color="#dee5e8",lw=.8)
ax.plot(hours,base,"o--",color=ink,lw=1.9,ms=4,label="Grid import without solar")
ax.plot(hours,solar,"o-",color=teal,lw=2.6,ms=4,label="Grid import with solar")
ax.bar(hours,pv,color=gold,width=.70,label="Solar output")
ax.legend(loc="lower left",bbox_to_anchor=(0,1.012),ncol=3,frameon=False,borderaxespad=0,fontsize=10)
for data,c,offset in [(base,ink,(-52,16)),(solar,teal,(10,24))]:
    value=max(data)
    h=data.index(value)+1
    ax.scatter(h,value,s=44,color=c,zorder=4)
    ax.annotate(f"{value:.0f} kW",(h,value),xytext=offset,textcoords="offset points",
                color=c,weight="bold",arrowprops=dict(arrowstyle="-",color=c,lw=.8))
ax.set(xlim=(.55,24.45),ylim=(0,600),xticks=hours,xlabel="Simulation hour",ylabel="Power (kW)")
ax.yaxis.set_major_locator(MultipleLocator(100))
ax.spines[:].set_visible(False)
ax.tick_params(length=0,pad=6,colors=ink)
fig.savefig(out / "comparison.png",dpi=155,facecolor="white")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 4.6))
fig.subplots_adjust(left=.09, right=.97, bottom=.16, top=.73)
fig.text(.09, .89, "Main bus voltage across the simulated day",
         weight="bold", color=ink, fontsize=18)
ax.set_axisbelow(True)
ax.grid(axis="y", color="#DEE5E8", lw=.8)
for case, style, colour in [("No solar", "o--", ink), ("Solar", "o-", teal)]:
    volts = series(case, "MainBus_V_AB")
    ax.plot(hours, volts, style, lw=2, color=colour, ms=4,
            label=f"{case}  (minimum {min(volts):.2f} V)")
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.012), ncol=2,
          frameon=False, borderaxespad=0, fontsize=10)
ax.set(xlim=(.55, 24.45), xticks=hours, xlabel="Simulation hour",
       ylabel="Line-to-line voltage A–B (V)")
ax.spines[:].set_visible(False)
ax.tick_params(length=0, pad=6, colors=ink)
fig.savefig(out / "voltage.png", dpi=155, facecolor="white")
plt.close(fig)
