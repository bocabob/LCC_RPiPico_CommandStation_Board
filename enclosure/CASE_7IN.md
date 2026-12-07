# Case behind a 7-inch display

A case for a layout's fascia (the user, 2026-12-06): the EastRising ER-TFTM070-6 display in front, the
board behind it, and a 40 mm fan.

- **First form:** the user built it in Fusion 360 (2026-12-06). Its walls were all on the Front and
  followed the display, so the plugs on the board's top edge sat 6.8 mm inside the top wall. An LCC
  plug could not have been unlatched there.
- **Now:** split as the user suggested, the walls round the board on the Back and the walls round the
  display on the Front ([What it has](#what-it-has)). Checked by script only. Not yet built in Fusion,
  printed or fitted.
- **Its Back is common** to a Front for the 10.1-inch ER-TFT101B4-1-5553 (the user, 2026-12-06):
  [CASE_10IN.md](CASE_10IN.md).
- **A tabletop version** for the bench or travel (the user, 2026-12-07), with no wings, the fan in
  its left wall and two stands: [CASE_7IN_TABLETOP.md](CASE_7IN_TABLETOP.md).

![The case from the front, the back and the side, and its four walls](case_check_7in.svg)

`case_check_7in.svg` is drawn from the same plan as the case. It shows:

- **From the front:** the bezel, the window, the display board and the flat cable in purple, the board
  behind it in grey (darker is taller), the Back's walls dashed green, and the fan dashed blue. Posts,
  columns and bosses are orange and the bezel's screws blue.
- **From the back:** the Back, with the Front's outline dashed.
- **A side section** through the flat cable.
- **The four walls:** the Front's part blue, the Back's green, the joint dashed, the openings red and
  the vents green.

## Which way the board faces

The board's parts face the display's back (the user, 2026-12-06). It is the arrangement of the bench,
with the display folded over the board. The flat cable makes one U past the board's right edge and
joins pin 1 to pin 1.

- **With the parts toward the back,** J311's pin 1 would meet CON1's pin 40. It would take a cable of
  about 200 mm round the board's edge and under it.
- **An A-B cable** (contacts on opposite sides at its two ends) does not change that. It changes which
  face of the cable meets each connector's contacts, not which conductor reaches which pin.
- **Folding the cable** does not change how either end sits in its connector. So the cable has its
  contacts on the same sides as the one that works on the bench.

## What it has

Two printed parts, which meet at the joint, 17 mm over the board's parts side, just over its tallest
parts.

- **Front:**
  - **A bezel** 221.0 x 143.0 x 2.5 mm that sits on the fascia's face. It has the display's window:
    the touch panel's visible area, 154.9 x 86.7 mm, centred on the bezel. The window's edge is
    straight for 0.8 mm, then opens at 45° to the face.
  - **A collar of walls** 2.4 mm thick, 209.7 x 118.0 mm outside, 9.8 mm deep: from the bezel through
    the fascia's cutout to the joint. Its top wall follows the display.
  - **Four bosses** at the display's corner holes. The display screws to them from behind, which
    holds its glass 0.3 mm behind the bezel (0 to 0.6 with the datasheet's tolerance).
  - **Four countersunk holes** in the bezel's top and bottom lips, which are 12 mm wide, for screws
    into the fascia.
  - **Four columns** over the Back's corner columns, for the screws that join the two.
- **Back:**
  - **A 2.4 mm panel** and **walls round the board**, 209.7 x 105.8 mm outside and 27.9 mm deep, up to
    the joint.
    - Its left, right and bottom walls are in line with the Front's: the fan is beside the board on the
      left, the cable's bend on the right, and the bottom wall is 0.5 mm from the board's edge.
    - Its top wall is 0.5 mm from the board's top edge, 12.2 mm inside the Front's, because the display
      reaches past that edge. Under the display it comes down to 0.5 mm below the display's own parts.
  - **A lip** 1.0 x 2.0 mm, the inner part of its left, right and bottom walls standing above the
    joint. The Front's walls are cut back over it, 0.2 mm clear, and keep a 1.2 mm outer skin.
  - **Four posts at H1-H4,** 6.9 mm long. The board hangs from them. The Pico reaches 6.3 mm under
    the board, 0.6 mm clear of the panel.
  - **Four corner columns** with a counterbore from behind for the joint's screws.
  - **A 40 x 40 x 10 mm fan** on the panel beside the board's left edge, 1 mm from it, under a slotted
    grille. It blows in. The air turns into the gap between the board's parts and the display,
    crosses the board over the track driver and D5/D6, and leaves by the vents and by the plugs' way
    out at the top.
  - **Openings in its walls,** open at the joint, so the board goes in with what stands past its
    edges. The Front's walls close their tops on the bottom edge.
    - bottom wall: J6 (the supply's plug) and J1 (the main track's plug), and a window under the
      board for the Pico's USB;
    - top wall: J301/J302 (the LCC jacks) and J2 (the programming track's plug).
  - **Vents:** 35 slots 2 mm wide, 910 mm² in all, 2 to 15 mm over the board's parts side. They are
    in the right wall, and in the top and bottom walls from 60 mm along the board, the side away from
    the fan, clear of the openings and the corner columns.

**The plugs on the top edge.** The LCC jacks stand 3.0 mm out of the Back's top wall, as on the top
cover. They are under the display, whose edge is 4.3 mm further out, and the Front's top wall is
6.8 mm past the jacks, 17 mm over the board. So between the Back's top wall and the Front's, the case
is open at the back. The plugs go in there, under the Front's top wall and then behind the fascia.

- **The jacks are tab down** (MTJ-881X1): a plug's latch is on the board's side, away from the
  display and the fascia. You press it from behind.
- **J2's plug** goes in the same way.

The case is 40.2 mm deep in all, 37.7 mm of it behind the fascia's face. The display's back is
19.7 mm over the board's parts side. The tallest part under it is J1 with its plug (16 mm), which
leaves 3.2 mm for the display's own parts and 0.5 mm spare.

## The flat cable

- **40 way, 1.0 mm pitch, 51 mm (2 in).** Its contacts are on the same sides as the cable that works
  on the bench.
- **One U-bend 17.2 mm across,** from J311 (its plane 1.25 mm over the board) to CON1 (18.5 mm). Its
  far side is up to 12.9 mm past the board's right edge.
- **It takes 49.5 to 52.5 mm.** 49.5 mm is the least that reaches. A longer cable's bend presses on
  the right wall.

## The picture's way up

The case holds the display as the datasheet's front view shows it, with CON1 and the flat cable at
its right edge. The cable sets this: J311 is at the board's right edge, and the U-bend keeps the two
connectors on the same side.

**The station's picture is upright that way:** seen from the front, the flat cable is on the right
(the user, on the bench, 2026-12-06). So the case shows it the right way up.

It matters for two reasons:

- **The firmware cannot turn the picture.** The display library draws in rotation 0 only
  (RPiPico-RA8876's guide: the RA8876 cannot scan right to left; "mount the panel the right way up").
- **int_v1 is the other way round.** Its J311 is at the board's left edge, so a display folded over
  int_v1 has its cable on the left and shows the picture upside down. Moving J311 back to int_v2's
  left edge would do the same here.

## Making it in Fusion 360

1. Utilities > Add-Ins > Scripts and Add-Ins. Beside My Scripts, click "+" and choose this folder's
   `CS_int_v2_Case_7in`.
2. Run it. It opens a new design, in mm, with three components:
   - **Front**;
   - **Back**;
   - **Board reference**: see-through, to check the fit, not for printing. It holds the board, its
     parts 2 mm or taller, the Pico, the fan, the display with the room for its parts, and the flat
     cable.
3. Every body is placed as it is when assembled, the display's face up. To print one, right-click it
   and Save As Mesh (or Utilities > 3D Print).

The script is the cover's with two more shapes: a cone for the countersinks and a frustum for the
window's chamfer. Both built in Fusion in the first form (the user, 2026-12-06). If a step fails, the
closing message lists it, and the rest is built.

## Printing

- **PETG or ASA, not PLA,** as for the cover: the track driver warms the air inside.
- **The Front bezel down,** 12.3 mm tall. It needs no supports:
  - the window's chamfer and the countersinks narrow upward at 45°;
  - the collar's cut-back over the lip is at the top of the print.
- **The Front needs a bed at least 221 x 143 mm.** A 220 mm bed is 1 mm short. Either:
  - set `bezel.center_on_window` to `false`: 216.7 mm, with the window 2.2 mm off the bezel's centre;
  - or narrow `bezel.lip_sides`.
- **The Back outside down,** 29.9 mm tall with its lip. It needs no supports:
  - the openings open at the top of the print;
  - the vents' tops, the USB window's top and the counterbores' floors are short bridges.
- **Resin:** the Front does not fit the Saturn 4 Ultra's 218.9 x 122.9 mm plate.

## Fitting it

1. **The fan onto the Back:**
   - a 5 V fan drawing at most 0.15 A, on J402 (JST XH, 2.50 mm; pin 1 +), as for the cover;
   - the side with the struts that hold its motor (usually the label side) away from the panel, so it
     draws air in through the grille;
   - four M3 x 16 screws from outside through the panel and the fan's corners, with a nut on each.
2. **The cable into J311,** with the board on the bench: push the slide lock home.
3. **The board into the Back,** parts up, the cable's free end out over the right wall. Four M3 x 8
   thread-forming screws through H1-H4 into the posts.
4. **The fan's plug onto J402,** round the board's left edge. J402 is about 35 mm from the fan's
   nearest corner. Keep the rest of the lead beside the board, clear of the blades.
5. **The display into the Front:**
   - lay the Front bezel down on a soft cloth, and the display face down in it;
   - four M1.4 or No. 0 self-tapping screws, 6 mm long, through its corner holes into the bosses;
   - tighten gently: the pilot holes are 1.1 mm.
6. **The cable into CON1:**
   - hold the Back over the Front's right side, open about 45° from closed, hinged at its right wall
     and with the board's parts toward the display;
   - slide the cable into CON1 and close its lock, reaching in from the left under the Back.

   At 45° the cable reaches with a few millimetres to spare. Past about 60° it would pull.
7. **Close it:**
   - lower the Back onto the Front, guiding the cable as it rolls into its U past the board's right
     edge, and the lip into the Front's walls;
   - four M3 x 10 thread-forming screws from behind, down the counterbores in the Back's corner
     columns, into the Front's columns. A long screwdriver reaches them: the counterbores are 27 mm
     deep.
8. **Into the fascia:**
   - cut it 210.7 x 119.0 mm. The fascia can be up to 9.8 mm thick, the depth of the Front's walls;
   - push the case in from the front;
   - four No. 6 or 3.5 mm flat-head wood screws through the bezel's lips.
9. **The plugs, from behind the fascia:**
   - J1, J6 and the Pico's USB through the bottom wall;
   - J2 and the LCC cables under the display, between the Back's top wall and the Front's.

The board's buttons and LEDs face the display, so the case hides them.

- **Reset:** the console's `reboot` or JMRI's reboot.
- **A factory reset:** the console's `factoryreset`. The Blue + Gold gesture needs the Back off.

## Changing it

`make_case.py` makes the plan from the board:

```powershell
py make_case.py
```

- **Inputs:** it reads `case_settings_7in.json`, or the settings file given as its argument.
- **What it needs:** `make_cover.py` beside it (it uses that file's board and 3D-model code), and
  KiCad 10's `kicad-cli`.
- **Outputs:** `CS_int_v2_Case_7in/case_plan.json` and `case_check_7in.svg`. It prints what it
  checked, and stops with a list if anything would hit.
- **After a board change:** run it again, then the Fusion script.
- **A change to this file changes the 10.1-inch case's Back and the tabletop case too:** run
  `py make_case.py case_settings_10in.json` and `py make_case.py case_settings_7in_tabletop.json` as
  well.

`case_settings_7in.json` holds the choices, in mm:

| Key | What it sets |
|---|---|
| `name`, `title`, `check_svg` | The script folder, the title, and the drawing's file name |
| `board`, `kicad_cli`, `model_search_dirs` | As in `cover_settings.json` ([README](README.md#changing-it)) |
| `part_heights`, `part_adjust`, `default_height` | As in `cover_settings.json`. Here J1 and J6 are 16 mm and J2 12 mm with their plugs, J402 10 mm with the fan's plug, J301/J302 16 mm (the MTJ-881X1), and R4 7 mm, lying flat |
| `min_gap` | The least gap the plan allows between parts, the display, the cable and the case |
| `display` | The display from its datasheet (p. 10), from its board's left and bottom edges seen from the front:<br>- board size;<br>- glass to board (5.2 mm) and its tolerance;<br>- room for parts behind (3.2 mm);<br>- glass, visible area and holes;<br>- `flex_top`, the tails over the top edge;<br>- `con1`: its mouth from the right edge, the cable's centre from the bottom edge, its height |
| `ffc` | The cable's length and tolerance, the stiffeners' length, how far each end goes into its connector, its width |
| `shell` | Clearance round the display, board, fan and cable; wall, back panel and bezel plate thickness; the walls' corner radius.<br>- `joint`: where the two parts meet, over the board's parts side. It must clear the plugs at the Back's walls; the fascia can be as thick as the bezel's back is above it.<br>- `lip`: its height, thickness and clearance |
| `bezel` | The fascia cutout's clearance:<br>- the lips past the cutout (`lip_sides`, `lip_top_bottom`), the corner radius;<br>- the window's straight `land`;<br>- `center_on_window`;<br>- the screws per lip, their hole and their head |
| `display_bosses` | Boss and pilot diameters, and the plastic left over the pilot's end |
| `columns` | The joint's columns: diameter, the Front's pilot and its depth, the Back's hole, counterbore and the floor left under the screw's head |
| `posts` | The mounting holes, the posts' and pilots' diameters, the plastic left under the pilot |
| `fan` | Size, screw spacing and hole, nut size, how far the screws reach past the fan, grille, `gap_to_board`, `center_y` (plan mm) |
| `openings` | The parts that need an opening in the Back's walls: its wall, and `margin` or a `width`. It runs from `bottom` (default 1 mm under the board; `panel` for the panel's face) up through the joint, or to `top` for a window |
| `vents` | Which walls and where along each (plan mm), slot width and pitch, `z0`/`z1` over the parts side, and how far from the corners, the openings and the columns |

## What was checked, and what was not

- **The plan's own checks:**
  - every part's box against the display's back: the least gap is 0.5 mm, J1 with its plug;
  - the posts, columns, bosses, fan and its nuts against the parts;
  - the cable's bend against the parts and the walls;
  - every part that stands past the Back's walls is in an opening open at the joint, and those on
    the bottom edge are under the Front's wall.

  The heights are the KiCad 3D models', with the settings' adjustments.
- **A separate check (2026-12-06, a scratch script, not kept):**
  - points sampled through every body: no part's box, the display, the cable or the fan is inside the
    Front or the Back;
  - the Front and the Back sampled round the joint: they do not overlap;
  - probes: the lip, the Front's skin and the 0.2 mm between them, the Back's top wall (cut down
    under the display, no lip), the open strip under the Front's top wall, every opening, the joint's
    columns (counterbore, floor, pilot), the fan's grille;
  - a 0.5 mm fault planted in the lip was caught.
- **The display's sizes are from its datasheet's drawing (p. 10).** CON1's place and the cable's are
  read off the drawing, ±0.5 mm.
- **The cable's reach while fitting** (step 6) is worked out from the plan, not tried.
- **Cooling:** air blown across the board from its left edge is the second half of the int_v1 fan
  test, which has not been run yet.
- **The picture's way up:** upright with the cable on the right, on the bench (the user, 2026-12-06).
- **The first form** was built in Fusion (the user, 2026-12-06). This one has not been: nothing has
  been printed or fitted, and the 51 mm cable has not been tried.
