# Ring-jet

A hollow electric boat motor. Six small pumps inside the tube wall push a ring of water out of a slit, and that ring drags more water through the open middle. Same idea as a bladeless fan. No exposed blades.

**Try the simulator:** https://cdomotor-g.github.io/ring-jet/

![Cutaway](pictures/cutaway.png)

## Where it stands (December 2026)

**Everything here is simulated or calculated. Nothing has been built or tested in water.**

| | Ring-jet design |
|---|---|
| Push standing still | about 5.5 kg (54 N) |
| Push at 1 m/s | about 3.3 kg (32 N) |
| Electric power | 350 W (blades simulated, motor losses assumed) |
| Size | 150 mm pipe inside a 225 mm pipe, 12 mm slit |
| Motors | six 2838 350 KV waterproof brushless, 22.2 V |
| Parts | about A$1,360, in two stages |

**A plain jet still pushes harder.** With the same pumps and power it gives about 65 N standing still and 50 N at 1 m/s. The best ring shape found so far gives 59 N and 42 N, and weighs twice as much.

## New pump mouths and blades

The pump mouths now fan out like a fishtail into the slit, and the blades have thin rounded edges. The new mouths waste half as much power as the first ones.

![Old and new pump outlets](simulator/results/pictures/mouth_shape.jpg)

![Water speed in the old and new mouths](simulator/results/pictures/mouth_flow.jpg)

## The one-pump test

One real pump in a small printed body, with three outlets that swap over: the new fishtail mouth, the first design and a plain nozzle. Nothing is built yet. [Print list, steps and the push to expect](test-rig/README.md)

![The test pieces](test-rig/pictures/test-pieces.png)

## Round nozzles, or more pumps?

Tried in 3D, simulated. Round nozzles in place of the slit push about the same. Eight or twelve smaller pumps end up a little behind six, because small pumps and motors waste more. A plain jet still leads. [Details](simulator/README.md#round-nozzles-and-more-pumps-nozzles)

![Push on 350 W](simulator/results/pictures/nozzles_push.jpg)

## The simulator

79 shapes and 203 flow runs, with sliders to try your own. See [`simulator/`](simulator/).

## What's in here

| Folder or file | What it is |
|---|---|
| `ring-jet-design-sheets.pdf` | The design on a few pages. Start here. Page 1 is the December 27 update, the rest shows the first version. |
| `ring-jet-parts-list.xlsx` | Parts, prices and shops, in two stages. The first is the one-pump test |
| `print-files/` | Printable parts (STEP, STL, 3MF), with ring parts cut in thirds for small printers |
| `test-rig/` | The one-pump test: printable pieces, steps and the push to expect. The first thing worth building |
| `pictures/` | Cutaway, flow, wiring and test pictures |
| `model/` | Saved copy of the 3D model project |
| `simulator/` | Shape simulator: page with sliders, flow runs, pump mouth and blade runs, results table |
| `simulation/` | First round of flow simulation code (OpenFOAM 1912, gmsh, Python) |

## About the simulation code

These are working scripts, kept as they were used. Some hold fixed paths such as `/root/wm` and need changing before they run elsewhere.

- `oned.py`: quick hand-style sums
- `geo.py`, `run2d.py`, `sweep.py`, `sweep2.py`: 2D slice of the ring, and runs over slit size, length, flare and speed
- `geo3d_v3.py`, `run3d_v3.py`: the 3D run. It leaves out the intake slats, the mount and the spinning blades.

Known gap: the 2D run with a 5 degree flared tail never settled, so it gives no verdict on flaring.
