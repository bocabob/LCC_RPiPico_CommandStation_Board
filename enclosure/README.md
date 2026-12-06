# Top cover

A cover for the board's top side, printed with FDM, or in resin (not tried yet). It goes over the
board, which stands on standoffs, and is held by the board's four mounting screws.

![The cover over the board, and its four walls](cover_check.svg)

`cover_check.svg` is drawn from the same plan as the cover: the board's parts in grey (darker is
taller, heights in mm), what hangs under the lid in orange, the holes through the lid in blue, the
openings in the walls in red and the vents in green.

## What it has

- **Walls** 2.4 mm thick around the board, 0.5 mm clear of its edges, from the board's bottom face
  up to a 2.4 mm lid. Inside, the lid is 26 mm above the board: R4, the tallest part, is 24 mm.
- **Posts** at H1-H4 that rest on the board. Each has an M3 hole and a 6.4 mm counterbore down to
  3 mm above the board, so a short screw goes down through the post and the board into the standoff.
- **Openings in the walls**, open at the bottom, for what is plugged in at the edges:
  - top edge: J301/J302, the LCC jacks (17 mm high), and J2, the programming track's plug (12 mm);
  - bottom edge: J6, the supply's plug, and J1, the main track's plug (16 mm each);
  - right edge: J311's flat cable to the display (5 mm).
- **A 40 x 40 x 10 mm fan** on the lid over the track driver (Q201-Q204, R201, D5/D6, R4), blowing
  down through a slotted grille. Its four M3 nuts sit in hex pockets in bosses under the lid. Its
  cable goes in through a hole beside it, toward J402. A printed guard goes on top of it.
- **Vents**: 2 mm slots in all four walls, 50 in all.
- **Windows** 3.5 mm across over the LEDs, except D101, D102 and D201, which are under the fan.
- **Sleeves** over the three buttons, and a loose printed plunger in each: SW301 Reset, SW302 Blue,
  SW303 Gold.

Outside, the cover is 155.8 x 105.8 mm and 30 mm high, 28.4 mm of it above the board's top.

## Making it in Fusion 360

1. Utilities > Add-Ins > Scripts and Add-Ins. Beside My Scripts, click "+" and choose this folder's
   `CS_int_v2_Cover`.
2. Run it. It opens a new design, in mm, with four components:
   - **Cover**;
   - **Fan guard**;
   - **Plungers**, three bodies;
   - **Board reference**: the board, its parts 2 mm or taller, and the fan, see-through, to check the
     fit. Not for printing.
3. Every body is placed as it is when assembled. To print one, right-click it and Save As Mesh (or
   Utilities > 3D Print).

The script builds the bodies from `CS_int_v2_Cover/cover_plan.json`. It has no history: to change
the cover, change `cover_settings.json`, make the plan again, and run the script again. Or edit the
bodies in Fusion.

## Printing

- **PETG or ASA, not PLA.** The track driver warms the air under the cover, and PLA softens near
  55 °C. On int_v1 at 8 A, D5 reached 80 °C.
- **The cover lid down** on the bed. It needs no supports: the wall openings open at the top of the
  print, and the counterbores' floors and the vents' ends are short bridges.
- **The plungers** head down. **The guard** flat.

### In resin

Not tried yet. The cover fits a 10-inch MSLA printer: the Elegoo Saturn 4 Ultra's plate is
218.9 x 122.9 mm. It takes roughly 70-80 mL of resin before supports.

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
- **The fan:**
  - A 5 V fan drawing at most 0.15 A, on J402 (JST XH, 2.50 mm; pin 1 +).
  - It blows down: the side with the struts that hold the motor, usually the label side, goes on the
    lid. Most fans have an arrow on the frame.
  - Screws: M3 x 20 with the guard, M3 x 16 without it, through the fan and the lid into the nuts in
    the pockets.
  - Its cable goes through the hole beside it to J402.
- **The display's flat cable:** plug it into J311 first. It leaves through the low opening in the right
  wall.
- **The plungers** drop into the sleeves from above once the cover is on, and rest on the buttons. The
  reset gesture is the same as on the bare board: Blue and Gold held through a reset (Reset's
  plunger) or a power-up.
- The plugs of J1, J2 and J6 go in through their openings; the LCC cables through theirs.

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
| `fan` | Its centre (KiCad mm), size, screw pattern, grille. On the lid: bosses and nut pockets, cable hole, guard. `mount` `inside` puts it under the lid instead |
| `display` | Not used here: a display under the lid, as in the Booster's covers with a display |
| `buttons` | The buttons with sleeves and plungers, and their sizes |
| `led_windows` | The windows' size; `skip` leaves out an LED. `pipes` makes them light pipes: the rod's `bore`, the sleeve's `wall`, the sleeve's `gap` over the LED, the rod's `rod_gap` over it and how far it stands `proud` of the lid, and `merge`, the distance under which two LEDs share one pipe between them (D103/D104 here, 2.2 mm apart). Not used here yet |
| `vents` | Which walls, slot width and pitch, how high, and how far from corners, posts and openings |

`make_cover.py` and the Fusion script are the same files as in the Booster's board repository, whose
`enclosure/README.md` describes the fan under the lid, the display and the light pipes (its OLED
cover has them).

## What was checked, and what was not

- The plan checks every post, sleeve and boss against every part's box (the least gap is 2.5 mm, over
  the buttons), and the lid against the tallest part (2.0 mm, R4). The heights are those of the KiCad
  3D models.
- R4's model is KiCad's 12 x 8 mm radial power resistor standing up, 24 mm tall. The user fits the
  PNP300JR-73-1R8 lying flat, its leads bent down, 7 mm above the board (2026-12-06, from int_v1). The
  cover still allows for 24 mm. Taking R4 as 7 mm, it could come down to about 23.5 mm, where the LCC
  jacks' wall openings would then set the height.
- J301/J302's model is still the MTJ-880X1's. The settings give the MTJ-881X1's 16 mm height and its
  front 2.5 mm further out (5.9 mm past the board's edge; it passes the wall's outside by 3 mm).
- The openings for the plugs of J1, J2 and J6 are sized from the headers' models plus room for the
  plugs; the plugs themselves were not measured.
- The Fusion script built the cover in Fusion 360 (the user, 2026-12-05). Nothing has been printed or
  fitted yet.
