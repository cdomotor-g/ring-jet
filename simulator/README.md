# Ring-jet simulator

Try shapes for the ring-jet motor and see push, push at speed and push per kilo, always against a plain jet on the same power.

Live at https://cdomotor-g.github.io/ring-jet/

- **`ring-jet-simulator.html`** the finished page, one file that opens in any browser.
- **`page/`** the source of that page. In that folder, `python3 mkcontent.py && python3 build.py ../ring-jet-simulator.html` makes it. `node best.js 350 battery` searches for the best shapes.
- **`flow/`** the flow runs: 2D slices through a round motor, and 3D checks with six separate pumps.
- **`pumps/`** the pump runs in 3D: mouth shapes, the full six-pump ring, plain jets with the same mouth, and spinning blades.
- **`nozzles/`** round nozzles in place of the slit, 8 and 12 smaller pumps, and a narrower tube, in 3D.
- **`results/`** `table.csv` has every run on one line. `runs/` has the full numbers, `pictures/` the flow pictures, `pumps/` the pump runs, `nozzles/` the round nozzle runs.
- **`IDEAS.md`** the shapes that were thought up before any run, and why.

## Real runs from the page

The button **Run this shape for real** opens a filled-in request (an issue) on GitHub. When the owner of this repository sends it, `.github/workflows/flow-run.yml` runs the shape at three speeds on GitHub's free computers and writes the push, the power and a flow picture back on the request. The page reads them from there.

- Only the owner's requests start a run. Everyone else's are skipped.
- `flow/webrun.py` takes nothing but known names and plain numbers inside the sliders' ends out of the request.
- The run itself can only read the repository. The step that answers can only write on issues. No key sits in the page.
- These runs don't feed the fitted curve behind the sliders.

## How it works

1. `flow/shape.py` draws the motor from a list of numbers: front opening, bore at the slit, outlet, slit width, tail length, nose length, tail taper, inlet place, inlet opening, inlet distance back, inside curve and jet angle, plus the drawn parts: which way the whole opening points (`th`), how far back it sits (`e`), up to four jets (`J`, each a place, a width and an angle) and the drag points of the inside and outside curves (`ci`, `co`). `page/model.js` draws the same thing for the page, and `flow/compare.py` checks that the two agree (900 random shapes, no difference).
2. `flow/solve.py` meshes it (gmsh) and runs the water flow (OpenFOAM 1912, k-omega SST, 5 degree wedge). The pump is a block of water pushed so that 17.7 L/s goes through. Push is measured twice, on the walls and from the wake far behind, and the two must agree.
3. `flow/batch.py` runs a list of shapes four at a time. `flow/extend.py` gives slow ones more time.
4. `flow/fit.py` learns the gap between a quick hand-style sum and the flow runs, and tests itself by hiding each shape in turn. Aimed openings, several jets and drawn curves get a second correction on top (`T2`, `P2`), learned from their own runs. Runs that keep wobbling count for less there. `flow/steep.py` then sets how steep a tail can get before the water lets go of it.
5. `flow/solve3d.py` and `flow/check3d.py` repeat the winners in 3D.
6. `pumps/` tests the pump mouths and blades. `pumps/collect.py` boils those runs down for the page.

Run order: `batch.py jobs.json`, `fit.py`, `batch.py jobs2.json` to `jobs11.json`, `extend.py` for the slow ones, `fit.py`, `steep.py`, `check3d.py`, then build the page.

`jobs6.json` holds steep tails and curved or sloped insides, `jobs7.json` the angled jets, `jobs8.json` shapes the best-shape finder picked, run to check it. `jobs9.json` holds aimed openings, two to four jets and drawn curves, `jobs10.json` and `jobs11.json` what the finder picked with one to four jets. `fit.py --hide theirs,ho16,ho9,ho_ja15` leaves four of them out and predicts them, as an honest test:

