# A 10.1-inch Front for the 7-inch case's Back

A Front for the EastRising ER-TFT101B4-1-5553 (10.1-inch, capacitive touch) on the same Back as the
7-inch case (the user, 2026-12-06). The Back is a common part: one print serves either display.

- **Checked by script only.** Not yet built in Fusion, printed or fitted.
- **Read [CASE_7IN.md](CASE_7IN.md) first.** The board, the Back, the fan, the openings, the vents,
  which way the board faces and the picture's way up are all as there. This page gives only what
  differs.

![The 10.1-inch case from the front, the back and the side, and its four walls](case_check_10in.svg)

`case_check_10in.svg` is drawn as the 7-inch case's, with the Bracket, its spacers, posts and catches
in teal, and a dashed corner column where no screw goes.

## How the bigger display meets the same Back

The display board is 248.5 x 145.5 mm, against the Back's 209.7 x 105.8 mm outside, so it covers the
Back on every side but the right.

- **It stands 3.2 mm higher than the 7-inch.** Its back is 22.9 mm over the board's parts side, just
  over the Back's lip and corner columns (19.2 mm), with 3.2 mm for its own parts and 0.5 mm spare.
  The tallest part under it is J1 with its plug (16 mm), 3.7 mm clear.
- **The right edge sets the rest.** The flat cable comes out of CON1 near the display's right edge and
  makes its U past the board's right edge, as in the 7-inch case. The Back's right wall stays where it
  is, so the Front's right wall is in line with it, and the display is placed from the cable's length.
- **The Front meets the Back on the right wall only,** over the Back's lip, as in the 7-inch case.
  Elsewhere the Front's walls are further out, and the Front is open at the back.
- **The display covers the Back's two left corner columns,** so no screw goes there. Two screws join
  the parts at the right columns, and the left side is held by a Bracket and two catches.

## What it has

Five printed parts and the 7-inch case's Back.

- **Front:**
  - **A bezel** 288.9 x 178.3 x 2.5 mm on the fascia's face. Its window is the touch panel's visible
    area, 225.7 x 129.3 mm, centred across and 1.1 mm below the bezel's middle. The window's edge is
    straight for 0.8 mm, then opens at 45° to the face.
  - **A collar of walls** 2.4 mm thick, 270.9 x 153.3 mm outside, 14.8 mm deep, from the bezel back to
    the joint, 17 mm over the board's parts side.
    - Its right wall is in line with the Back's and cut back over the Back's lip, 0.2 mm clear.
    - Its left wall is 61.2 mm further out than the Back's, its bottom wall 23.4 mm and its top wall
      24.1 mm. They end at the joint.
  - **Five bosses** at the display's holes (its four corners, and one on its left edge), for M3
    thread-forming screws from behind.
  - **Six countersunk holes,** three in each of the bezel's top and bottom lips, for screws into the
    fascia.
  - **Two columns** over the Back's right corner columns.
- **Back:** the 7-inch case's, unchanged ([CASE_7IN.md](CASE_7IN.md#what-it-has)).
- **Bracket:** a plate 59.5 x 147.5 x 1.9 mm beside the Back, under the display's left part.
  - It lies on the outer 1.2 mm of the Back's left wall, outside its lip, and between the Front's
    walls, 0.5 mm clear of them.
  - The display's three left holes screw through it and a spacer each into the Front's bosses. So it
    hangs from the display, and the Back's left wall stops it.
  - **Two posts** hang from it beside the Back's left wall, 0.5 mm clear of the wall, at 25 and 75 mm
    up the board. They stop 0.2 mm short of the panel's outside face, and a rib ties them together.
- **Spacers:** three, 4 mm long, 6 mm across, between the Bracket and the display's back at its left
  holes. Nylon M3 spacers 4 mm long and at most 6 mm across will do.
- **Catches:** two turn buttons 3 mm thick on the posts' ends. Each reaches 3.5 mm over the edge of the
  Back's panel, 1.5 mm from the fan's grille. Turned half round, they clear the Back.

