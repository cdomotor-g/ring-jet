# Ring-jet simulator

Try shapes for the ring-jet motor and see push, push at speed and push per kilo, always against a plain jet on the same power.

- **`page/`** the interactive page. `python3 mkcontent.py && python3 build.py ring-jet-simulator.html` makes one file that opens in any browser. `node best.js 350 battery` searches for the best shapes.
- **`flow/`** the flow runs: 2D slices through a round motor, and 3D checks with six separate pumps.
- **`results/`** `table.csv` has every run on one line. `runs/` has the full numbers, `pictures/` the flow pictures.
- **`IDEAS.md`** the shapes that were thought up before any run, and why.

## How it works

1. `flow/shape.py` draws the motor from ten numbers: front opening, bore at the slit, outlet, slit width, tail length, nose length, tail taper, inlet place, inlet opening and inlet distance back.
2. `flow/solve.py` meshes it (gmsh) and runs the water flow (OpenFOAM 1912, k-omega SST, 5 degree wedge). The pump is a block of water pushed so that 17.7 L/s goes through. Push is measured twice, on the walls and from the wake far behind, and the two must agree.
3. `flow/batch.py` runs a list of shapes four at a time. `flow/extend.py` gives slow ones more time.
4. `flow/fit.py` learns the gap between a quick hand-style sum and the flow runs, and tests itself by hiding each shape in turn.
5. `flow/solve3d.py` and `flow/check3d.py` repeat the winners in 3D.

Run order: `batch.py jobs.json`, `fit.py`, `batch.py jobs2.json` to `jobs5.json`, `fit.py`, `check3d.py`, then build the page.

Needs: OpenFOAM 1912, gmsh 4.13 (Python), numpy, scipy, matplotlib, Pillow, node.

## Same power, two ways

- **Battery power:** battery watts = (water watts + pump housing loss) / 0.37. The 0.37 is assumed. The housing loss is 46.7 W at 17.7 L/s and grows with flow cubed.
- **Water power:** only what the flow runs give, as if pumps lost nothing. Here the plain jet is scaled up to the ring's outside width.

**Weight is an estimate:** wetted surface times a fixed thickness, set so the first design's printed parts come to 4.8 kg, plus 0.5 kg of motors. No battery.