| Hidden shape, 130 W in the water | Standing still | 1 m/s | 1.5 m/s |
|---|---|---|---|
| Wide outlet, no tail | 23% low | 21% low | 20% low |
| Tail at 16° | 15% high | 5% low | 7% low |
| Curved inside, tail at 6° | level | 5% high | 19 N against 13 N (that run never fully settled) |
| Jet 15° inward, small tail | 4% high | 3% low | 26% low |
| Five shapes picked by the finder (`jobs8.json`) | within 6% | within 5% | within 6% |

All nine are in the fit now. The finder's picks showed that an earlier fit promised up to 30% too much on the move for narrow slits. It learned the effect of speed in units of the jet's own power, and the runs say it is about the same newtons and watts for any slit. 

`fit.py --hide x1,x2,x3,x4,x5` does the same for five mixed shapes with aimed openings, several jets and drawn curves:

| Hidden shape, 130 W in the water | Standing still | 1.5 m/s |
|---|---|---|
| Aimed 25°, hollow inside | level | 9% high (never settled) |
| Two jets, 10° and 40° | 14% low | 18% low |
| Three jets | level | 18% low |
| Two jets, the first one 10° out | 8% high | 11% high |
| Slid back, 40° in, wide tube | 2% low | 1 N against 6 N (never settled) |

Two more runs of the wide outlet, at boat speeds of 1.04 and 1.55 m/s on 350 W, were kept out of the fit as a last check. They gave 37 N and 28 N. The page reads 35 N and 27 N there.

Water stays on the tail to about 12° a side, and by 30° the tail does nothing.

Needs: OpenFOAM 1912, gmsh 4.13 or 5.0 (Python), numpy, scipy, Pillow, node.

## What came out

On 350 W of battery power, with the fishtail pump mouths and thin-edged blades:

| Shape | Push still | Push at 1 m/s | Push per kilo |
|---|---|---|---|
| First design | 53 N | 34 N | 9.7 N |
| Best standing still | 59 N | 34 N | 13.0 N |
| Best moving | 58 N | 39 N | 14.2 N |
| Best for its weight | 58 N | 36 N | 14.9 N |
| Plain jet, best nozzle | 65 N | 50 N | 33 N |

A plain jet still leads. It gains from the same mouths and blades, because its pumps are the same.

### Pump mouths (`pumps/duct.py`, `one.py`, `ring.py`)

Twelve shapes on one pump in 3D, all at 17.7 L/s for the six. The number is the power wasted in the pump passages.

| Mouth | Wasted |
|---|---|
| Rounded lip, fishtail outlet into the slit (**chosen**, easiest to print) | 63 W |
| Same, with a longer motor tail | 62 W |
| Same, front dividers between pumps | 62 W |
| Dividers between the pumps, plain outlet | 105 W |
| Rounded lip, other outlets | 115 to 121 W |
| The first printed shape | 133 W |
| Plain blunt hole | 457 W |

The top three are level within the scatter of the runs. The mouth exactly as printed, with a shallower lip, wastes 65 W. One of the twelve (a small 4 mm lip) never settled. Finer meshes (1.25 mm in place of 1.6 mm) give lower waste all round but the same answer: 57 W for the fishtail, 55 W for the fishtail with dividers and 110 W for the first printed shape.

Push on 350 W from the battery, straight from the full 3D runs:

| | Standing still | At 1 m/s |
|---|---|---|
| First design, old mouths and blades | 38 N | 19 N (part estimate: the old mouth was not run while moving) |
| First design, new mouths and blades | 54 N | 32 N |
| Best ring shape, new mouths and blades | 59 N | 42 N |
| Plain jet, new mouth and blades, best nozzle | 65 N | 49 N |

The old-mouth run wobbled by about 8%, and finer meshes are kinder to the old mouth, so read the gain as a third or more.

In the full ring, push at the same flow matched the page within 14% (0 to 5% in seven of nine runs), and the power on top of the 2D runs was 40 to 66 W with the new mouths and 109 W with the old one. The page uses 52 W. The fishtail with and without dividers came out level on both ring shapes, still and moving, so the simpler one is printed. Six plain tubes lose 10 to 24 W, and the page uses 17 W.

### Blades (`pumps/pump.py`)