The case is 45.2 mm deep in all, 42.7 mm of it behind the fascia's face. The fascia can be up to
14.8 mm thick.

**The plugs:** all go in from behind, under the display, as the top plugs do in the 7-inch case. The
Front's walls are further out than the Back's on the left, top and bottom, so:

- J2 and the LCC cables go out through the Back's top wall;
- J1, J6 and the Pico's USB go out through its bottom wall.

Between the Back's walls and the Front's, the case is open at the back.

## The flat cable

- **40 way, 1.0 mm pitch, 60 mm.** Its contacts are on the same sides as the 7-inch case's. The display
  comes with an 86 mm cable fitted, which is too long here.
- **One U-bend 20.4 mm across,** from J311 (its plane 1.25 mm over the board) to CON1 (21.7 mm).
- **It takes 58.5 to 63.3 mm.** With 58.5 mm (60 less its tolerance) the bend's far side is 0.4 mm
  from the Back's right wall. A longer cable presses on the wall: 1.1 mm at 61.5 mm, 2 mm at 63.3 mm.
  A flat cable takes that.
- **Why 60 mm:** a shorter cable moves the display to the right and the Front gets narrower. Under
  about 54.5 mm the display would cover the Back's right columns too, leaving no place for a screw.
  At 51 mm it would also sit on the cable's bend.
  - **55 mm** would narrow the bezel to 278.9 mm.
  - **60 mm** is a length flat cables are commonly sold in, and it leaves the right columns 5.6 mm
    clear of the display.

## Making it in Fusion 360

1. Utilities > Add-Ins > Scripts and Add-Ins. Beside My Scripts, click "+" and choose this folder's
   `CS_int_v2_Case_10in`.
2. Run it. It opens a new design, in mm, with these components:
   - **Front**;
   - **Back**: the 7-inch case's, the same part, here to check the fit;
   - **Bracket**;
   - **Spacers**;
   - **Catches**;
   - **Board reference**: see-through, to check the fit, not for printing.
3. Every body is placed as it is when assembled, the display's face up. To print one, right-click it
   and Save As Mesh (or Utilities > 3D Print).

The script is the 7-inch case's, the same code: it groups the spacers and the catches into one
component each.

## Printing

- **PETG or ASA, not PLA,** as for the 7-inch case.
- **The Front bezel down,** 17.3 mm tall. It needs no supports, for the same reasons as the 7-inch
  Front.
- **The Front needs a bed at least 289 x 179 mm.**
  - With `bezel.center_on_window` set to `false` it is 277.9 mm wide, with the window 5.5 mm off the
    bezel's centre.
  - Its walls alone are 270.9 mm wide, so a 220 to 256 mm bed cannot print it in one piece.
- **The Back:** the 7-inch case's, printed as there.
- **The Bracket display side down,** the posts and the rib up, 29.6 mm tall. It needs no supports.
- **The spacers and the catches** flat.

## Fitting it

1. **The fan, the cable into J311, the board into the Back and the fan's plug:** steps 1 to 4 of the
   7-inch case.
2. **The display and the Bracket into the Front:**
   - lay the Front bezel down on a soft cloth, and the display face down in it;
   - lay the Bracket on the display's back at its left edge, posts up, with a spacer between it and
     each of the display's three left holes;
   - three M3 x 14 thread-forming screws through the Bracket, the spacers and the display into the
     bosses;
   - two M3 x 8 thread-forming screws through the display's right holes into the bosses;
   - tighten gently.
3. **The cable into CON1,** as in the 7-inch case's step 6:
   - hold the Back over the Front's right side, open about 45° from closed, hinged at its right wall;
   - slide the cable into CON1 and close its lock, reaching in from the left under the Back.

   At 45° the cable has 5 to 7 mm to spare, with its bends 2 to 5 mm in radius. It would pull only near
   90° (worked out, not tried).
4. **Close it:**
   - lower the Back onto the Front, guiding the cable into its U and the lip into the Front's right
     wall. Its left wall comes down inside the Bracket's posts and onto the Bracket;
   - two M3 x 10 thread-forming screws from behind, down the counterbores in the Back's right corner
     columns, into the Front's columns.
