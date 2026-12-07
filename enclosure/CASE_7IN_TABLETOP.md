# Tabletop case behind a 7-inch display

A case for a table, for the bench or for travel (the user, 2026-12-07). It is the fascia case
([CASE_7IN.md](CASE_7IN.md)) with three changes:

- **No wings:** the front plate is the outline of the walls.
- **The fan is in the left wall** instead of the back panel.
- **Two separate wedge stands** hold it leaning back 20° (the user's choice). Lift it off them to
  travel; without them it lies on its back.

Status:

- **Checked by script only.** Not yet built in Fusion, printed or fitted.
- **Read [CASE_7IN.md](CASE_7IN.md) first.** Everything this page doesn't mention is as there: the
  board, the display, the flat cable, the joint, the columns, the posts, the plugs' openings, which
  way the board faces and the picture's way up.

![The tabletop case from the front, the back and the side, on its stands, and its four walls](case_check_7in_tabletop.svg)

`case_check_7in_tabletop.svg` is drawn as the fascia case's, with two additions:

- **A view of it on its stands,** seen from the left. Its face is to the right, and the table is drawn.
- **Teal:** the stands and their pegs. Blue in the left wall: the fan's grille and screw holes.

## What it has

Two printed parts, which meet at the joint 17 mm over the board's parts side as in the fascia case,
and two stands.

- **Front:**
  - **A front plate** 210.8 x 118.0 x 2.5 mm, with the walls' 4 mm corners. Its window is the touch
    panel's visible area, 154.9 x 86.7 mm, 2.7 mm right of the plate's middle. The window's edge is
    straight for 0.8 mm, then opens at 45° to the face.
  - **Walls** 9.8 mm deep behind the plate, as the fascia case's collar. Its top wall follows the
    display.
  - **A gap in its left wall** over the fan, 46.4 mm long, where the Back's wall rises to the plate.
  - **Four bosses** at the display's corner holes, and **four columns** over the Back's.
- **Back:**
  - **A 2.4 mm panel** and **walls round the board**, 210.8 x 105.8 mm outside and 33.1 mm deep. It is
    5.2 mm deeper than the fascia case's so the fan fits upright under the front plate.
  - **The rest is as in the fascia case:**
    - the lip;
    - the four posts at H1-H4, here 12.1 mm long;
    - the four corner columns, their counterbores here 32.3 mm deep;
    - the openings for J1, J6, the Pico's USB, J2 and the LCC jacks.
  - **The fan's wall:** over the fan, the left wall rises from the joint to 0.2 mm under the front
    plate, 46 mm along the wall. So the fan's grille and its four screw holes are all in the Back.
  - **Vents:** 32 slots, 832 mm² in all, as the fascia case's. None are where a stand covers the
    bottom wall.
- **The fan:** 40 x 40 x 10 mm, standing in the left wall on the panel, its top 0.5 mm under the front
  plate.
  - It sits beside the display's left edge, its inner face 4.1 mm from it, which leaves room for the
    nuts.
  - It blows in through a 36 mm grille of nine upright slots, 2.4 mm wide with 1.6 mm ribs.
  - Its middle is 30.8 mm up from the board's bottom edge, as in the fascia case, in line with the
    track driver.
  - The air crosses the gap between the board's parts and the display and leaves by the vents on the
    far side.
- **Two stands,** 25 mm wide, one under each end of the bottom wall, flush with the case's sides.
  - **A ledge** under the bottom wall, across its whole depth.
  - **A back support** up the back panel, 45 mm from its bottom edge.
  - **A peg** 6 mm across and 3 mm long, which goes into the counterbore of the corner column over it
    (6.4 mm). It keeps the case from sliding sideways or off the stand.
  - **A frame 7 mm wide** round a window under the ledge, to save plastic.
  - Each is 122.7 mm deep on the table and 82.3 mm tall.

The case is 210.8 x 118.0 x 45.4 mm.

## On the table

- **It leans back 20°.** Its bottom edge is 40 mm over the table at the back and 55.5 mm at the face.
  Its top is 166 mm over the table.
- **The bottom wall's plugs hang down between the stands.** J1 (the main track), J6 (the supply) and
  the Pico's USB come out 43 to 48 mm over the table. The nearest opening is 21 mm from a stand.
- **J2 and the LCC cables** go in at the top from behind, under the display, as in the fascia case.
  The jacks are tab down, so you press a latch from behind.
- **Pressing the screen:** the stands' feet reach 80 mm behind the case's bottom edge. A push square to
  the screen at the window's top edge tips the case back only when it is more than 0.72 of the case's
  weight. A touch needs far less.
  - The sum takes the case's middle as its centre of mass.
  - The display and the board sit toward the face, which moves the real centre of mass forward, the
    safe way.
- **Without the stands** it lies on its back panel, and the fan in the side wall still draws. Stick-on
  feet on the panel are optional; keep them off the counterbores.

## Making it in Fusion 360

1. Utilities > Add-Ins > Scripts and Add-Ins. Beside My Scripts, click "+" and choose this folder's
   `CS_int_v2_Case_7in_Tabletop`.
2. Run it. It opens a new design, in mm, with these components:
   - **Front**;
   - **Back**;
   - **Stands**: both;
   - **Board reference**: see-through, to check the fit, not for printing. It holds the board, its
     parts 2 mm or taller, the Pico, the fan, the display, the flat cable, and the table under the
     stands.
3. Every body is placed as it is when assembled, the display's face up and the stands under it. To
   print one, right-click it and Save As Mesh (or Utilities > 3D Print).

The script is the fascia case's with two more shapes:

- **A cylinder along x:** the fan's screw holes in the left wall.
- **A prism,** a convex outline in y and z from one x to another: the stands, the window through each,
  and the table.

The prism is cut from a box by a plane at each edge, as the window's chamfer is, which built in
Fusion in the first form. If a step fails, the closing message lists it, and the rest is built.

## Printing

- **PETG or ASA, not PLA,** as for the fascia case.
- **The Front, plate down:** 12.3 mm tall. It needs no supports, as the fascia case's Front.
- **The Back, outside down:** 42.7 mm tall to the top of the fan's wall. It needs no supports.
  - The grille's slots stand upright, so each one's top is a 2.4 mm bridge.
  - The fan's screw holes are 3.4 mm, across the wall.
  - The rest is as the fascia case's Back.
- **The stands on their sides:** 25 mm tall, 123 x 82 mm on the bed.
  - The pegs print sideways. Trim any droop under them so they slide into the counterbores.
- **A 220 mm bed** takes every part: the Front and the Back are 210.8 mm wide.

## Fitting it

1. **The fan into the left wall:**
   - a 5 V fan drawing at most 0.15 A, on J402, as for the fascia case;
   - the side with the struts that hold its motor (usually the label side) away from the wall, so it
     draws air in through the grille;
   - four M3 x 16 screws from outside through the wall and the fan's corners, with a nut on each
     inside. The top two go through the fan's wall above the joint.
2. **The cable into J311, and the board into the Back,** as steps 2 and 3 of the fascia case: four
   M3 x 8 thread-forming screws through H1-H4 into the posts.
3. **The fan's plug onto J402,** round the board's left edge. J402 is about 51 mm from the fan's nearest
   inner corner. Keep the lead clear of the blades.
4. **The display into the Front, and the cable into CON1:** steps 5 and 6 of the fascia case. The Back
   hinges over the Front's right side as there; the cable's ends are where they are in that case.
5. **Close it:**
   - lower the Back onto the Front, guiding the cable into its U, the lip into the Front's walls, and
     the fan's wall into the gap in the Front's left wall;
   - four M3 x 10 thread-forming screws from behind, down the counterbores, into the Front's columns.
     The counterbores are 32 mm deep: a screwdriver at least 35 mm long, its shaft under 6 mm across.
6. **Onto the stands:**
   - stand them on the table, their outer faces 210.8 mm apart, the long side of each toward the back;
   - rest the case's bottom edge on their ledges, a little forward;
   - let it lean back onto the back supports, so the pegs go into the lower corner columns'
     counterbores.
7. **The plugs:**
   - J1, J6 and the Pico's USB (for the bench) from below, between the stands;
   - J2 and the LCC cables at the top, from behind, under the display.

The board's buttons and LEDs face the display, so the case hides them, as in the fascia case. The
reset and the factory reset are as there.

## Changing it

```powershell
py make_case.py case_settings_7in_tabletop.json
```

- **Inputs:** `case_settings_7in_tabletop.json`.
  - Its `settings_from` names `case_settings_7in.json`, which gives every setting it doesn't: the
    board, its parts, the display, the cable, the shell, the joint, the columns, the posts and the
    openings.
  - It gives the front, the fan, the vents and the stands itself.
- **Outputs:** `CS_int_v2_Case_7in_Tabletop/case_plan.json` and `case_check_7in_tabletop.svg`. It
  prints what it checked, and stops with a list if anything would hit.
- **A change to `case_settings_7in.json` changes this case too:** run both.

`case_settings_7in_tabletop.json` holds its own choices, in mm and degrees:

| Key | What it sets |
|---|---|
| `settings_from` | The settings that give everything this file doesn't |
| `name`, `title`, `check_svg` | The script folder, the title, and the drawing's file name |
| `bezel` | `flush`: no wings, the front plate the walls' outline. `land`: the window's straight edge |
| `fan` | As in the fascia case, and:<br>- `wall`: `left`, the fan stands in that wall;<br>- `tower`: how far the Back's wall over the fan reaches past it each side (`margin`), how far under the front plate it stops (`gap`), and the clearance each side of the gap in the Front's wall (`clearance`) |
| `vents` | As in the fascia case. The stands' ledges are kept clear by `keepout` too |
| `stands` | - `tilt`: how far the case leans back;<br>- `lift`: its bottom back edge over the table;<br>- `width`;<br>- `back_height`: the back support, from the case's bottom edge;<br>- `back_thickness`;<br>- `foot_back`: how far the feet reach behind the bottom edge;<br>- `frame`: the frame round each stand's window (0 for none);<br>- `opening_gap`: the least gap to an opening in the bottom wall;<br>- `least_tip`: the least push, over the case's weight, that may tip it back;<br>- `peg`: diameter, length and chamfer |

## What was checked, and what was not

- **The plan's own checks,** as for the fascia case, and:
  - the fan's wall against the corner columns;
  - the grille, at least 1 mm inside the fan's wall at both ends;
  - the stands' outline (convex, as the script needs);
  - the pegs against the counterbores and the joint's screws;
  - the bottom wall's openings, at least 5 mm from a stand;
  - the push that would tip it back.
- **The fascia and 10.1-inch cases are unchanged:** their plans and drawings came out byte for byte
  as before, but for the date.
- **A separate check (2026-12-07, a scratch script, not kept):**
  - Points sampled through the board's parts, the fan, the display and the cable: none is inside a
    printed part.
  - Every pair of printed parts, sampled 0.5 mm apart where they meet, and 0.05 mm apart:
    - round the sides of the fan's wall;
    - at the stands' ledges, back supports and pegs.

    None overlaps another. The only points two parts share are on the joint's face, where the Front's
    wall rests on the Back's.
  - The stands: their lowest points on the table, none under it.
  - 43 probes:
    - the Front's wall beside the fan's wall and gone over it, and the 0.2 mm gaps between them;
    - the fan's wall under the front plate;
    - the grille's slots and ribs, and the wall above and below it;
    - the four screw holes;
    - the panel with no grille;
    - nothing past the face's edges;
    - each stand's ledge, back support, window and peg, and the peg's clearance in its counterbore.
  - The tipping sum done again from the stands' outline: 0.72.
  - A 0.5 mm fault planted in the gap in the Front's left wall was caught.
- **Worked out, not tried:**
  - the cable's reach while fitting (step 4);
  - how the case stands, and the push that tips it.
- **Cooling:** air blown in from the left across the board is the second half of the int_v1 fan test,
  which has not been run yet.
- **Nothing has been built in Fusion, printed or fitted.** Fusion has not yet built the two new
  shapes.