One pump, all the way round, with the blades treated as a spinning zone (no moving mesh).

| Blades | Speed | Shaft power that ends up in the water |
|---|---|---|
| First printed | 6,500 to 8,000 rpm | 51 to 53% |
| First printed | 5,000 rpm, the speed first assumed | none, too slow to push against the slit |
| New, thin rounded edges | 5,700 rpm | 60% |
| New, thin rounded edges | 6,500 rpm | 64% |

A run with twice the cells gave 63.7% against 64.5%. The lowest pressure stays far above the point where water boils, so no bubbles are expected. Motors and controllers are **assumed** to pass on 71%, so the page uses 43% overall. The first guess of 37% was about right for the first blades.

### Round nozzles and more pumps (`nozzles/`)

What if the ring slit became a circle of round nozzles, with more and smaller pumps, or a narrower tube? Full 3D runs, all simulated, on 350 W from the battery:

![Push on 350 W](results/pictures/nozzles_push.jpg)

| Shape | Pumps | Standing still | At 1 m/s |
|---|---|---|---|
| Plain jets, no ring | 6 | 66 N | 51 N |
| Best slit ring | 6 | 57 N | 43 N |
| 6 nozzles | 6 | 56 N | 43 N |
| 6 nozzles, 80 mm tube | 6 | 59 N | 44 N |
| 12 nozzles, two to a pump | 6 | 57 N | 42 N |
| 8 nozzles | 8 smaller | 55 N | 41 N |
| 12 nozzles | 12 smaller | 52 N | 37 N |
| 12 nozzles, 80 mm tube | 12 smaller | 52 N | 36 N |

The tube is 120 mm inside unless it says 80.

- **Round nozzles are level with the slit.** Treat gaps under about 5% as a tie.
- **A plain jet still leads** every ring, by 7 N or more.
- **More pumps help the water but lose more in the pumps.** If small pumps were as good as big ones, 8 would give 59 / 44 N and 12 would give 62 / 45 N. They aren't, and 12 end up behind six.
- **A narrower tube changes little:** 3 N up with six pumps, 1 N down with twelve. It does make the motor thinner, 184 mm outside in place of 218 mm with six pumps.
- **The tail matters little.** Twelve nozzles with a 3, 42 and 120 mm tail give 61 / 45 N, 62 / 45 N and 64 / 44 N, before small-pump losses. With the back opened up so that water also flows in between the nozzles: 61 / 46 N. Nozzles a third wider: 60 / 41 N.

![Water speed](results/pictures/nozzles_flow.jpg)

![Shapes](results/pictures/nozzles_shape.jpg)

**What smaller pumps lose.** Twelve pumps that carry the same water have blades 0.71 times the size, eight have 0.87 times.

| | 6 pumps | 8 pumps | 12 pumps | How we know |
|---|---|---|---|---|
| Shaft power that ends up in the water | 60% | 58% | 55% | simulated, tip gap kept at a printable 0.4 mm |
| Motor and controller | 71% | 68% | 61% | **estimate**: a small motor of the same make wastes a bigger share, in step with 1/size |
| Battery to water | 43% | 39% | 34% | both together |

**How sure.** Simulated, nothing measured. The slit and the plain jet were put through the same steps as a check and came out within 3 N of the earlier 3D runs above. Finer meshes, with 1.5 to 2.1 times the cells, gave the same push for the power within 1% for 12 nozzles, the slit and 6 nozzles in the 80 mm tube (standing still). The runs with 12 pumps and the plain jet settled well (within 2%, but 6% for the wider nozzles on the move). The slit and the runs with 6 or 8 pumps kept wobbling by 4 to 6%. The motor losses are the weakest part, so read the loss from more pumps as a likely size, not an exact one.

`nozzle.py` cuts the motor out of a solid and meshes one slice of it, `batch.py jobs.json` runs the list, `collect.py` sets every shape to the same battery power, `pics.py` and `view3d.py` draw the pictures. Also needs manifold3d and matplotlib.

### Earlier 3D check