5. **The catches:**
   - an M3 x 12 screw through each catch into its post;
   - turn the catch over the edge of the Back's panel, then tighten.
6. **Into the fascia:**
   - cut it 271.9 x 154.3 mm, at most 14.8 mm thick;
   - push the case in from the front;
   - six No. 6 or 3.5 mm flat-head wood screws through the bezel's lips.
7. **The plugs, from behind the fascia,** all under the display:
   - J1, J6 and the Pico's USB through the Back's bottom wall;
   - J2 and the LCC cables through its top wall.

To open it, loosen the catches and turn them off the panel, then take out the two screws.

## Changing it

```powershell
py make_case.py case_settings_10in.json
```

- **Inputs:** `case_settings_10in.json`. Its `back_from` names `case_settings_7in.json`. Everything
  but the Front's own settings comes from there: the board, its parts, the shell, the columns, the
  posts, the fan, the openings and the vents. The script makes the 7-inch case's plan first and takes
  its Back as it is.
- **Outputs:** `CS_int_v2_Case_10in/case_plan.json` and `case_check_10in.svg`. It prints what it
  checked, and stops with a list if anything would hit.
- **A change to `case_settings_7in.json` changes this case's Back too:** run both.

`case_settings_10in.json` holds the Front's own choices, in mm:

| Key | What it sets |
|---|---|
| `name`, `title`, `check_svg` | The script folder, the title, and the drawing's file name |
| `back_from` | The settings whose Back this case uses |
| `display` | As in the 7-inch settings, from the 10.1-inch datasheet's drawing (3.4, p. 10). Here also `flex_left`: the backlight's tail round the left edge |
| `ffc` | As in the 7-inch settings, and how the bend meets the Back's right wall: `wall_gap`, the least gap with the shortest cable; `press`, the most a long cable may press into it |
| `bezel` | As in the 7-inch settings |
| `display_bosses` | Boss and pilot diameters for the display's M3 screws, and the plastic left over the pilot's end |
| `bracket` | Its clearance to the Front's walls; the spacers' length and diameter; the screw hole; the least thickness the plate may have |
| `catches` | Where along the Back's left wall (plan y); the posts' and pilots' diameters and the pilots' depth; how far short of the panel the posts stop (`preload`); the rib's width and height; each catch's thickness, its reach over the panel's edge, its hole, and the screw heads it must clear |

## What was checked, and what was not

- **The plan's own checks,** as for the 7-inch case, and:
  - the display over the Back: over its lip and corner columns, 0.5 mm clear;
  - the cable's bend against the Back's right wall (0.4 mm short of it, and how far a long cable
    presses);
  - the Bracket under the display's parts (0.8 mm);
  - the catches against the fan's screws, the columns' counterbores and the fan's grille.
- **The Back:** its body in this plan is the 7-inch plan's, exactly.
- **A separate check (2026-12-06, a scratch script, not kept):**
  - points sampled through the board's parts, the fan, the display and the cable. None is inside a
    printed part, except two things that are meant:
    - the spacers stand on the display's back, within 3 mm of its holes;
    - with a 61.5 mm cable the bend is 1.1 mm into the Back's right wall.
  - every pair of printed parts sampled through where they meet: none overlaps another;
  - probes:
    - the Front's right wall over the lip;
    - the Front's two columns and their pilot holes, and no column where the display covers them;
    - the five bosses;
    - the Bracket's holes, the spacers, the posts and their pilots, and the posts' ends short of the
      panel;
    - the catches under the Back's wall;
    - the Bracket on the wall, clear of the lip.
- **The display's sizes are from its datasheet's drawing (p. 10).** The cable's place is read off the
  drawing, ±0.5 mm.
- **Worked out, not tried:**
  - the cable's reach while fitting (step 3);
  - the Back's left wall clearing the posts as it closes.
- **Nothing has been built in Fusion, printed or fitted.** The 60 mm cable has not been tried.
