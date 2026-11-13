# RPiPico_CS_int_v2: the integrated command station, next spin

This is the next spin of `RPiPico_CS_int_v1`, the LCC/DCC command station on one board. It has:
- a Pico 2 W;
- a DRV8701E main track (8 A);
- a DRV8874 programming track;
- a DRV8874 repeater on the LCC cable's DCC pair;
- the RailCom detector;
- LCC power injection;
- the display's flat-cable connector.

The firmware is `LCC_RPiPico_CommandStation`, with `CS_BOARD_INT_V1` and `CS_TRACK_HW_ALT_V2` until
v2 needs a selection of its own.

**State (2026-11-13): a copy of `RPiPico_CS_int_v1` as ordered,** from the repo
`bocabob/RPiPico_CS_int_v1` at commit 780be43, with only the project renamed.
- Checked the same day: the netlist is identical to int_v1's (220 parts, 170 nets), and ERC and
  DRC give the same results (below).
- int_v1's bring-up has not started, so its findings are still to come
  (`LCC_RPiPico_CommandStation/int_v1_bringup.md`).

The reasoning and the dated history behind every part of this design are in three places: int_v1's
README in its own repo, and the command station repo's `command_station_design.md` and
`work_plan.md`.

## Done for v2

**The RailCom detector, read at ground level in the cutout (2026-11-13, by script, schematic only;
git is the backup).** Sheet 2, RailCom Detector. The design and its reasoning are in
`command_station_design.md`, "Next spin: read R4 at ground level in the cutout". The sheet's note has
the numbers.
- **Why it works:** in the cutout the DRV8701E brakes, with both low-side FETs on. So KIN sits at GND
  and R4 carries the RailCom current at ground level.
- **Kept:** R4 and D5/D6, the KIN and KOUT labels, and the wires between them. The main-track loss in
  D5/D6 stays.
- **Removed:**
  - the floating supply: D7–D10, C13–C18, U4 and U5;
  - the old LM393 (U6) and its reference network: R9, R10, R23 and R24;
  - R5, R21 and R22;
  - IC1 (the AND gate), U7 (the ISO6720) with C19 and C20;
  - the four PWR_FLAGs.
  The GND_ANALOG labels went with them, so that net is now named KIN everywhere. No floating ground
  is left on the board.
