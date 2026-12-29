# Shapes worth testing, and why

Ranked before any run was made. "Ring" means the hollow motor. "Plain jet" means water pumped straight out of the back, which every ring has to beat.

| # | Idea | Why it might help | Run names |
|---|---|---|---|
| 1 | Jet leaves at the very tail, wide slit, no tube behind it | Slower, wider jet wastes less energy | `L0` `t20` `t30` |
| 2 | Longer nose and gentler tail on the outside | Less drag once the boat moves | `kt6` `an110` `t30f` |
| 3 | Bore narrows to a throat, jet at the throat, then opens | The jet pulls harder where pressure is low | `th60` `vent` |
| 4 | Long tail that opens gently, 3 to 4 degrees | Gives the jet room to share its push with the water it drags | `flare` `mix` `s20L` |
| 5 | Wider front opening | Water enters the bore with less loss | `in96` |
| 6 | Thicker slit, 20 to 30 mm | Less pressure for the pumps to make | `s20` `s30` |
| 7 | Short, light ring | Push per kilo | `L0` `L60` `small` |
| 8 | Jet nearer the front, long tube behind | More mixing | `L300` `mix` |
| 9 | Pump water drawn through the outside wall | Clean water, and swallows slow water near the hull | `out70` `out200` |
| 10 | Pump water drawn from inside the bore, ahead of the slit | Asked for at the start | `bore60` |
| 11 | Outlet diameter by itself | Asked for at the start | `flare` `rnd0` to `rnd5` |
| 12 | Bigger or smaller tube overall | Changes weight as much as push | `small` `big` |
| 13 | Pump water drawn from inside the bore, behind the slit | Expected to be bad. Run as a warning | `recirc` |
| 14 | Two slits, one behind the other | Drags in water twice | `twin` |
| 15 | Slit aimed inwards or hugging a curve, as in a bladeless fan | Works in air at high jet speed. Little to gain here | not run |
| 16 | Swirl in the jet | Mixes faster but spends power | not run |
| 17 | A circle of round nozzles in place of the slit, with 6, 8 or 12 pumps | More edge for the jets to drag water with | `results/nozzles/` |

`rnd0` to `rnd5` mix every setting at once, so the page can be tested on shapes it wasn't tuned to.

## Traps to avoid

- Compare on the same power, never the same pump flow.
- Include the losses in the intake, ducts and slit.
- Give the plain jet its best nozzle size too.
- Treat gaps under about 5% as a tie.
- A run that never settles gets no verdict.
