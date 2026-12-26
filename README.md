# Ring-jet

A hollow electric boat motor. Six small pumps inside the tube wall push a ring of water out of a slit, and that ring drags more water through the open middle. Same idea as a bladeless fan. No exposed blades.

![Cutaway](pictures/cutaway.png)

## Where it stands (December 2026)

**Everything here is simulated or calculated. Nothing has been built or tested in water.**

| | Ring-jet design |
|---|---|
| Push standing still | about 5 kg (51 N) |
| Push at 1 m/s | about 3 kg (30 N) |
| Electric power | about 350 W (assumes 37% overall efficiency) |
| Size | 150 mm pipe inside a 225 mm pipe, 12 mm slit |
| Motors | six 2838 350 KV waterproof brushless, 22.2 V |
| Parts | about A$1,470, in three stages |

**The ring adds no push over plain backward jets on the same water power.** It is level at rest, 11% behind at 1 m/s and about 20% behind at 1.5 m/s. The simulator below went looking for a shape that does better.

![Push against speed](pictures/push-vs-speed.png)

## The simulator

48 shapes and 124 flow runs, with sliders to try your own. See [`simulator/`](simulator/).

## What's in here

| Folder or file | What it is |
|---|---|
| `ring-jet-design-sheets.pdf` | The design on a few pages. Start here. |
| `ring-jet-parts-list.xlsx` | Parts, prices and shops, in three stages |
| `print-files/` | Printable parts (STEP, STL, 3MF), with ring parts cut in thirds for small printers |
| `test-rig/` | Parts for the one-pump test, the first thing worth building |
| `pictures/` | Cutaway, flow, wiring and test pictures |
| `model/` | Saved copy of the 3D model project |
| `simulator/` | Shape simulator: page with sliders, flow runs, results table |
| `simulation/` | First round of flow simulation code (OpenFOAM 1912, gmsh, Python) |

## About the simulation code

These are working scripts, kept as they were used. Some hold fixed paths such as `/root/wm` and need changing before they run elsewhere.

- `oned.py`: quick hand-style sums
- `geo.py`, `run2d.py`, `sweep.py`, `sweep2.py`: 2D slice of the ring, and runs over slit size, length, flare and speed
- `geo3d_v3.py`, `run3d_v3.py`: the 3D run. It leaves out the intake slats, the mount and the spinning blades.

Known gap: the 2D run with a 5 degree flared tail never settled, so it gives no verdict on flaring.
