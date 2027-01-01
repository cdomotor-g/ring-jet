# One-pump test

One real pump from the boat motor, in a small printed body, with three outlets that swap over. It answers two questions:

1. Does one printed pump push as hard as the simulation says?
2. Is the new fishtail mouth really better than the first design?

**Nothing here has been built or measured yet.** All push figures are simulated and worked out.

![The pieces](pictures/test-pieces.png)

## What to print

| File | Print | Note |
|---|---|---|
| `test_pump_body` | 1 | Holds the blades and the straightening vanes |
| `test_outlet_fishtail` | 1 | The new mouth |
| `test_outlet_old` | 1 | The first design, to compare |
| `test_outlet_plain` | 1 | A plain round nozzle, to compare |
| `test_pole_socket` | 1 | Joins the body to the pole |
| `test_impeller` | 1 | The new spinning blades |
| `test_vanes` | 1 | Fixed blades that take the swirl out |
| `test_motor_cage` | 1 | **Measure your motor's shaft and screw holes first.** The shop does not list them |

PETG, 0.2 mm layers, 4 walls, 30% infill, no support. The files already lie the right way up. Biggest piece is 124 x 64 x 109 mm, so any common home printer will do. Print the impeller and vanes at 0.12 mm layers and 100% infill.

![The first mouth and the new one, cut through](pictures/old-and-new-mouth.png)

## Putting it together

![How it goes together](pictures/test-assembly.png)

1. Melt the brass M3 inserts in: 2 in the front of the body, 4 in its top, 4 in each outlet.
2. Bolt the motor to its cage and fix the impeller on the shaft with its grub screw.
3. Drop the vanes in from the **back** of the body, pointed end towards the outlet.
4. Wipe a thin smear of silicone grease round the joint. Put the outlet on with four M3 x 25 screws from the front.
5. Slide the blades into the body and screw the cage on with two M3 x 10 screws. Its feet sit in the two pockets. Turn the blades by hand. They must spin freely, with about 0.4 mm of gap all round.
6. Screw the pole socket on top with four M3 x 12 screws. Push the pole in and put an M4 bolt right through.
7. First run under water at low speed. If it sucks from the wrong end, swap any two of the motor's three wires.

## The test

![Set-up](pictures/test-setup.png)

- **Pole:** hinge bolt 415 mm up from the bottom end, scale hook 450 mm above that. The jet and the scale then sit the same distance from the hinge, so the scale reads the push directly.
- **Water:** the pump at least 300 mm under, with 2 to 3 m of open water behind the jet. Use a pool, jetty or dam. In a wheelie bin or bath the jet bounces back and spoils the reading.
- **Watts:** put the watt meter between the battery and the speed controller. Compare outlets at the same watts, not at the same knob setting.

1. Fishtail on, pump off, string just tight, zero the scale.
2. Turn up to 40 W. Wait 20 seconds, then write down watts, volts and grams. Do it five times.
3. Same again at 20 W and 58 W.
4. Swap to the old outlet, then the plain one. Then do the fishtail once more, to see that nothing drifted.

**Stay safe:** nobody in the water while the battery is plugged in. Keep the battery, controller and watt meter dry and up on the plank. Plug the battery in last and unplug it before you touch the pump. Keep fingers, hair and string away from the front opening. Use a fuse. Never run the motor out of water for more than a few seconds, because the water cools it.

## What the scale should show

| Outlet | 20 W | 40 W | 58 W |
|---|---|---|---|
| Plain | 520 g (460 to 560) | 820 g (730 to 890) | 1050 g (940 to 1140) |
| Fishtail (new mouth) | 480 g (430 to 520) | 770 g (690 to 830) | 990 g (880 to 1070) |
| Old outlet | 400 g (360 to 430) | 640 g (570 to 690) | 820 g (730 to 880) |

Watts are from the battery. 58 W is one pump's share of the full motor's 350 W. The figures in brackets cover a motor and controller that pass on 60% to 80% of the battery's power. I used 71%, which is assumed.

The slit outlets sit 19 mm lower than the plain one, which adds 4% to their scale reading. The table already allows for that.

| What you see | What it means |
|---|---|
| Each number is within 20% of the table, and fishtail is 5 to 20% ahead of old | The simulation holds. Go on to the full motor |
| Fishtail and old level, or old ahead | The new mouth does not earn its place, and the flow sums need fixing before the full motor is printed |
| All three low by the same share | The motor or blades are weaker than assumed. The mouths are fine |
| Readings jump about by more than 30 g | Look for air being sucked down, a rubbing hinge or the jet hitting something |

**How far fishtail should lead old is the least certain number.** The fine flow run says 20%, about 170 g at 58 W. A rougher run said 5%, because the water breaks away inside the old outlet and that is hard to simulate. So any clear lead agrees. Average the five readings, and go by 58 W, where the gap is widest.

Comparing outlets does not depend on how good the motor is, because all are read at the same watts.

## How the numbers were made

- **Flow runs** (`make/flow.py`): each outlet on the same body, in open still water, 2.95 litres a second, about 265,000 cells. Rougher runs with 93,000 cells are in `results/` too, and give pushes within 13% of these. The spinning blades are stood in for by an even push on the water. The motor cage and the pole are left out.
- At that flow the pump has to put 19 W into the water with the plain nozzle, 20 W with the fishtail and 31 W with the old outlet. Push is 8.8, 8.2 and 8.6 N.
- **Blades:** how the new blades behave comes from the earlier spinning-blade runs in `simulator/pumps/`.
- **Sums** (`make/expect.py`): match each outlet to the blades, then scale to the watts. Results in `results/`. Fishtail and plain sit 1 to 2% outside the flow range that the blade runs covered.

The front lip is deeper here than in the full motor, and rounded all the way round. In the ring, the walls guide the water in above and below. Here the lip has to do that. With a shallow lip the flow broke away at the front and hid part of the difference between the outlets.

## Parts

See the "1 One-pump test" rows in `../ring-jet-parts-list.xlsx`.

`bilge-pump-version/` holds the older, cheaper test with a shop-bought pump.