With plain blunt mouths, push at the same flow matched the 2D runs within 6%, but the mouths wasted 94 to 128 W against 46.7 W assumed. 3D runs need `grad(p) Gauss linear` (set in `solve3d.py`). A limited pressure slope loses push at the pump edges.

Some runs never settled. They are marked in `table.csv` and not used.

## What is on the page

| Part | File | What to know |
|---|---|---|
| Push figures | `model.js` | A quick sum plus a correction learned from the flow runs |
| Drawing you can drag | `edit.js` | Drag points for the inside and outside curves, and a handle on each jet that moves it and turns its opening |
| Best-shape finder | `search.js` | Tries about 10,000 shapes in the background, with one to four jets. Places it is unsure of score lower |
| Live water | `water.js` | A rough picture that works itself out in the browser. No push figure uses it. It holds back the water that would run backwards at the edges so the picture stays steady |
| 3D view | `v3d.js` | Drawn without WebGL, so it opens on any phone |
| Saved shapes | `app.js` | Kept in that browser only. A copied link carries the shape |
| Shape download | `app.js` | A solid look-alike (STL) with no pumps or passages in it |

**Inside slope and curve.** The slope is set by the front opening, the bore and the length between them, so it moves the front opening too. The curve swells or hollows the wall halfway. The runs say it hardly matters standing still (within a few newtons from 8 mm hollow to 12 mm swollen), and a big swell or a steep slope loses most of the push at 1.5 m/s.

**Jet angle.** From 12 degrees outward to 30 inward the push moves by a few newtons. Standing still, 10 degrees inward is as good as straight. At 1.5 m/s a slight outward aim is as good or a touch better, and inward loses a few newtons.

**Swinging the whole opening.** The jet angle slider bends the channel before the slit, the yellow knob on the drawing turns the opening itself. Aiming in costs push, more with every degree. On 130 W in the water, standing still / at 1.5 m/s: 15° gives 61 / 36 N, 30° gives 54 / 31 N, 45° gives 40 / 25 N and 60° gives 28 / 15 N. The best straight one gives about 61 / 36 N. At 60° the water meets in the middle and part of it shoots out the front.

**Several jets.** Two to four jets share the same water. The finder searched each number of jets on its own, over position, width and angle, and its twelve best ideas were then run for real (`jobs10.json`, `jobs11.json`, 36 runs). The best figure in any run with that many jets, on 350 W of battery:

| Jets | Push still | Push at 1 m/s |
|---|---|---|
| One | 58 N | 40 N |
| Two | 53 N | 37 N |
| Three | 49 N | 35 N |
| Four | 50 N | 33 N |

More jets don't help. The finder's newest one-jet shape gives 57 / 40 N, about 1 N more than its older best, which is within the scatter. The jets join into one stream along the wall, and every extra slit adds wall for the water to rub on. The finder still guesses several jets a few newtons too high, so run one for real before trusting it.

**Drawn curves.** Gentle ones, up to about 10 mm either way, move the push by a few newtons and none beat a smooth wall. A big bulge outside (30 mm) costs about a third at 1.5 m/s.

**Steep tails.** A tail can close by at most 15 degrees and open by at most 45, so with no tail the outlet is the slit's own width. The runs show the jet staying on the wall to about 12 degrees a side. By 30 the tail does nothing. Above 12 the page blends between a 12 degree tail and no tail (`split` in `model.js`), with limits set by `flow/steep.py`.

**Pump mouths left off.** The plain blunt hole isn't offered: it wasted 457 W on one pump alone but 94 to 128 W in the full ring, so its figure can't be trusted.

## Same power, two ways

- **Battery power:** battery watts = (water watts + pump passage loss) / 0.43. The loss is 52 W for a ring and 17 W for a plain jet at 17.7 L/s, and grows with flow cubed.
- **Water power:** only what the flow runs give, as if pumps lost nothing. Here the plain jet is scaled up to the ring's outside width.

**Weight is an estimate:** wetted surface times a fixed thickness, set so the first design's printed parts come to 4.8 kg, plus 0.15 kg for the solid fishtail wedges in a ring and 0.5 kg of motors. No battery.
