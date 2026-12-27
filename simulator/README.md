# Ring-jet simulator

Try shapes for the ring-jet motor and see push, push at speed and push per kilo, always against a plain jet on the same power.

Live at https://cdomotor-g.github.io/ring-jet/

- **`ring-jet-simulator.html`** the finished page, one file that opens in any browser.
- **`page/`** the source of that page. In that folder, `python3 mkcontent.py && python3 build.py ../ring-jet-simulator.html` makes it. `node best.js 350 battery` searches for the best shapes.
- **`flow/`** the flow runs: 2D slices through a round motor, and 3D checks with six separate pumps.
- **`pumps/`** the pump runs in 3D: mouth shapes, the full six-pump ring, plain jets with the same mouth, and spinning blades.
- **`results/`** `table.csv` has every run on one line. `runs/` has the full numbers, `pictures/` the flow pictures, `pumps/` the pump runs.
- **`IDEAS.md`** the shapes that were thought up before any run, and why.

## Real runs from the page

The button **Run this shape for real** opens a filled-in request (an issue) on GitHub. When the owner of this repository sends it, `.github/workflows/flow-run.yml` runs the shape at three speeds on GitHub's free computers and writes the push, the power and a flow picture back on the request. The page reads them from there.

- Only the owner's requests start a run. Everyone else's are skipped.
- `flow/webrun.py` takes nothing but known names and plain numbers inside the sliders' ends out of the request.
- The run itself can only read the repository. The step that answers can only write on issues. No key sits in the page.
- These runs don't feed the fitted curve behind the sliders.

## How it works

1. `flow/shape.py` draws the motor from eleven numbers: front opening, bore at the slit, outlet, slit width, tail length, nose length, tail taper, inlet place, inlet opening, inlet distance back and inside curve. `page/model.js` draws the same thing for the page, and `flow/compare.py` checks that the two agree (300 random shapes, no difference).
2. `flow/solve.py` meshes it (gmsh) and runs the water flow (OpenFOAM 1912, k-omega SST, 5 degree wedge). The pump is a block of water pushed so that 17.7 L/s goes through. Push is measured twice, on the walls and from the wake far behind, and the two must agree.
3. `flow/batch.py` runs a list of shapes four at a time. `flow/extend.py` gives slow ones more time.
4. `flow/fit.py` learns the gap between a quick hand-style sum and the flow runs, and tests itself by hiding each shape in turn.
5. `flow/solve3d.py` and `flow/check3d.py` repeat the winners in 3D.
6. `pumps/` tests the pump mouths and blades. `pumps/collect.py` boils those runs down for the page.

Run order: `batch.py jobs.json`, `fit.py`, `batch.py jobs2.json` to `jobs5.json`, `fit.py`, `check3d.py`, then build the page.

`jobs6.json` is ready but **not run yet**: 40 runs of steep tails and curved or sloped insides. The shapes whose names start with `ho`, and `theirs`, stay out of the first fit to test it.

Needs: OpenFOAM 1912, gmsh 4.13 (Python), numpy, scipy, matplotlib, Pillow, node.

## What came out

On 350 W of battery power, with the fishtail pump mouths and thin-edged blades:

| Shape | Push still | Push at 1 m/s | Push per kilo |
|---|---|---|---|
| First design | 54 N | 32 N | 9.9 N |
| Best standing still | 58 N | 39 N | 12.8 N |
| Best moving | 58 N | 39 N | 14.3 N |
| Best for its weight | 59 N | 37 N | 15.1 N |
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

### Earlier 3D check

With plain blunt mouths, push at the same flow matched the 2D runs within 6%, but the mouths wasted 94 to 128 W against 46.7 W assumed. 3D runs need `grad(p) Gauss linear` (set in `solve3d.py`). A limited pressure slope loses push at the pump edges.

Twelve runs never settled. They are marked in `table.csv` and not used.

## What is on the page

| Part | File | What to know |
|---|---|---|
| Push figures | `model.js` | A quick sum plus a correction learned from the flow runs |
| Best-shape finder | `search.js` | Tries about 3,000 shapes in the background. It only looks at shapes the runs cover |
| Live water | `water.js` | A rough picture that works itself out in the browser. No push figure uses it. It holds back the water that would run backwards at the edges so the picture stays steady |
| 3D view | `v3d.js` | Drawn without WebGL, so it opens on any phone |
| Saved shapes | `app.js` | Kept in that browser only. A copied link carries the shape |
| Shape download | `app.js` | A solid look-alike (STL) with no pumps or passages in it |

**Inside slope and curve.** The slope is set by the front opening, the bore and the length between them, so it moves the front opening too. The curve swells or hollows the wall halfway. No curved wall has been run yet, so the page draws the curve, warns, and leaves it out of the push figures.

**Steep tails.** A tail can close by at most 15 degrees and open by at most 45, so with no tail the outlet is the slit's own width. The jet starts to let go of the wall at about 4.5 degrees a side and has fully let go by 15, and then the wide outlet stops helping. The page used to count the full outlet there and read about twice too high. The rule comes from published figures for flared outlets, not from our own runs, so the page shows a wider "give or take" for steep tails.

**Pump mouths left off.** The plain blunt hole isn't offered: it wasted 457 W on one pump alone but 94 to 128 W in the full ring, so its figure can't be trusted.

## Same power, two ways

- **Battery power:** battery watts = (water watts + pump passage loss) / 0.43. The loss is 52 W for a ring and 17 W for a plain jet at 17.7 L/s, and grows with flow cubed.
- **Water power:** only what the flow runs give, as if pumps lost nothing. Here the plain jet is scaled up to the ring's outside width.

**Weight is an estimate:** wetted surface times a fixed thickness, set so the first design's printed parts come to 4.8 kg, plus 0.15 kg for the solid fishtail wedges in a ring and 0.5 kg of motors. No battery.
