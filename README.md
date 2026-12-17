# LCC_RPiPico_CommandStation_Board

The KiCad design of the integrated LCC/DCC command station board, for the
[`LCC_RPiPico_CommandStation`](https://github.com/bocabob/LCC_RPiPico_CommandStation) firmware. The KiCad
project is `RPiPico_CS_int_v2`. The board is 150 × 100 mm, four layers, and has:
- a Raspberry Pi Pico 2 W, on 2.54 mm headers on the back;
- the main track: a DRV8701E gate driver with four external FETs, 8 A (J1);
- the programming track: a DRV8874 (J2);
- a DRV8874 repeater on the LCC cable's DCC pair (RJ45 pins 4/5) for the boosters, NMRA S-9.1.2's Full
  Scale Power Station Interface;
- a RailCom detector, read at ground level in the cutout, with the reply's direction (RC_DIR, gp15);
- the LCC node: CAN, two RJ45 jacks, an EEPROM, the Blue and Gold buttons, and power injection onto the
  bus at 12 V or 14.5 V (U402, J401);
- 5 V for the board and the display (U401, 3 A);
- a 40-pin flat-cable connector for a 7" or 10.1" RA8876 touch display (J311);
- a 5 V fan header, switched with the main track (J402).

The booster board, built on the same power stage and fed from this board's repeater, is
[`LCC_RPiPico_Booster_Board`](https://github.com/bocabob/LCC_RPiPico_Booster_Board).

## Status (2026-12-16)

- **int_v2** (tag `int_v2`, at dfc23f1): ordered from JLCPCB with the production files of 2026-12-04,
  assembled there, and arrived 2026-12-16. The designer fitted the hand-mounted parts and the jumpers.
  Its bring-up starts: the firmware's `int_v2_bringup.md`. `master` is the same board: the later commits
  change only the enclosure and the documents.
- **int_v1** (tag `int_v1`): built 2026-11-22. Its bring-up passed 2026-11-24 with a run on the layout,
  and it has run with the Booster's int_v1 since (the firmware's `int_v1_bringup.md`).
- **The firmware** builds for int_v1 today. Its int_v2 build compiles (2026-12-16, core 6.5.0), but has
  not run on the board yet: `int_v2_bringup.md` B0 switches the selection ("Firmware", below).

What changed from int_v1, why, and how each change was checked is in [CHANGELOG.md](CHANGELOG.md). In
short:
- the RailCom detector read at ground level, with no floating supply, and its direction on gp15;
- 0805 as the standard size, LCSC numbers on every assembled part, one value format;
- the repeater's PTCs F1/F2, and its S-9.1.2 label on the silkscreen;
- the board redrawn: 150 × 100 mm, four layers, the Pico on headers;
- a switched fan header;
- Adam Tech MTJ-881X1 LCC jacks, which replace the MTJ-880X1.

## Revisions

This repository holds the board's revisions: `master` is the latest, int_v2, and each built revision is a
tag.
- `int_v1`: the board as built (a563d3a, 2026-11-21), the last commit of `bocabob/RPiPico_CS_int_v1`,
  now archived. It has int_v1's gerbers, production files, schematic PDF and parts-order notes, the
  display adapter and standalone node projects, the alt v2 BOM, and the scripts that built int_v1.
- `int_v1-as-ordered` (also `as-ordered-2026-11-02`): the board as ordered on 2026-11-02 (7aea94e).
- `int_v2`: the board as ordered from JLCPCB (dfc23f1, 2026-12-04): the schematic, the board, and the
  production files in `jlcpcb/production_files/` that the order was made from. Built by JLCPCB, arrived
  2026-12-16.

Until 2026-12-04 the repository was named
`RPiPico_CS_int_v2`; the local folder and the KiCad project keep that name.

## What is in this repository

| File | What it is |
|---|---|
| `README.md` | This file |
| `CHANGELOG.md` | The design's history since int_v1, oldest first: each change, its reasons and its checks |
| `LICENSE` | The CERN Open Hardware Licence Version 2 - Permissive |
| `RPiPico_CS_int_v2.kicad_pro` / `.kicad_sch` / `.kicad_pcb` | The project, the root sheet (page 1) and the board |
| `RailComDetector.kicad_sch` | Page 2, RailCom Detector |
| `MainDriver_DRV8701E.kicad_sch` | Page 3, Main Track Driver |
| `LCC-Pico-Node_v3-1 - 1206.kicad_sch` | Page 4, the LCC node (the family's v3.1 node board, merged in) |
| `PowerSupplies.kicad_sch` | Page 5, Power Supplies: U401 for 5 V, U402 for LCC injection, the fan header |
| `jlcpcb/project.db` | The JLCPCB plugin's part assignments: the LCSC number of every assembled part |
| `jlcpcb/production_files/` | The files for a JLCPCB order: `GERBER-RPiPico_CS_int_v2.zip` (gerbers and drill files), `BOM-RPiPico_CS_int_v2.csv` and `CPL-RPiPico_CS_int_v2.csv` (the placement file) |
| `silkscreenvalues.py` | Puts R and C values on the silkscreen; run it from the PCB editor's scripting console |
| `enclosure/` | A 3D-printed top cover with a 40 mm fan: a Fusion 360 script that builds it, the plan `make_cover.py` makes from the board, and a drawing of the fit. Its `README.md` says how to make, print and fit it. Also a case for a layout's fascia, the 7-inch display in front and the board behind it with a fan (`make_case.py`, `CASE_7IN.md`), a Front for the 10.1-inch display on the same Back (`CASE_10IN.md`), and a tabletop version of the 7-inch case on two stands, its fan in a side wall (`CASE_7IN_TABLETOP.md`) |
| `sexp_util.py`, `check_balance.py` | Helpers for editing the schematics by script |
| `v3-1_isolation_and_power_modes.md` | The v3.1 node's notes on LCC grounds, CAN protection and the power select |

Not in git (`.gitignore`): `jlcpcb/gerber/`, the plugin's loose copy of the zip's files, and KiCad's
backups and local settings.

## Dependencies

- **KiCad 10.** The files are in KiCad 10's format.
- **Libraries.** The schematic keeps a copy of every symbol it uses, and the board a copy of every
  footprint, so the project opens, checks and plots with KiCad's own libraries alone. The designer's
  libraries, not in git, are needed only to update a part from its library:
  - `SamacSys_Parts`: symbols, footprints and 3D models from SamacSys (Component Search Engine);
  - `LCC`: the family's footprints: the Pico on headers with the antenna keep-outs
    (`RPi_Pico_Headers_RF_Keepout`), the display connector (`XFCN_F1001-B-40-25T-R`), and the LCC
    markings;
  - `_my`: the warning symbol by D5/D6.
- **Don't update J301/J302 from the library.** The board's copies of `SamacSys_Parts:MTJ880X1` have
  3.25 mm peg holes for the MTJ-881X1; the library's have 3.17 mm, for int_v1. The project ignores
  library differences in DRC, so nothing would flag it. Their 3D model is still the MTJ-880X1's.
- **The JLCPCB plugin**, Bouni's [kicad-jlcpcb-tools](https://github.com/Bouni/kicad-jlcpcb-tools)
  ("JLCPCB Tools" in KiCad's Plugin and Content Manager), makes the production files from the board and
  `jlcpcb/project.db`. Its `lcsc_priority` setting is off here, so the database's numbers win over the
  symbols' LCSC fields. The two agree; a part changed in the schematic needs its row changed too.
- **Python 3** for the helper scripts. `silkscreenvalues.py` runs inside KiCad.

## Ordering from JLCPCB

Upload `jlcpcb/production_files/`: the gerber zip for the board, then the BOM and the CPL for assembly.
They were made on 2026-12-04 from the board as committed. After any change to the board or to
`project.db`, make them again with the plugin and commit them with the change.

**Before the assembly order:** J301/J302, the MTJ-881X1 (C6917143), was not in JLC's stock, so it is
pre-ordered into the designer's JLC parts library. A pre-ordered part goes into an assembly only once it
is in JLC's warehouse: My Parts Lib must show enough for the boards plus JLC's attrition. Another account
has to pre-order its own.

**In JLC's placement preview** (the Component Placements step):
- **The electrolytics' polarity.** The plugin turns them for a JLC footprint with + on the other side,
  so the CPL would put each + on GND. Each + must sit at the outline's chamfered end: the VM pad, on the
  right, for C1, C2 and C210, and D309's pad, on the left, for C302. Turn any that is wrong by 180°.
- **J311**, the display connector: the plugin places it 0.2 mm from JLC's footprint origin.

**Parts JLC does not place.** These come out of the BOM with no LCSC number, or out of it entirely, and
are fitted by hand:

| Ref | Part | What it is |
|---|---|---|
| J6 | Phoenix MSTBA 2,5/2-G-5,08 | The supply: pin 1 VTRACK (+), pin 2 GND |
| J303 | 1x2 header and shunt | Puts the injection supply on the LCC bus |
| J312 | slide switch | The display's supply: +5V or +3V3 |
| J401 | 1x3 header and shunt | The injection voltage: 1-2 for 15 V (14.5 V nominal); 2-3 or none for 12 V |
| J402 | JST XH B2B-XH-A, 2 pins | The fan, 5 V, pin 1 + |
| R4 | 1.8 Ω, through-hole, 2 W or more | The RailCom sense resistor |
| RPiPico301 | Raspberry Pi Pico 2 W, on 2.54 mm headers | On the back |
| J327 | 1x2 header and shunt, or a switch | MasterPower: without it the logic has no power. Out of the BOM |
| J324 | 1x2 header | External reset, optional. Out of the BOM |

- **Not fitted:** the snubbers R210/C212 and R211/C213, and C214.
- **Where JLC places another part** than the one for a hand build, the part's description says so:
  J311, SW301–SW303, Q401 and C210 (CHANGELOG, "Parts for the JLC build").
- **Solder jumpers** ship as drawn. JP305 and JP310, the Gold and Blue buttons, are bridged. Keep JP334
  off 2-3 and JP335 open: they would put the backlight or the touch interrupt on gp15, with RC_DIR.

## Firmware

The firmware is [`LCC_RPiPico_CommandStation`](https://github.com/bocabob/LCC_RPiPico_CommandStation), an
Arduino sketch for the Pico 2 W. Its README covers building it. For this board:
- In `BoardSettings.h`, select `CS_BOARD_INT_V2` and `CS_TRACK_HW_ALT_V2`. The repository selects
  `CS_BOARD_INT_V1` until `int_v2_bringup.md` B0.
- The SNIP hardware version follows the board ("int_v2"), but `CDI.xml`'s `<hardwareVersion>` holds one
  value. Change it to match, then run `py tools/check_cdi.py --fix-array`.
- Build for a Pico 2 W only, with Tools > Flash Size "4MB (Sketch: 2MB, FS: 2MB)".
- What int_v2 changes for the firmware:
  - RC_DIR is on gp15, read after the boot's Blue+Gold check. PWM slice 7 counts its edges in each
    RailCom window, and the presence events carry West or East. Which is which is a define in
    `callbacks_presence.cpp`, set on the bench.
  - The fan runs from MAIN_nSLEEP (GP22) and needs no firmware.

The firmware's documents that go with this board:

| Document | What it has for this board |
|---|---|
| `README.md` | Building the firmware, and Safety |
| `int_v2_bringup.md` | This board's bring-up checklist (2026-12-16): int_v1's order, with the ground-level detector, RC_DIR's West and East, F1/F2 against a held short, the fan, and where to probe in place of the removed test points |
| `int_v1_bringup.md` | int_v1's bring-up: the board without firmware, then with it, then what only the integrated board can check. Its findings shaped int_v2, and its measurements are what int_v2's checklist expects |
| `command_station_design.md` | The circuits and their values: the track drivers, the RailCom detector ("Next spin: read R4 at ground level in the cutout") and the LCC-cable repeater |
| `pin_map_and_interfaces.md` | The pin map, and why |
| `alt_v2_bringup.md` | The bench of the alt v2 card (this board's track driver on its own), with its probe safety |
| `bom.md`, `int_v1_parts_order.md` | int_v1's parts, and where the parts bought differ from the fields |
| `work_plan.md` | The firmware's phases: Phase 8 is the repeater, Phase 16 the boosters |
| `THIRD_PARTY_NOTICES.md` | The firmware's libraries and their licenses |

In [`LCC_RPiPico_Common`](https://github.com/bocabob/LCC_RPiPico_Common):
- `LCC_NODE_STANDARD.md`, the node family's conventions: §4.1 for LCC grounds and bus power, §7.2 for
  the Blue+Gold factory-reset gesture;
- `BOOSTER_STATION_PROTOCOL.md`: how the station and the boosters talk over LCC.

## Safety

This is a hobby project, not a certified product. It has had no FCC or other compliance testing, and it
comes with no warranty ([LICENSE](LICENSE), section 5). Build and run it at your own risk. The firmware
README's Safety section has the full list; for the board:
- **Supply:** one listed (UL or ETL) regulated DC supply on J6, 24 V at most: C1 and C2 are 35 V parts.
  The track gets the supply's voltage, so use what your scale needs.
- **Fuse the supply's output for your layout,** not for the board's 8 A.
- **Set the Trip Current for your layout** in the CDI. The default, 8800 mA, is sized to the driver, not
  to your track.
- **The LCC bus** is powered only through U402 and J303, at 12 V or 14.5 V, never straight from the
  supply (`LCC_NODE_STANDARD.md` §4.1).
- **USB is for the bench.** The station's ground is the layout's reference, so a USB cable to a
  mains-powered PC can make a ground loop. On the layout, JMRI connects over WiFi.
- **Hot surface.** At 7.76 A, int_v1's D5 reached 80 °C and D6 77 °C. Mount the board on standoffs with
  air under it, and in a closed case fit a fan on J402.
- **Probing.** KIN is the bridge's second output, not a ground: it swings between 0 V and the supply at
  every DCC edge. Never clip a mains-earthed scope's ground lead to it. A DRV8701E was lost once to a
  probe (alt v2): hold the board down as well as the probe, and switch the track off before moving it.

## Open items

- **int_v2's bring-up**, in the firmware's `int_v2_bringup.md`. What int_v1's checklist did not have:
  - the detector with the main track asleep (A4). While U201 sleeps, nothing holds KIN near GND, and the
    detector's bias may lift the LM393B's inputs past their range. If RC_DIR then reads low at boot, Blue
    alone would be a factory reset. A meter checks it before any firmware runs;
  - the ground-level detector static, an AA cell through R4 with the bridge braked (A6b), and on the
    scope: KIN at GND in the cutout, and a reply's size across R4 (B6 check 4). That check was optional on
    int_v1 and not run;
  - RC_DIR: which way is West (B6 check 7);
  - D5/D6's heat at 8 A, on the new copper (B8);
  - the derailment checks with VM watched, now that C210 is an electrolytic (B9 checks 3-4);
  - F1/F2 tripping on a short held at the LCC jack (C1 check 4);
  - the fan: on only with the main track, off at a trip, and the programming track's ACKs with it
    running (B2, B5, B7).
- **On the board:**
  - DRC's one `connection_width` warning: a neck in the GND pour, under the board's 0.15 mm minimum;
  - the back's silkscreen note says "libary" (the Booster's is fixed).
- **Not looked up:** the Mouser numbers of the fan's parts and the MTJ-881X1 (each in its maker's
  pattern).

## Checking the design

Run with KiCad 10's `kicad-cli`. DRC refills the zones first, as the plugin does before it plots.

```
kicad-cli sch erc RPiPico_CS_int_v2.kicad_sch --severity-all
kicad-cli pcb drc --schematic-parity --refill-zones --severity-all RPiPico_CS_int_v2.kicad_pcb
```

The accepted results, 2026-12-04:
- **ERC, 124 entries:** 4 errors, all `label_dangling` on the root sheet (MAIN_CS and MAIN_nFAULT, as
  copied from int_v1), and library-symbol and net-name warnings.
- **DRC:** nothing unconnected, and 5 warnings: 4 `silk_edge_clearance`, where J301/J302 overhang the
  edge, and the `connection_width` above.
- **Parity, 9 warnings,** accepted since int_v1: the Pico's SWD pads 41–43, which the header footprint
  leaves out, and SW301–SW303's pins 3/4.
- **Netlist:** 218 parts, 166 nets.

## License

The design in this repository is licensed under the CERN Open Hardware Licence Version 2 - Permissive
(CERN-OHL-P-2.0), in [LICENSE](LICENSE): the schematics, the board, the production files, the scripts and
the documents.

```
Copyright Bob Gamble 2026.

This source describes Open Hardware and is licensed under the CERN-OHL-P v2.

You may redistribute and modify this documentation and make products using it under the terms of the
CERN-OHL-P v2 (https://cern.ch/cern-ohl). This documentation is distributed WITHOUT ANY EXPRESS OR
IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR
PURPOSE. Please see the CERN-OHL-P v2 for applicable conditions.
```

- **The firmware** is not part of this repository. It is under the BSD 2-Clause License, in its own
  repository.
- **Library parts:** the symbols, footprints and 3D models from KiCad's libraries (CC-BY-SA 4.0, with an
  exception for designs that use them) and from SamacSys stay under their own terms.
- **The LCC logo and the power markings** on the silkscreen are the NMRA's. The licence gives no right
  to them.