- **Added (6xx references):**
  - U601, an LM393BIDR (the old U6's part) on 3.3 V and GND, with its bypass C603.
  - R601/R604 (22k) take KOUT and KIN to it.
  - R603/R606 (680k to 3.3 V) bias both inputs about 103 mV up.
  - R602/R605 (2.2k) put each reference side 10.3 mV higher, so it trips at about ±10.6 mV across R4,
    5.9 mA. Change R602 and R605 together to move it, about 2.7 mA per kΩ.
  - C601/C602 (22 pF) filter; D601/D602 (BAT54WS) hold the inputs above −0.3 V.
  - There is no clamp to 3.3 V: the LM393B's inputs may go to 36 V whatever its supply. A Schottky's
    leakage through 22k would shift the threshold by millivolts.
- **Outputs:**
  - RC_DATA (R607 pull-up) goes low on current either way, through D603, as MRC's D12 does it.
  - RC_DIR (R608 pull-up) goes low on current from KIN to KOUT only. It goes to **gp15** and TP601
    (below).
  - IC601, a 74LVC1G32: RX (GP27) = RC_DATA OR GP21. MAIN_ENABLE is low only in the cutout, so RX
    idles high while the track is driven.
- **Firmware:** RX stays on GP27. The false byte at each brake's start may remain. The firmware
  already drops it. RC_DIR's reading is written (below).
- **Checked:**
  - Netlist: every new pin on its intended net, and the 24 removed parts gone.
  - Every other pin keeps exactly its connections. The net once named GND_ANALOG is now KIN.
  - ERC: the same as before, but for one `multiple_net_names` fewer (KIN/GND_ANALOG).
- **Part fields** (0805 since the change below):
  - Copied from the parts already on this board: the LM393BIDR and the 100 nF part.
  - R601–R608 are YAGEO RC0805FR/RT0805FRE parts, with Mouser numbers in YAGEO's pattern; check
    them.
  - C601/C602: Samsung CL21C220JBANNNC, LCSC C1804; C603/C604 and R607/R608 have LCSC numbers
    too (below).
  - Manufacturer numbers only, Mouser and LCSC to fill: D601–D603 (BAT54WS-7-F) and IC601
    (74LVC1G32GV,125).
- **To do in KiCad:**
  - Update PCB from Schematic: the removed parts' footprints go and the new ones come in unplaced.
  - Place U601 with R601–R606, C601/C602 and D601/D602 close together, the 22k resistors' far ends
    toward R4.
  - Take KIN and KOUT for R604/R601 from R4's own pads.
  - The floating supply's area and U7's isolation gap are free now.
  - Tidy the sheet as you like: the connections are what was checked.
- **RC_DIR on gp15 (the user, 2026-11-13; by script, schematic only).**
  - **Why gp15:** no GPIO is spare on the Pico 2 W (gp23–25 and gp29 are the radio's), and gp14 drives
    the display's reset once the board is up. gp15's Gold button is read only at boot.
  - **The LEDs:** the Gold LED (D301, R318) would have held a pull-up near 2 V, so it is removed. The
    Blue one (D312, R319) goes too, for consistency. The buttons, R310/R312, JP305/JP310 and their GND
    stay.
  - **R608 is 10k** (was 4.7k). A pressed Gold button (R310, 1k to GND) then reads about 0.35 V at
    boot, against the RP2350's 0.8 V low limit. At boot the track is off, so the comparator output
    is idle high.
  - **Keep JP334 2-3 and JP335 open** (both ship open): they would put the backlight or the touch
    interrupt on gp15.
  - Pressing Gold while the station runs only disturbs RC_DIR for that moment.
  - **Firmware (written 2026-11-13, not tried on hardware):** build with `CS_BOARD_INT_V2` in the CS
    repo's `BoardSettings.h`. After the boot-time Blue+Gold check gp15 has no pull, and PWM slice 7
    counts its falling edges in each RailCom window. A window with bytes reads KIN→KOUT with at least
    one edge per byte, KOUT→KIN with none. The LCC presence events carry it as West or East; which is
    which is set on the bench (`callbacks_presence.cpp`). Console: `rcstats`, `presence`.
  - **Checked:**
    - Netlist: GP15 now joins the Pico's pin 20, JP305, JP334, JP335, U601.7, R608, D603 and TP601.
    - The four parts are gone, the button nodes are JP305–R310 and JP310–R312, and every other pin
      is as before.
    - ERC: one more `multiple_net_names` (GP15/RC_DIR, expected).
  - **In KiCad:** Update PCB from Schematic. D301/R318/D312/R319 go, and gp15 needs a track to
    RC_DIR.
- **Before the layout is settled:** the scope check in `int_v1_bringup.md` B6 confirms the idea.
  Alt v2 can run it now, with the same R4 and D5/D6.

**0805 as the standard SMD size (the user, 2026-11-13; by script, schematic only).** Every 1206
resistor, capacitor and LED went to 0805 (62 parts), unless a larger part is needed to meet a
specification. The netlist is unchanged but for footprints and part fields, values included, and so
is ERC.
- **Larger on purpose:**

  | Parts | Size | Why |
  |---|---|---|
  | C3, C10, C105, C202, C208, C209 | 1206, 10 µF 50 V | On VM, up to 24 V. DC bias leaves an 0805 much less of its capacitance |
  | C401, C407 | 1206, 10 µF 50 V | U401's and U402's inputs, on VM, for the same reason |
  | C405, C406, C411, C412, C413 | 1206 | The regulators' output capacitance, at 5 V and 12–15 V, which their stability was worked out on |
  | FB401 | 1206 ferrite | Rated 3 A |
  | L301, L401 | 1210 | Power inductors, about 3 A |
  | R7, R8 | 2512, 1 W | The repeater's series resistors (Phase 8) |
  | R201 | 2512, 3 W | The main track's current sense |
  | R4 | through-hole, 2 W | The RailCom sense resistor |
  | F301, F302 | 1812 PTC | 30 V and 0.5 A are not made in 0805 |

- **Fields updated where the old ones named a 1206 part:**
  - YAGEO resistors: RC1206/RT1206 to the RC0805/RT0805 part of the same value, with Mouser
    numbers in YAGEO's pattern; R210/R211 to RC0805FR-072R2L.
  - 100 nF bypass parts: the board's Würth 885012207045 (16 V) where the voltage is 3.3–5 V, and
    Samsung CL21B104KBCNFNC (50 V) on VM (C402, C408).
  - C403/C409: the board's Murata 1 µF 25 V part.
  - The node sheet's LEDs: the board's Lite-On 0805 LEDs (green LTST-C171GKT). Their old LCSC
    number, C2297, was the same for every colour. The yellow and blue ones (D301, D312) were
    removed later for RC_DIR.
- **Footprint only:** the node sheet's other resistors and capacitors, and the Power Supplies
  sheet's, which had no part numbers.
- **In KiCad:** Update PCB from Schematic, with footprints updated: the 0805 footprints replace
  the 1206 ones in place, and the spacing around them can shrink.

**LCSC numbers for JLC (2026-11-13; by script, schematic only).**
- **Where they come from:**
  - the 0805 node board that JLCPCB built: `KiCad/LCC-Pico-Node_v3`,
    `jlcpcb/production_files/BOM-LCC-Pico-Node_v3_0D - 0805.csv`;
  - LCSC's own product pages, read the same day for package, value and rating.
- **Rule:** a number goes in only where the field was empty or provably wrong; existing numbers that
  could not be shown wrong were left. The Mouser part and the LCSC part can differ: both meet the
  value and rating.
- **The numbers used, all 0805:**

  | Value | LCSC | Part |
  |---|---|---|
  | 100 nF | C49678 | YAGEO CC0805KRX7R9BB104, 50 V X7R |
  | 1 µF | C28323 | Samsung CL21B105KBFNNNE, 50 V X7R |
  | 10 nF | C1710 | Samsung CL21B103KBANNNC, 50 V X7R |
  | 22 pF | C1804 | Samsung CL21C220JBANNNC, 50 V C0G (now C601/C602's part number too) |
  | 4.7 µF / 22 µF | C1779 / C45783 | Samsung, 25 V X5R: only on the 3.3–5 V parts |
  | 10k / 1k / 4.7k | C17414 / C17513 / C17673 | UNI-ROYAL 0805W8F, 1 % |
  | 73.2k | C422816 | UNI-ROYAL, 0.5 %, as the JLC build (was C2849334, a 0.1 % part) |
  | 3.3 µH, L301 | C337905 | Murata 1277AS-H-3R3M=P2, the same part |

- **Wrong numbers fixed:**
  - C1525 (an 0402 100 nF) on C104, C108, C8 and C9.
  - C307331 (an 0402 100 nF) on C106, C12, C402 and C408.
  - C163440 (an 0402 47k, 5 %) on R2, R107 and R108 (10k) and on R1 and R110 (47k, now empty).
  - C28636 (560 Ω) on R307, R310, R312, R318 and R319 (1k) and on R316 and R317 (4.7k).
  - C17837 (820 Ω) on R306 (1k).
  These came from the node board, where those parts once had other values, or from 0402 parts.
- **Still to check:**
  - C226851 is on both R112 (24k3) and R113 (15k4): one of them is wrong.
  - Not verified: C113/C114's C575473, C11/C110's C1729, and the Lite-On LEDs' C72043/C72038.
  - Y301 keeps C1985542, the Abracon ABM3 its part number names (18 pF load, as C313/C314 suit).
    The JLC build used C1986264, which LCSC lists as an NDK NX5032GA with an 8 pF load.
  - IC305 (24LC256) has no LCSC number. The JLC build used a ROHM BR24G256F, C90485.
  - C4–C7's part number is the 16 V CL21A226MOQNNNE, while their LCSC part, C45783, is the 25 V one.
- **Still without an LCSC number (values not on the JLC-built board):**
  - R120, R401, R403 (100k);
  - R121 (9.1k), R202 (3.74k), R204 (33K), R209 (2.2K), R212/R213 (10R);
  - R1, R110, R207 (47K);
  - R402 (24.9k), R404 (9.09k), R405 (40.2k);
  - R601–R606 (22k, 2.2k, 680k);
  - C211 (22 nF);
  - D201 (red);
  - the larger parts: C202, C208, C209, C401, C407, C405, C406, C411, C412, C413, L401, FB401, R7
    and R8;
  - the DNP snubbers and C214.
  The JLCPCB plugin can assign them when the order is built.

**The repeater's PTCs (2026-11-13, by script, schematic only; git is the backup).** Root sheet:
R7 → **F1** → ALT_L and R8 → **F2** → ALT_H.
- **Why:** a held short at the LCC jack put about a quarter of VM, in watts, into each of R7/R8
  (`command_station_design.md`, "Output protection"; `work_plan.md` Phase 8).
- **The part:** Bel **0ZCG0020AF2C**, 1812, on the FUSC4632X70N footprint that F301/F302 use. It
  holds 200 mA and trips at 400 mA, rated 60 V and 40 A. It is 0.8 Ω new and up to 5 Ω after a trip.
- **R7/R8 stay at 2.2 Ω.** With the PTCs the loop is about 6.2 Ω, so a short's peak is VM/6.2:
  3.9 A at 24 V, under U1's 6 A overcurrent minimum.
- **In a short:**
  - U1's chopping still holds the average near 0.5 A. The PTCs see about √(peak × 0.5) RMS: 0.85 A
    at 9 V (2.1 × their trip) and 1.4 A at 24 V (3.5 ×).
  - So they should trip in seconds at 9 V and well under a second at 24 V; the bench confirms it.
    Meanwhile R7/R8 take 1.6–4.3 W each.
  - Once tripped, a PTC passes only about its own 0.8 W dissipation over VM, about 30 mA at 24 V.
    The pair's DCC stops until the short is removed and the PTC cools.
- **The cost:**
  - The repeater's capacity drops from U1's 476 mA to about 200 mA, less when warm. That is about
    7–9 of our Boosters (22 mA each) at 24 V, and 11–14 at 15 V.
  - ±8.5 V into 100 Ω now needs VM ≥ 9.0 V with the PTCs cold, and 9.7 V after a trip (it was
    9 V).
  - The S-9.1.2 §5 label's current becomes about 200 mA.
- **Why not a larger PTC:** 0ZCG0030 and 0ZCG0035 (300/350 mA hold) would trip at only 1.3–2.2
  times their rating, which can take tens of seconds. R7/R8 would take 2.5–5 W all that time.
- **Not done:** U1's nFAULT or IPROPI to the Pico. No GPIO is spare.
- **Checked:**
  - Netlist: R7.2–F1.1 and R8.2–F2.1 on nets of their own; F1.2 on ALT_L and F2.2 on ALT_H, with
    exactly ALT_L's and ALT_H's other pins; every other pin as before.
  - ERC: unchanged.
- **Part fields:** Mouser 530-0ZCG0020AF2C, in the pattern of F301's 530-0ZCG0050AF2C (check
  it). LCSC to fill.
- **In KiCad:** Update PCB from Schematic. Put F1/F2 beside R7/R8: their heat helps the PTCs trip.
- **On the bench (int_v2):** a short at the jack at 12 V, then 24 V. Expect U1 chopping, then
  F1/F2 tripping within seconds. Take R7/R8's temperature, then check that DCC returns once the
  short is gone.

## Planned for v2

- **R11's Description field** still describes the part it was copied from ("taps KOUT into the
  comparator pair's shared sense node").
- Whatever int_v1's bring-up finds.

Kept on purpose: F301/F302, the LCC injection PTCs, stay 0ZCG0050AF2C (500 mA hold, the user,
2026-11-12).

## Checks as copied

Run with KiCad 10's `kicad-cli`. The results are the same as int_v1's.

```
kicad-cli sch erc RPiPico_CS_int_v2.kicad_sch --severity-all
kicad-cli pcb drc --schematic-parity --severity-all RPiPico_CS_int_v2.kicad_pcb
```

- **ERC, 130 entries:**
  - 4 errors, all `label_dangling` on the root sheet: MAIN_CS and MAIN_nFAULT, two each;
  - warnings: 82 `lib_symbol_mismatch`, 21 `lib_symbol_issues`, 21 `multiple_net_names`,
    1 `same_local_global_label` and 1 `pin_to_pin`.
- **DRC with schematic parity, 13 warnings:**
  - 4 `silk_edge_clearance`;
  - 9 parity warnings, accepted in int_v1: the Pico's debug pads 41–43, and SW301–SW303 pins 3/4,
    which the footprints have and the symbols do not.

## Files

| File | What it is |
|---|---|
| `RPiPico_CS_int_v2.kicad_pro` / `.kicad_sch` / `.kicad_pcb` | The project, the root sheet (page 1) and the board |
| `RailComDetector.kicad_sch` | Page 2, RailCom Detector |
| `MainDriver_DRV8701E.kicad_sch` | Page 3, Main Track Driver. Edited in KiCad since 2026-09-30 |
| `LCC-Pico-Node_v3-1 - 1206.kicad_sch` | Page 4, the LCC node (the v3.1 node board, merged in) |
| `PowerSupplies.kicad_sch` | Page 5, Power Supplies: U401 for 5 V, U402 for LCC injection |
| `jlcpcb/project.db` | The JLCPCB plugin's part assignments |
| `silkscreenvalues.py` | Puts R and C values on the silkscreen; run it from the PCB editor's scripting console |
| `sexp_util.py`, `check_balance.py` | Helpers for editing schematics by script |
| `v3-1_isolation_and_power_modes.md` | The v3.1 node's notes on LCC grounds, CAN protection and the power select |

Not in this folder, all in int_v1's repo:
- int_v1's gerbers, production files, schematic PDF and parts-order notes;
- the display adapter and standalone node projects;
- the alt v2 BOM;
- the one-time scripts that built int_v1 (`derive_v2_from_alt.py`, `generate_main_driver.py`,
  `renumber_node_refs.py`).
