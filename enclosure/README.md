# Top cover

A cover for the board's top side, printed with FDM, or in resin (not tried yet). It goes over the
board, which stands on standoffs, and is held by the board's four mounting screws.

For a case in a layout's fascia, the 7-inch display in front and the board behind it, see
[CASE_7IN.md](CASE_7IN.md). [CASE_10IN.md](CASE_10IN.md) is a Front for the 10.1-inch display on the
same Back. [CASE_7IN_TABLETOP.md](CASE_7IN_TABLETOP.md) is a case for a table, for the bench or travel,
on two stands.

![The cover over the board, and its four walls](cover_check.svg)

`cover_check.svg` is drawn from the same plan as the cover: the board's parts in grey (darker is
taller, heights in mm), what hangs under the lid in orange, the holes through the lid in blue, the
openings in the walls in red and the vents in green.

## What it has

- **Walls** 2.4 mm thick around the board, 0.5 mm clear of its edges, from the board's bottom face
  up to a 2.4 mm lid. Inside, the lid is 23 mm above the board, so the fan under it is 13 mm above
  the board and 6 mm over R4, which lies flat, 7 mm high
  ([What was checked](#what-was-checked-and-what-was-not)). The cover would pass at 20 mm, but the
  fan would then be 3 mm over R4, too close for its air to get out; 23 mm also matches the Booster's
  cover.
- **Posts** at H1-H4 that rest on the board. Each has an M3 hole and a 6.4 mm counterbore down to
  3 mm above the board, so a short screw goes down through the post and the board into the standoff.
- **Openings in the walls**, open at the bottom, for what is plugged in at the edges:
  - top edge: J301/J302, the LCC jacks (17 mm high), and J2, the programming track's plug (12 mm);
  - bottom edge: J6, the supply's plug, and J1, the main track's plug (16 mm each);
  - right edge: J311's flat cable to the display (5 mm).
- **A 40 x 40 x 10 mm fan** under the lid over the track driver (Q201-Q204, R201, D5/D6, R4), blowing
  down through a slotted grille in the lid. M3 x 16 screws go down through the lid and the fan's
  corners into nuts under it. It needs no guard: the lid is in front of its blades. Its plug goes onto
  J402, inside the cover.
- **Vents**: 2 mm slots in all four walls, 50 in all.
- **Light pipes** over D2, D103/D104 (one pipe between the two), D304, D307 and D308 (D101, D102 and
  D201 are under the fan): a sleeve from the lid down to just over each LED, holding a clear rod that
  carries its light up through the lid ([The light pipes](#the-light-pipes)).
- **Sleeves** over the three buttons, and a loose printed plunger in each: SW301 Reset, SW302 Blue,
  SW303 Gold.

Outside, the cover is 155.8 x 105.8 mm and 27 mm high, 25.4 mm of it above the board's top.

## Making it in Fusion 360

1. Utilities > Add-Ins > Scripts and Add-Ins. Beside My Scripts, click "+" and choose this folder's
   `CS_int_v2_Cover`.
2. Run it. It opens a new design, in mm, with three components:
   - **Cover**;
   - **Plungers**, three bodies;
   - **Board reference**: the board, its parts 2 mm or taller, and the fan, see-through, to check the
     fit. Not for printing.
3. Every body is placed as it is when assembled. To print one, right-click it and Save As Mesh (or
   Utilities > 3D Print).

The script builds the bodies from `CS_int_v2_Cover/cover_plan.json`. It has no history: to change
the cover, change `cover_settings.json`, make the plan again, and run the script again. Or edit the
bodies in Fusion.

**Already made** (the user, 2026-12-06), in `CS_int_v2_Cover/`:

- `Command Station v2 Cover.f3d`, the design as the script built it;
- `Command Station v2 Cover.stl`, the cover alone, ready for the slicer;
- `Command Station v2 Cover Plungers.stl`, the three plungers.

The meshes are placed as assembled, lid up and heads up: turn them over in the slicer
([Printing](#printing)). Fusion exported the whole design, Board reference included; the cover and the
plungers were split from that file, Fusion's triangles unchanged, each shell closed. After any change
to the cover, export them again: right-click the Cover component and Save As Mesh, then the Plungers
component, leaving out the Board reference.

## Printing

- **PETG or ASA, not PLA.** The track driver warms the air under the cover, and PLA softens near
  55 °C. On int_v1 at 8 A, D5 reached 80 °C.
- **The cover lid down** on the bed. It needs no supports: the wall openings open at the top of the
  print, and the counterbores' floors and the vents' ends are short bridges.
- **The plungers** head down.

### In resin

Not tried yet. The cover fits a 10-inch MSLA printer: the Elegoo Saturn 4 Ultra's plate is
218.9 x 122.9 mm. It is 66 mL of resin before supports (the STL's volume), and the plungers about
1 mL.

- **A tough resin with a heat deflection near PETG's,** such as Siraya Tech Blu: 70 °C at 0.455 MPa
  and 32 % elongation at break, from its data sheet.
  - The screws' heads clamp the posts' 3 mm floors, and the fan's screws clamp the lid. A standard
    resin cracks there, and so does one made for heat: Siraya's Sculpt Ultra takes 250 °C but
    stretches 1 %.
  - The posts rest on the board, which the track driver warms (above).
  - Daylight keeps curing resin, which yellows and turns brittle. Keep it out of the sun; a dark
    colour (Blu's Obsidian Black) hides it.
- **Tilted 30-45°, the open side toward the build plate,** with the supports inside, so the lid's top
  comes out clean. Lid down, as for FDM, the walls and the lid would make a suction cup against the
  vat's film until the vents begin, and a face that size is hard to get off the plate.
- **As the resin's data sheet says.** Blu's: about 25 °C in the vat (Elegoo lists no resin heater for
  the Saturn 4 Ultra), no more than 5 minutes in alcohol, dry, then about 15 minutes of UV cure.
  Longer makes it brittle.
- **A screw that binds:** drill its hole to size rather than force it.

## Fitting it

- **Standoffs under the board** at least 8 mm tall, 10 mm or more is better: the Pico, on the bottom,
  hangs 6.3 mm below the board. Each needs a female M3 thread on top.
- **The cover's screws:** M3 x 10 (5.4 mm into the standoff) or M3 x 8 (3.4 mm), socket or pan head
  up to 6 mm across.
- **The fan**, into the cover first:
  - A 5 V fan drawing at most 0.15 A, on J402 (JST XH, 2.50 mm; pin 1 +). J402 is about 80 mm from
    the fan's centre, so its lead must reach that far.
  - It blows down: the side with the struts that hold the motor, usually the label side, faces the
    board, so it draws air in through the grille. Most fans have an arrow on the frame.
  - Four M3 x 16 screws down through the lid and the fan's corners, and a nut under each.
  - Its plug onto J402 with the board off, before the cover goes on.
- **The display's flat cable:** plug it into J311 first. It leaves through the low opening in the right
  wall.
- **The plungers** drop into the sleeves from above once the cover is on, and rest on the buttons. The
  reset gesture is the same as on the bare board: Blue and Gold held through a reset (Reset's
  plunger) or a power-up.
- The plugs of J1, J2 and J6 go in through their openings; the LCC cables through theirs.

### The light pipes

Each sleeve hangs from the lid to 1 mm over its LED. Its 3.3 mm bore takes a clear acrylic rod, 3 mm
or 1/8 inch, 23.8 mm long, its top flush with the lid and its foot 0.5 mm over the LED.

- D103 and D104, 2.2 mm apart, share one pipe, centred between them.
- D2's sleeve stops 11 mm up, clear of C1 (10.5 mm); its rod goes the rest of the way alone.
- Cut the rods square. Sand the foot flat, and the top matte if it is to glow when seen from the
  side. Keep their sides clean: a fingerprint or glue there lets the light out.
- Put them in before the cover goes on, each top flush with the lid, held by a drop of glue there.
- Print the cover in an opaque colour, black say, or the light shows through the plastic round it.

## Changing it

`make_cover.py` makes the plan from the board:

```powershell
py make_cover.py
```

It needs KiCad 10's `kicad-cli`, which exports the board's 3D model; each part's height comes from
it. It writes `CS_int_v2_Cover/cover_plan.json` and `cover_check.svg`, prints what it checked, and
stops with a list if anything under the lid would hit a part. Run it after the board changes, then run
the Fusion script again.

`cover_settings.json` holds all of this board's choices, in mm:

| Key | What it sets |
|---|---|
| `name`, `title`, `check_svg` | The script folder, the title, and the drawing's file name (`cover_check.svg` if not given) |
| `board`, `kicad_cli` | The board, and where `kicad-cli` is |
| `model_search_dirs` | Where to find a 3D model the board names by a path that does not exist here (the board's SamacSys models name an `H:` drive) |
| `part_heights` | Heights for parts with no 3D model |
| `part_adjust` | Parts whose real size differs from the model: a height, or the box grown toward an edge |
| `shell` | Clearance to the board (one number, or each side's: `left`, `right`, `bottom`, `top`), wall and lid thickness, room above the tallest part, corner radius. `inner_height` there overrides the room |
| `posts` | The mounting holes the posts stand on; post, hole and counterbore sizes; the counterbore's floor |
| `edge_openings` | The parts that need an opening in a wall, and its height (`top`, or `above` the part) |
| `fan` | Its centre (KiCad mm), size, screw pattern, grille. `mount` `inside` puts it under the lid, as here; `screw_below` is how far its nuts and screws reach under it. Without `mount`, on the lid: bosses and nut pockets, cable hole, guard |
| `display` | Not used here: a display under the lid, as in the Booster's covers with a display |
| `buttons` | The buttons with sleeves and plungers, and their sizes |
| `led_windows` | The windows' size; `skip` leaves out an LED. `pipes` makes them light pipes: the rod's `bore`, the sleeve's `wall`, the sleeve's `gap` over the LED, the rod's `rod_gap` over it and how far it stands `proud` of the lid, and `merge`, the distance under which two LEDs share one pipe between them (D103/D104 here, 2.2 mm apart) |
| `vents` | Which walls, slot width and pitch, how high, and how far from corners, posts and openings |

`make_cover.py` and the Fusion script are the same files as in the Booster's board repository, whose
`enclosure/README.md` describes its covers with a display.

## What was checked, and what was not

- The plan checks every post, sleeve, light pipe, the fan and its nuts against every part's box (the
  least gap is 0.5 mm, D2's light pipe over C1: the sleeve's foot is set to clear it by that), and the
  lid against the tallest part (7.0 mm, J301/J302). The heights are those of the KiCad 3D models; J402
  is taken as 10 mm with the fan's plug on it.
- R4's model is KiCad's 12 x 8 mm radial power resistor standing up, 24 mm tall. The user fits the
  PNP300JR-73-1R8 lying flat, its leads bent down, 7 mm above the board (2026-12-06, from int_v1), and
  the cover takes it so. **Standing up, it does not fit under the fan.**
- J301/J302's model is still the MTJ-880X1's. The settings give the MTJ-881X1's 16 mm height and its
  front 2.5 mm further out (5.9 mm past the board's edge; it passes the wall's outside by 3 mm).
- The openings for the plugs of J1, J2 and J6 are sized from the headers' models plus room for the
  plugs; the plugs themselves were not measured.
- The Fusion script built the cover in Fusion 360 (the user, 2026-12-05), and again on 2026-12-06,
  remade 27 mm high with the fan under the lid and light pipes (the user). Nothing has been printed
  or fitted yet.
