# Changelog: the integrated command station board

The design history of `RPiPico_CS_int_v2`, the board's int_v2 revision, oldest first: the entries
refer to one another as "above" and "below". Until 2026-12-04 it was the README;
[README.md](README.md) now describes the repository. In the entries, "you" and "the user" both mean
the board's designer.

int_v1's own history is its README, at this repository's `int_v1` tag.
The Booster board's CHANGELOG (repository `LCC_RPiPico_Booster_Board`, KiCad project
`RPiPico_Booster_int_v2`) has its side of the changes made on both boards.

## Summary

**State (2026-12-20): the board is built (tag `int_v2`), and its bring-up passed.** Every schematic
change below is on it.
- **The start, 2026-11-13:** a copy of `RPiPico_CS_int_v1` as ordered, from the repo
  `bocabob/RPiPico_CS_int_v1` at commit 780be43, with only the project renamed. The netlist was
  identical to int_v1's (220 parts, 170 nets), and ERC and DRC gave the same results ("Checks as
  copied", below).
- **The schematic since**, by script unless noted ("Done for v2", below):
  - the RailCom detector read at ground level (2026-11-13);
  - RC_DIR on gp15, with the Blue and Gold button LEDs removed and R608 10k (2026-11-13);
  - 0805 as the standard SMD size, and LCSC numbers for JLC (2026-11-13);
  - the repeater's PTCs F1/F2 (2026-11-13);
  - part consolidation and one value format (2026-11-14);
  - Y301's Mouser number (2026-11-21);
  - J316 removed, the EEPROM on +3V3 (2026-11-28, by you in KiCad, with the sheets tidied);
  - the last 1206 capacitors and FB401 to 0805, with C414–C417 added (2026-11-28);
  - four test points removed (by you in KiCad, with the board);
  - the parts for JLC's build (2026-11-30 to 12-01): LCSC numbers on every assembled part, Y301 a
    3225 four-pad crystal with C313/C314 at 18 pF, the buttons' and J311's parts, and the Pico out of
    the BOM;
  - a switched 5 V fan header, J402 (2026-12-01; placed and routed by you the same day).
- **The board, redrawn by you (2026-11-29 to 12-01):** 150 × 100 mm, four layers, with the Pico 2 W
  on headers on the back. Every change above has been through Update PCB from Schematic, the last on
  2026-12-01, so the older items' "In KiCad" lines are done. The checks are in "Checks now", below.
- **int_v1's bring-up** passed 2026-11-24, the layout run last
  (`LCC_RPiPico_CommandStation/int_v1_bringup.md`). It ran with the Booster's int_v1 on the layout
  2026-11-26 and 2026-11-28. What it found for this board is in "Planned for v2", below: the
  repeater's label, D5/D6's heat, and the loaded edge at 24 V.
- **int_v2's bring-up** passed 2026-12-20, the layout run with the Booster's int_v1 last
  (`LCC_RPiPico_CommandStation/int_v2_bringup.md`; "2026-12-20", below).
- **The ground-level detector's idea**, not confirmed when the schematic was drawn (its scope check,
  `int_v1_bringup.md` B6 step 4, was optional on int_v1 and not run), is confirmed on int_v2 itself
  (its B6, 2026-12-19; "2026-12-20", below).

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
- **Larger on purpose** (the capacitors and FB401 that were in this list went to 0805 on 2026-11-28,
  below):

  | Parts | Size | Why |
  |---|---|---|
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
    The JLC build used C1986264, which LCSC lists as an NDK NX5032GA with an 8 pF load. (Y301 is a
    3225 crystal since 2026-11-30: "Parts for the JLC build", below.)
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

**Part consolidation and one value format (2026-11-14, both v2 boards, by script, schematic only;
git is the backup).** The user's rules:
- one format for values;
- no tolerance in a resistor's value unless it is tighter than 1 %, since 1 % is the standard;
- ratings and other selection specifications go in the Description.

- **Value format.** It follows the JLC-built node board's BOM:

  | Kind | Format |
  |---|---|
  | Resistors | `10mR`, `2.2R`, `10R`, `1K`, `4.7K`, `100K` |
  | Capacitors | `22pF`, `100nF`, `4.7uF` |
  | Inductors | `4.7uH` |
  | LEDs | `LED_Green`, `LED_Red`, … |
  | Semiconductors | The device name, without package or reel codes: `DRV8874`, `LM393B`, `LMR33630B`, `74LVC1G32`. Those codes stay in the part-number fields |

  Y301 is `40MHz` and FB401 is `120R@100MHz`.
- **The standard resistor** is 0805, 1 %, 1/8 W.
  - Every one names YAGEO RT0805FRE07…L, the thin-film series you buy, with its Mouser number in
    YAGEO's pattern.
  - These parts you already have are the same resistors: the 13-inch-reel RT0805FRE13… (10K, 10R,
    2.2K), RT0805FRD071KL (1K) and RT0805DRE0733KL (33K, 0.5 %).
  - R120's 0.5 % part is now 1 %.
  - Only R4, R7/R8, R201 and the DNP snubbers R210/R211 are different, and their descriptions say
    how. The Booster adds R501.
- **Capacitors.** Every description starts with the rating and dielectric its line needs, then
  what the part does.
  - Each line names one Mouser part and one LCSC part, and both meet the line. The Mouser part is
    the one you already have, where one meets it.
- **Merged (both boards):**
  - **100 nF:** four parts become one, Samsung CL21B104KBCNFNC, 50 V X7R, which you have. The four
    were Würth and KEMET 16 V, Samsung and YAGEO 50 V. Your 16 V Würth and KEMET stock still
    suits any 100 nF that is not on VM.
  - **1 µF 0805:** the 10 V Samsung and the 25 V Murata become the Murata, 25 V X7R.
  - **22 nF:** C211's 16 V Würth and C11/C110's Samsung become Samsung CL21B223JBANNNC, 50 V X7R,
    the one you bought.
  - **10 nF:** C322 joins C113/C114's Walsin, which is C0G 16 V and in stock. All three take LCSC
    C1710 (X7R 50 V).
  - **10 µF 1206:** C413 (25 V, no part) and C401/C407 join the TDK 50 V of C3/C10/C105/C202/
    C208/C209.
  - **22 µF 1206:** C405/C406/C411/C412 are all YAGEO CC1206KKX5R8BB226 (bought for int_v1), LCSC
    C12891.
  - **22 µF 0805:** the line is 16 V X5R. Both the 16 V Samsung you have and LCSC's C45783 (25 V)
    meet it, which settles the C4–C7 note above.
  - **47K → 10K** (the user, 2026-11-14):
    - R1, Q1's gate pull-down: D1's current at 24 V goes from 0.3 to 1.4 mA.
    - R110, the SVC_nFAULT pull-up.
    - R207, the nFAULT/SNSOUT pull-up: faster edges for the chop counter.

    No 47K is left.
- **Merged (this board only, the user, 2026-11-14):**
  - R404 9.09K → 9.1K: the injection supply gives 11.99 V, and 14.48 V on the 15 V setting.
  - R305 3K → 10K: the LCC power LED D304 runs at about 1.3 mA at 15 V, like the other LEDs on 15 V.
- **Considered and left:**
  - R315 6.8K and R304 22.1K: the node board's values.
  - R112 24.3K: its trip current, and the firmware's scale for it.
  - The Booster's R505 24K: 24.9K would put its watchdog's longest time past S-9.1.2's 30 ms.
- **Fields corrected:**
  - **One LCSC field.** The node sheet's `LCSC` is now `LCSC Part #`, as on the other sheets, so
    a BOM has one column for it.
  - **Wrong LCSC numbers, cleared** (checked on LCSC's pages, 2026-11-14):
    - C226851, on R112 and R113, is an 0402 1.43K.
    - C72043 and C72038, on the green and yellow LEDs, are 0603 Everlight LEDs.
    - J2's C409115 is J1's connector.

    The spaces after C1/C2's and D2's numbers are gone too.
  - **LCSC numbers checked the same day and now on more parts:**

    | LCSC | Part |
    |---|---|
    | C1729 | 22 nF 50 V X7R |
    | C13585 | 10 µF 50 V X5R 1206 |
    | C12891 | 22 µF 25 V X5R 1206 |
    | C1779 | 4.7 µF 25 V X5R |
    | C45783 | 22 µF 25 V X5R |

  - **Descriptions that were wrong:**

    | Parts | Said | Now |
    |---|---|---|
    | The 10 µF 1206s | X7R | X5R, which the part is |
    | R4 | 1.5 Ω 3 W | 1.8 Ω, a 3 W, 5 % PNP300 |
    | R203 | VREF = 2.34 V | 2.40 V |
    | R3, R6, R11, R15–R18 | the RailCom divider's text ("taps KOUT…") | what each one does; R11 was the open item here |
    | D1 | a PDZ10B | the MM3Z10B fitted |
    | TP601 | no GPIO | RC_DIR, also on gp15 |
    | RPiPico301 | a Robotdyn Mega Pro's SnapEDA fields | Raspberry Pi; those fields removed |

  - **The parts bought for int_v1 replace the sheets' first picks:**
    - D401: SSA34-E3/61T.
    - D601–D603: Panjit BAT54WS_R1_00001.
    - U401/U402: LMR33630BDDA, the tube.
    - FB401: Murata BLM31PG121SN1L.
    - L402: Bourns SRN6045TA-100M.
    - C302: Nichicon UCV1V471MNL1GS.
    - R7/R8: their maker had been in the part-number field.
    - IC303 has its MCP2562FDT-E/SN fields again.
- **Result.** Distinct passive parts, by part number (or by value where none was named):

  | | Before | After |
  |---|---|---|
  | This board | 57 | 38 |
  | Booster | 53 | 38 |
  | Both together | 64 | 43 |

  Every part with the same value and footprint now names the same part, Mouser number and LCSC
  number.
- **Checked:**
  - Netlist: every net has the same pins as before (164 nets, 212 parts).
  - ERC: the same 126 entries as the committed sheets.
  - Every R, C and L value matches the format above.
- **Not looked up:** the Mouser numbers in a maker's pattern for parts you haven't bought. These
  are:
  - the resistors other than 3.74K, 15.4K, 24K and 24.3K;
  - CL21C220JBANNNC, CL21A475KAQNNNE and CL21A106KAYNNNE;
  - MCP2562FDT-E/SN.

  Mouser's BOM tool will flag a wrong one.
- **Still without an LCSC number:**
  - R112, R113, R120, R121, R202, R204, R209, R212/R213, R401–R405, R601–R606, R4, R7/R8;
  - every LED, D401, D601–D603, IC601, U120, U401/U402, U601, FB401, L401, L402;
  - the connectors, and IC305 (the JLC build's BR24G256F is C90485).

  The JLCPCB plugin can assign them. Its `jlcpcb/project.db` is int_v1's (2026-11-02).
- **In KiCad:** Update PCB from Schematic: values and fields only, no footprint changes. Then rerun
  `silkscreenvalues.py`, since R and C values are on the silkscreen.

The two boards' passives:

| Value | Size | Spec | Part | Mouser | LCSC | CS | Booster |
|---|---|---|---|---|---|---|---|
| 18pF | 0805 | 50 V C0G | CL21C180JBANNNC | 187-CL21C180JBANNNC | C1797 | C313 C314 | C313 C314 |
| 22pF | 0805 | 50 V C0G | CL21C220JBANNNC | 187-CL21C220JBANNNC | C1804 | C601 C602 | C601 C602 |
| 470pF | 0805 | 50 V C0G | CC0805JRNPO9BN471 | - | C62771 | - | C505 |
| 1nF | 0805 | 50 V C0G | GRM2165C2A102JA01D | 81-GRM2165C2A102JA1D | - | C214 (DNP) | C214 (DNP) |
| 2.2nF | 0805 | 100 V X7R | 0805B222K101CT | 791-0805B222K101CT | - | C212 C213 (DNP) | C212 C213 (DNP) |
| 10nF | 0805 | 16 V, X7R or C0G | 0805N103J160CT | 791-0805N103J160CT | C575473 (C113 C114), C1710 (C322) | C113 C114 C322 | C322 |
| 22nF | 0805 | 50 V X7R | CL21B223JBANNNC | 187-CL21B223JBANNNC | C1729 | C11 C110 C211 | C211 |
| 100nF | 0805 | 50 V X7R | CL21B104KBCNFNC | 187-CL21B104KBCNFNC | C49678 | C8 C9 C12 C104 C106 C108 C120 C121 C201 C204 C207 C303 C306 C315 C319 C402 C404 C408 C410 C603 C604 | C120 C201 C204 C207 C303 C306 C309 C315 C319 C402 C404 C501–C504 C507–C509 C603 C604 |
| 1uF | 0805 | 25 V X7R | GRM219R71E105MA88J | 81-GRM219R71E105MA8J | C28323 | C203 C205 C206 C318 C403 C409 | C203 C205 C206 C318 C403 C506 |
| 4.7uF | 0805 | 16 V X5R | CL21A475KAQNNNE | 187-CL21A475KAQNNNE | C1779 | C316 | C316 |
| 10uF | 0805 | 25 V X5R | CL21A106KAYNNNE | 187-CL21A106KAYNNNE | C15850 | - | C307 C308 |
| 10uF | 0805 | 50 V X5R | GRM21BR61H106KE43L | 81-GRM21BR61H106KE3L | C440198 | C3 C10 C105 C202 C208 C209 C401 C407 C413 C416 C417 | C3 C202 C208 C209 C401 C416 |
| 22uF | 0805 | 25 V X5R | CL21A226MAQNNNE | 187-CL21A226MAQNNNE | C45783 | C4–C7 C304 C305 C311 C312 C405 C406 C411 C412 C414 C415 C418 | C4–C7 C304 C305 C311 C312 C405 C406 C414 C418 |
| 100uF | 8 x 10.5 | 35 V | A768KE107M1VLAE036 | 80-A768KE107M1VLAE36 | C1517679 | C1 C2 | C1 C2 |
| 220uF | 10 x 10.5 | 50 V, low ESR | A786MW227M1HLAV011 | 80-A786MW227M1HLAV11 | C165634 | C210 | C210 |
| 470uF | 8 x 10 | 35 V | UCV1V471MNL1GS | 647-UCV1V471MNL1GS | C48935389 | C302 | C302 |

| Value | Size | Part | Mouser | LCSC | CS | Booster |
|---|---|---|---|---|---|---|
| 10mR | 2512, 3 W | CRA2512-FZ-R010ELF | 652-CRA2512FZR010ELF | C840621 | R201 | R201 |
| 1.8R | TH, 3 W, 5 % | PNP300JR-73-1R8 | 603-PNP300JR-73-1R8 | - | R4 | R4 |
| 2.2R | 0805 | RC0805FR-072R2L | 603-RC0805FR-072R2L | - | R210 R211 (DNP) | R210 R211 (DNP) |
| 2.2R | 2512, 1 W | RC2512FK-072R2L | 603-RC2512FK-072R2L | C876260 | R7 R8 | - |
| 10R | 0805 | RT0805FRE0710RL | 603-RT0805FRE0710RL | C17415 | R212 R213 | R212 R213 |
| 1K | 0805 | RT0805FRE071KL | 603-RT0805FRE071KL | C17513 | R208 R306 R307 R310 R312 R406 | R208 R306 R307 R310 R312 R406 R502 R503 |
| 1K | 2512, 1 W | AC2512FK-071KL | 603-AC2512FK-071KL | C54315 | - | R501 |
| 2.2K | 0805 | RT0805FRE072K2L | 603-RT0805FRE072K2L | C17520 | R209 R602 R605 | R209 R602 R605 |
| 3.74K | 0805 | RT0805FRE073K74L | 603-RT0805FRE073K74L | C65649 | R202 | R202 |
| 4.7K | 0805 | RT0805FRE074K7L | 603-RT0805FRE074K7L | C17673 | R316 R317 R607 | R316 R317 R504 R506 R607 R608 |
| 6.8K | 0805 | RT0805FRE076K8L | 603-RT0805FRE076K8L | C17772 | R315 | R315 |
| 9.1K | 0805 | RT0805FRE079K1L | 603-RT0805FRE079K1L | C17855 | R121 R404 | R121 |
| 10K | 0805 | RT0805FRE0710KL | 603-RT0805FRE0710KL | C17414 | R1 R2 R3 R6 R11 R15–R18 R107 R108 R110 R203 R207 R305 R309 R313 R314 R608 | R1 R2 R3 R6 R15 R107 R203 R207 R309 R313 R314 |
| 15.4K | 0805 | RT0805FRE0715K4L | 603-RT0805FRE0715K4L | C17466 | R113 | - |
| 22K | 0805 | RT0805FRE0722KL | 603-RT0805FRE0722KL | C17560 | R601 R604 | R601 R604 |
| 22.1K | 0805 | RT0805FRE0722K1L | 603-RT0805FRE0722K1L | C865310 | R304 | R304 |
| 24K | 0805 | RT0805FRE0724KL | 603-RT0805FRE0724KL | C17575 | - | R505 |
| 24.3K | 0805 | RT0805FRE0724K3L | 603-RT0805FRE0724K3L | C17569 | R112 | - |
| 24.9K | 0805 | RT0805FRE0724K9L | 603-RT0805FRE0724K9L | C17571 | R402 | R402 |
| 33K | 0805 | RT0805FRE0733KL | 603-RT0805FRE0733KL | C17633 | R204 | R204 |
| 40.2K | 0805 | RT0805FRE0740K2L | 603-RT0805FRE0740K2L | C17678 | R405 | - |
| 73.2K | 0805 | RT0805FRE0773K2L | 603-RT0805FRE0773K2L | C422816 (0.5 %) | R303 | R303 |
| 100K | 0805 | RT0805FRE07100KL | 603-RT0805FRE07100KL | C149504 | R120 R401 R403 R407 | R120 R401 R407 |
| 680K | 0805 | RT0805FRE07680KL | 603-RT0805FRE07680KL | C17797 | R603 R606 | R603 R606 |

Inductors and the ferrite: L301 3.3uH (1277AS-H-3R3M=P2, C337905), L401 4.7uH (shielded 1210,
Isat 3 A or more; no hand-build part named yet, JLC's is C5832399 since 2026-11-30), L402 10uH
(SRN6045TA-100M, C2046332, CS only), FB401 120R@100MHz.
FB401 is the 0805 BLM21PG121SN1D (C79382) on this board since 2026-11-28 (below), and on the
Booster since 2026-11-29. FB402, the fan's (2026-12-01, on both boards), is the same part.

**J316 removed: the EEPROM on +3V3 (the user, 2026-11-28, in KiCad).** Node sheet.
- **Why:**
  - J316 (NVM Power Sel) put IC305 (the 24LC256) and its I2C pull-ups R313/R314 on +5V or +3V3.
  - It shipped open, so int_v1's build had to bridge it 2-3. Without that the station had no
    configuration memory (`int_v1_bringup.md`, "J316 bridged 2-3").
  - On +5V the pull-ups would take the Pico's Wire1 pins to 5 V, so +3V3 is the only right
    setting. The 24LC256 is rated 2.5-5.5 V.
- **Now:**
  - IC305's VDD (pin 8), R313/R314, JP306-JP309's common side and C304 are on +3V3.
  - +3V3's PWR_FLAG is #PWR036 on the root sheet. #PWR0305, the flag the separate net had, goes.
- **Checked (2026-11-28, against the commit before):**
  - Netlist: J316 is gone, and the net that was Net-(IC305-VDD) is part of +3V3. That leaves 211
    parts and 163 nets, and every other pin keeps its connections.
  - R603 is drawn end for end, which swaps its two pins between RC_OUT_T and +3V3. That changes
    nothing.
  - The rest of the evening's changes are drawing only: the sheets tidied, and their title blocks.
  - The first save left the T where the pull-ups' wire meets C304's, at (116.84, 43.18), without a
    junction, so IC305's net had no supply. The junction is in now.
  - #PWR0305 deleted: until then the merged net had two PWR_FLAGs, a `pin_to_pin` error.
  - ERC: 125 entries, the committed 126 less J316's `lib_symbol_mismatch`. The +3V3/IOREF
    `multiple_net_names` warning now names #PWR020 instead of #PWR0125, the same warning.
- **In KiCad:** Update PCB from Schematic. J316's footprint goes, and the EEPROM side's tracks
  become +3V3. The stubs that ran to J316's pads are left to clean up. A v2 build has no J316 to
  bridge.

**The last 1206 capacitors and FB401 to 0805, with C414–C417 added (the user, 2026-11-28, by script;
git is the backup).** For JLCPCB's assembly, as many 0805 parts as possible. No resistor was 1206
any more. These stay larger: the electrolytics, R4, R7/R8, R201, the PTCs, and L301/L401/L402.
- **What was in the way: DC bias.** These capacitors sit on 5–24 V, where an X5R keeps little of its
  value. The makers' measured curves (Samsung's and Murata's product pages, read 2026-11-28):

  | Part | 5 V | 12 V | 14.5 V | 24 V |
  |---|---|---|---|---|
  | 10 µF 50 V 1206, Samsung CL31A106KBHNNN (C13585) | 73 % | 34 % | about 27 % | 13.5 % |
  | 10 µF 50 V 0805, Murata GRM21BR61H106KE43 (C440198) | 64 % | 26 % | about 21 % | 12.4 % |
  | 22 µF 25 V 1206, Samsung CL31A226KAHNNN (C12891) | 62 % | 26 % | about 20 % | - |
  | 22 µF 25 V 0805, Samsung CL21A226MAQNNN (C45783) | 49 % | 19 % | about 14 % | - |

  - On VM at 24 V the 1206 buys almost nothing: 1.35 µF against 1.24 µF.
  - The 22 µF outputs lose about a quarter in 0805, so each regulator output gets a third 0805.
- **JLCPCB:** C13585 and C12891, the 1206 parts, are Basic, and so are their replacements C440198 and
  C45783, so the assembly fees do not change. FB401 is Extended either way: the 1206 is C85841, the
  0805 C79382.
- **The changes:**

  | Parts | Was (1206) | Now (0805) | Effective, was → now |
  |---|---|---|---|
  | C3, C10, C105 (DRV8874s' VM), C202, C208, C209 (DRV8701E's bridge) | 10 µF 50 V | 10 µF 50 V, GRM21BR61H106KE43L | 1.35 → 1.24 µF each at 24 V |
  | C413 (INJ_OUT) | 10 µF 50 V | the same | 2.7 → 2.1 µF at 14.5 V |
  | C401 + **C416** (U401's input), C407 + **C417** (U402's input) | 10 µF 50 V, one each | the same, two each | 1.35 → 2.5 µF at 24 V |
  | C405, C406 + **C414** (+5V) | 22 µF 25 V, two | 22 µF 25 V, CL21A226MAQNNNE, three | 27 → 32 µF |
  | C411, C412 + **C415** (12–15 V, before D401) | 22 µF 25 V, two | the same, three | 9.0 → 9.5 µF at 14.5 V |
  | FB401 | BLM31PG121SN1L: 120 Ω, 3.5 A, 20 mΩ | BLM21PG121SN1D: 120 Ω, 3 A, 30 mΩ | - |

- **Why it is safe:**
  - The DRV8701 and DRV8874 datasheets ask for 0.1 µF ceramic at VM plus VM-rated bulk, and the
    DRV8874's says the bulk can be ceramic or electrolytic. C1/C2 and C210 are that bulk, so the
    10 µF ceramics at the drivers are extra local capacitance.
  - The LMR33630's compensation is set for its component table: 2 × 22 µF at 5 V and 4 × 10 µF at
    12 V, rated values. The outputs keep at least the effective capacitance int_v1 has.
- **The 22 µF 0805 line is 25 V now** (was 16 V, CL21A226MOQNNNE), because C411/C412/C415 sit at up
  to 15 V. C4–C7, C304, C305, C311 and C312 name it too, so the board has one 22 µF part. Your 16 V
  stock still suits those eight, on 3.3–5 V, for a hand build. It does not suit C405, C406 or C414:
  at 5 V the 16 V part keeps 37 % (Samsung's curve, read 2026-11-29), so three of them would give
  24.7 µF, under int_v1's 27 µF. Samsung lists CL21A226MAQNNN as not
  recommended for new designs (the replacement is CL21A226MAYNNN, LCSC C602037, Extended); JLCPCB
  has over 4 million of C45783 as a Basic part.
- **Found on the way, int_v1 the same:** TI asks for at least 10 µF of effective ceramic at the
  LMR33630's input, and a 220 nF high-frequency bypass. At 24 V int_v1 has about 1.35 µF and 100 nF
  (C402/C408). It ran at 24 V without trouble (`int_v1_bringup.md` B9). C416/C417 double the ceramic;
  reaching 10 µF at 24 V would take about eight 0805s.
- **On the sheet (Power Supplies):** each new capacitor is drawn beside its partners with its own GND
  symbol (#PWR0529–#PWR0532). The regulator capacitors are now 11.43 mm apart, so every label
  clears the next part. C402/C408 moved 7.62 mm right, C412 2.54 mm left, and D401 2.54 mm right;
  C414 sits on the +5V rail past the +5V symbol.
- **Checked (against the commit before):**
  - Netlist: 215 parts, 163 nets. The only connection changes are the four new parts: C414 on
    +5V, C415 on Net-(D401-A), C416 on VINPUT and C417 on VM, each to GND.
  - Part fields: every changed part names its line's footprint, maker, part number, Mouser number
    and LCSC number, and the descriptions lost ", 1206" (the 22 µF ones say 25 V).
  - ERC: the same 125 entries. Two `multiple_net_names` warnings name another member of the same
    net (#PWR0125 for #PWR020, GP14 for T_RST).
- **Not looked up:** the Mouser numbers 81-GRM21BR61H106KE3L and 81-BLM21PG121SN1D (Murata's
  pattern) and 187-CL21A226MAQNNNE (Samsung's; with the part NRND, Mouser may not stock it). JLCPCB
  is the build, so they matter only for a hand build.
- **In KiCad:** Update PCB from Schematic. The 1206 footprints become 0805 in place, and C414–C417
  come in unplaced:
  - C416 and C417 against U401's and U402's pins 1–2, beside C401/C402 and C407/C408;
  - C414 with C405/C406, and C415 with C411/C412, before D401.

  Then rerun `silkscreenvalues.py` for the new parts' values.
- **The Booster** went through the same pass on 2026-11-29 (its CHANGELOG). Its C414 and C416 were
  added as here. C506, its watchdog's timing capacitor, joined the 1 µF 0805 line: at 3.3 V an X7R
  rated 25 V or more changes only about 1 %.

**The board redrawn (the user, 2026-11-29 to 12-01, in KiCad).**
- **Outline:** 150 × 100 mm, four layers. GND is poured on all four, and the main track's nets (VM,
  VTRACK, MAIN_OUT1, KIN, KOUT) have their own pours on all four.
- **The Pico 2 W on 2.54 mm headers, on the back:** `LCC:RPi_Pico_Headers_RF_Keepout`, made
  2026-11-29 in the shared LCC library.
  - The footprint has no castellations, no holes for the USB connector's legs and no SWD end pads
    (41–43).
  - It keeps the antenna keep-outs of `LCC:RPi_Pico_SMD_TH_RF_Keepout`.
  - The Pico is hand-mounted, so its symbol is out of the BOM and the position files ("Parts for the
    JLC build", below).
- **Test points removed:** TP202 (KIN), TP203 (MAIN_CS), TP204 (SNSOUT) and TP601 (RC_DIR), from the
  schematic too. TP201 (MAIN_OUT1), TP205 (VREF) and TP206 (GND) stay.
- **The silkscreen** has:
  - the repeater's S-9.1.2 label by J301 ("Planned for v2", below);
  - "Hot Surface!" by D5/D6;
  - what each jumper and connector is for.
- **D5/D6's copper**, measured alike on both boards (each pour's fill, per layer):
  - KOUT (D5's tab): 323–337 mm², against int_v1's 164, about twice.
  - KIN (D6's tab): 644–727 mm², against int_v1's GND_ANALOG 1100–1412, about half.
  - On int_v1, D5 and D6 settled within 3 °C of each other, though D6 had nine times the copper.
    v2's bring-up repeats B8.
- **Zone fills** are not in the saved file. The JLCPCB plugin refills them before it plots, and B
  does it in the editor.
- **Checked:** "Checks now", below.

**Parts for the JLC build (2026-11-30 to 12-01; by script, with the JLCPCB plugin's assignments by
you).** Root and node sheets, and `jlcpcb/project.db`.
- **LCSC numbers:** every part in the BOM has one now, but for the hand-mounted through-hole parts:
  J6, J303, J312, J401 and R4. So the lists above of parts without one are history.
  - 176 symbols gained an `LCSC` field, the plugin's, beside the `LCSC Part #` most already had.
  - The two agree wherever both are set, and both agree with `project.db`.
- **Numbers corrected to the part each line names** (checked in JLC's parts database):

  | Parts | Was | Now |
  |---|---|---|
  | C1, C2 | C2972719 | C1517679, the KEMET A768KE107M1VLAE036 itself |
  | C113, C114 | C1710 | C575473, the Walsin 0805N103J160CT itself |
  | J1 | C409115 | C92141, the Phoenix 1757255 itself |
  | R113 | none | C17466, 15.4K 1 % |
  | F1, F2 | none | C269125, Brightking SMD1812B020TF-J: 200 mA hold, 400 mA trip, 60 V, 40 A, as the Bel 0ZCG0020AF2C |
  | L401 | none | C5832399, Changjiang FTC322520S4R7MBCA: 4.7 µH 1210, 3.5 A, 81 mΩ |

- **Y301, a 3225 four-pad crystal** (2026-11-30, for availability).
  - The ABM3 (C1985542) became the TKD SX32Y040000BF1T001 (C7420757: 40 MHz, 15 pF load, ±10 ppm,
    about 56,000 in stock).
  - The symbol is `Device:Crystal_GND24` on `Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm`: pins 1 and 3
    the crystal, 2 and 4 the case, to GND. It sits where int_v1's crystal sits.
  - C313/C314 went from 22 pF to 18 pF (CL21C180JBANNNC, C1797) for the 15 pF load.
  - Any 40 MHz 3225 crystal with a 15 pF load fits; the description names YXC X322540MPB4SI (C9010).
    The Mouser field is empty.
- **SW301–SW303** (2026-11-30 and 12-01).
  - JLC places XKB TS-1187A-B-A-B (C318884, Basic), the part the footprint is drawn for.
  - The hand-build part is now C&K PTS526SM15SMTR2LFS (611-PTS526SM15SMTR2L, bought 2026-06-30): the
    same pad centres, internal pairing, 1.6 N and 1.5 mm height.
  - The fields had named Same Sky's TS11-674, a right-angle through-hole switch that does not fit the
    footprint.
- **J311, the display's connector** (2026-12-01).
  - JLC has none of the GCT FFC3B07-40-T (C6250671), so JLC places XFCN F1001-B-40-25T-R (C501492,
    Extended, about 5,900 in stock). Both are 1.0 mm pitch, bottom contact, slide lock, 2.5 mm tall.
  - The footprint is new, `LCC:XFCN_F1001-B-40-25T-R` in the shared LCC library, from LCSC/EasyEDA's
    land pattern for C501492: pins 0.6 × 2.2 mm, tabs 3.4 × 3.0 mm.
  - It keeps the GCT footprint's origin and pad names, so the pin row stayed where it was.
  - The GCT (640-FFC3B07-40-T, as bought for int_v1) fits it, for a hand build or a repair.
  - The courtyard covers the actuator pulled open.
  - The plugin places a part at its pads' centre, 0.2 mm from JLC's footprint origin here: check
    J311 in JLC's placement preview.
- **C210, the bridge bulk** (2026-12-01). JLC needs standard assembly for the Rubycon 50TZV220M10X10.5
  (C88818), so you chose the SamYoung BXJ50V220M10*10 10TP (C165634, economic assembly) for the order.
  - Both are 220 µF 50 V aluminium electrolytics on a 10 mm can.
  - The SamYoung is 10 mm tall (the Rubycon 10.5), lasts 5000 h at 105 °C (the Rubycon 2000), and is
    rated 500 mA ripple and 250 mΩ ESR at 100 kHz. JLC gives the Rubycon's ripple, 402 mA, at 120 Hz, so
    the two do not compare directly. C2's polymer (36 mΩ), 10 mm away, takes most of the fast current.
  - Its land pattern has the pad centres of `CP_Elec_10x10.5` (±4.2 mm), so the footprint stays.
  - The KEMET hybrid polymer stays the hand-build part, as fitted on int_v1. v2's JLC board has the
    electrolytic, so its bring-up repeats int_v1's derailment check with VM watched.
- **Check the electrolytics' polarity in JLC's placement preview** (found 2026-12-01).
  - The plugin turns every `CP_Elec` part by 180°, for a JLC footprint with + on the right, as the
    Rubycon's has.
  - JLC's footprints for C165634 (C210), C1517679 (C1, C2) and C48935389 (C302) have + on the left, at
    pad 1: their chamfered corners and + marks say so.
  - So the CPL's rotations (C1, C2, C210 0°, C302 180°) would put each one's + on GND.
  - In the order's Component Placements step, each part's + must sit on the board's + (the outline's
    chamfered end): the VM pad, on the right, for C1, C2 and C210, and the D309 pad, on the left, for
    C302. Turn any that are wrong by 180° there.
- **JP334's value** is "Backlight", as on the board.
- **Out of the BOM:**
  - RPiPico301, from the BOM and the position files, as the plugin's toggle had set the board. So
    Update PCB from Schematic keeps it out.
  - The DNP snubbers R210/R211.
- **Checked** (against the commit before):
  - Netlist: 211 parts, 163 nets. The only connection changes are the four test points gone, and
    Y301's pins: 2 and 4 on GND, 3 on OSC2 (2 was).
  - ERC: 124 entries, the committed 125 less Y301's `lib_symbol_mismatch`.

**A switched 5 V fan header (the user, 2026-12-01; the sheet by script, the board by you).** Power Supplies sheet,
upper right ("5 V FAN"). For a board in a closed case near full current: the parts do not need it
(D5/D6's heat, under "Planned for v2"). It runs the fan only while the main track is on.
- **The parts:**

  | Ref | Part | Job |
  |---|---|---|
  | J402 | JST XH 2-pin B2B-XH-A(LF)(SN), vertical, through-hole | The fan, 5 V, pin 1 +. Hand-mounted like J401, so no LCSC field (LCSC C158012, in its description) |
  | Q401 | Diodes DMG3414U-7, SOT-23; JLC places AO3400A (C20917, Basic) | Low-side switch. Same G-S-D pins; both fully on at 3.3 V (37 mΩ at 1.8 V, 48 mΩ at 2.5 V) |
  | R406 | 1K | Q401's gate, from GP22 |
  | R407 | 100K | Q401's gate pull-down |
  | D402 | BAT54WS, D601's part | Across the fan: its switch-off spike |
  | FB402 | BLM21PG121SN1D, FB401's part | With C418, keeps the fan's current pulses off +5V |
  | C418 | 22uF 0805 25 V, C414's part | The fan's local supply |

- **Nets:** +5V → FB402 → FAN+ (C418, D402's cathode, J402 pin 1). FAN− (J402 pin 2, D402's anode,
  Q401's drain). Q401's source on GND. GP22 → R406 → the gate, R407 to GND.
- **Why GP22:** no Pico GPIO is spare, and GP22 is MAIN_nSLEEP, with R15 (Main Track Driver) its
  pull-down. So the fan is off at boot, after a trip and while the track is off, with no firmware
  change.
- **Only the AO3400A is a new part line for JLC,** and it is Basic. The others are lines already on
  the board.
- **Not looked up:** the Mouser numbers 306-B2B-XH-ALFSN and 621-DMG3414U-7, each in its maker's
  pattern (621- as your DMG2305UX-7's).
- **The 5 V budget:** U401 gives 3 A.
  - The display takes about 200 mA (the user, 2026-12-01).
  - The rest of the board draws under 60 mA from the supply with no load (the user, 2026-12-01; int_v1's
    B2 read 45 mA from 12 V, no display, the access point up). At 12 V that is under 0.75 W in all,
    so under about 0.13 A at 5 V, VM's own small loads included.
  - A 40 mm 5 V fan draws about 0.05–0.15 A.

  So the 5 V load stays under about 0.5 A, a sixth of U401's rating.
- **The symbols:** `Transistor_FET:DMG3414U` (derived from Q_NMOS_GSD, cached flattened, so ERC finds
  no mismatch) and `Connector_Generic:Conn_01x02`, as J327's.
- **Checked (against the sheets before):**
  - Netlist: 218 parts, 166 nets. The only changes are the seven new parts and their three new nets
    (FAN+, FAN−, the gate), with FB402 on +5V, R406 on GP22, and C418, Q401 and R407 on GND.
  - ERC: the same 124 entries. Two `multiple_net_names` warnings name another member of the same net.
  - Part fields agree with `project.db`, which has the seven rows.
- **In KiCad: done** (by you, 2026-12-01). Update PCB from Schematic, then placed and routed:
  - J402 on the left edge (its body 1.1 mm in), "Fan" above it and a "+" by pin 1. The "+" strokes
    are 0.22 mm inside the edge: DRC passes them, and JLC's routing may nick them.
  - D402, C418 and FB402 beside J402; Q401, R406 and R407 together to its right. FAN+, FAN− and the
    gate are 0.55 mm tracks on F.Cu.
  - GP22's new branch: from MAIN_nSLEEP's track by the bottom edge (a via at 171.2, 143.0), about
    105 mm on B.Cu to a via at 117.2, 76.0, then F.Cu to R406. On B.Cu it runs in the GND pour, except
    4 mm across U402's VM feed between C408 and C407 (VM stays on F.Cu and In2 there) and a stretch
    along VTRACK's edge. U402's feed is small. The Pico drives MAIN_nSLEEP push-pull, so the branch
    adds only some pF, and R406 keeps the fan's switching off it.
- **Checked on the board:** nothing unconnected, the DRC as before the fan, parity 9 (the 7
  `missing_footprint` gone). The production files you generated (17:40) have the seven parts: the
  BOM rows, and CPL positions and rotations that match the board (Q401's SOT-23 turned 270, as every
  SOT-23 here).
- **On the bench (int_v2):** the fan runs only with the main track on, and stops on a trip. Check
  programming-track ACKs with the fan running: its ripple on +5V must not move them.

**Two descriptions and a note corrected (2026-12-01, by script, schematic only; found while bringing the
Booster up to this board).**
- JP305's and JP310's descriptions had JP304's text (RJ45 pins 3/6 to GND). They now say what they do:
  - JP305 ties the Gold button (SW303, through R310) to GP15, which RC_DIR shares through R608;
  - JP310 ties the Blue button (SW302, through R312) to GP14 (D_RST, the display's reset).

  Both ship bridged.
- The RailCom sheet's note no longer says RC_DIR goes to TP601, which went when the board was redrawn.
- **Checked:** the netlist is identical (218 parts, 166 nets). ERC has the same entries: one
  `multiple_net_names` warning on D_RST names its GP14 label instead of T_RST.
- **In KiCad:** nothing on the copper changes. Update PCB from Schematic would carry the two
  descriptions to the board file; the ordered boards are not affected.

**The LCC jacks J301/J302 are Adam Tech MTJ-881X1 (the user, 2026-12-04; by script, fields only, both
v2 boards).** Adam Tech has replaced the MTJ-880X1 with the MTJ-881X1. The user has pre-ordered
C6917143 into the JLC parts library.
- **Changed** on the placed symbols, the board's footprints and `jlcpcb/project.db`:
  - Value and Manufacturer_Part_Number: MTJ-881X1;
  - LCSC and LCSC Part #: C6917143 (was C7235899);
  - Datasheet: Adam Tech's MTJ-881X1 drawing (rev C, 2015-03-23);
  - Height: 16 (mm);
  - Mouser: 737-MTJ-881X1, in Adam Tech's pattern on Mouser (not checked), with its link.

  The footprint stays `SamacSys_Parts:MTJ880X1`, and the symbol stays the library's MTJ-880X1.
- **The two drawings compared** (MTJ-880X1 rev E, MTJ-881X1 rev C). The hole pattern is the same:
  - eight 0.90 mm pins at 1.27 mm pitch, in two rows 2.54 mm apart, with pin 1's row nearer the pegs;
  - two pegs 11.43 mm apart, 8.89 mm from the far row;
  - tab down, with pin 1 on the left seen from the front.
- **The differences:**
  - **The peg hole:** 3.25 mm recommended, against the footprint's 3.17 mm. The MTJ-881X1's pegs are
    split and barbed, 3.60 mm across the barbs; the MTJ-880X1's were 3.10 mm.
  - **Height:** 16.00 mm, against 12.60 mm.
  - **Further forward:** its front is 10.50 mm ahead of the pegs, against 8.00 mm. Its back is about
    where the old one's was (10.07 mm behind the pegs, against 10.26 mm). Here the jacks already
    overhung the board edge by 3.36 mm; now it is 5.86 mm, and the body passes the footprint's
    courtyard by about 1.4 mm, out beyond the edge.
- **The peg holes opened to 3.25 mm** (the user's choice, the same day; by script, both boards). J301's
  and J302's four NPTH holes went from 3.17 to 3.25 mm, in the board's copies of the footprint.
  - The library's `SamacSys_Parts:MTJ880X1` still has 3.17 mm, since int_v1 uses it.
  - Update Footprints from Library would put 3.17 mm back. The project ignores library-footprint
    differences in DRC, so nothing would flag it.
- **Left as it was:** the 3D model, still the MTJ-880X1's.
- **Checked:**
  - Netlist: only J301's and J302's fields differ, and the nets are identical.
  - ERC and DRC with parity: exactly the entries before, holes included.
  - `project.db`: J301/J302 are C6917143, and no row has the old number.
  - The NPTH drill file has a 3.25 mm tool for the pegs.
- **Make the JLCPCB files again:** the BOM of 12-01 still has C7235899. The value is printed on the
  front silkscreen, and the peg holes are larger, so the gerbers and drill files change too.

## The repository

**2026-12-04.** The repository is `bocabob/LCC_RPiPico_CommandStation_Board` (until then
`RPiPico_CS_int_v2`), with int_v1 as the tags `int_v1` and `int_v1-as-ordered` (README, "Revisions").
- The README was split: this CHANGELOG holds the history, and the README describes the repository.
- LICENSE: CERN-OHL-P-2.0, for the hardware design.
- `jlcpcb/production_files/` is tracked from now on. `jlcpcb/gerber/`, the same gerbers unzipped, is
  not.

**2026-12-05: a top cover (the user asked), in `enclosure/`.** A Fusion 360 script builds it from a plan
that `make_cover.py` makes from the board, with each part's height from KiCad's 3D models. The cover
stands on the board at H1-H4, with openings for J301/J302, J2, J6, J1 and J311's flat cable, a
40 x 40 x 10 mm fan on the lid over the track driver, vents in all four walls, windows over the LEDs not
under the fan, and plungers for the three buttons. Nothing on the board changed. Not yet run in Fusion,
printed or fitted (`enclosure/README.md`).

**2026-12-05: the cover built in Fusion 360** (the user). `make_cover.py`, shared with the Booster's
repository, gained a display under the lid, a fan under the lid and a clearance for each wall, for
the Booster's covers with a display. This cover came out the same; only a line of its report changed.

**2026-12-06: the cover in resin (the user asked).** `enclosure/README.md`'s Printing has a section
"In resin", for the user's MSLA printer: a tough resin with a heat deflection near PETG's, such as
Siraya Tech Blu (70 °C, 32 % elongation, from its data sheet), since the screws clamp the resin;
tilted with the supports inside; the resin's own cleaning and cure. Not tried yet.

**2026-12-06: light pipes in `make_cover.py`** (for the Booster's OLED cover, the user asked):
`led_windows.pipes` puts a sleeve from the lid to just over each LED, for a clear rod. LEDs closer
than `merge` share one pipe, as D103/D104 here would. This cover does not use them yet and came out
the same. The README notes that R4 is fitted lying flat, 7 mm high (the user, 2026-12-06), so this
cover could come down from 30 mm to about 23.5; it still allows for KiCad's 24 mm.

**2026-12-06: the fan under the lid, and light pipes (the user asked).** The cover is 27 mm high: it
was 30, with the fan and its guard on top.
- R4 at 7 mm, as fitted.
- The fan under the lid, as in the Booster's display covers (the user: cleaner): no bosses, nut
  pockets, cable hole or guard; M3 x 16 screws through the lid and the fan into nuts under it, and its
  plug onto J402 inside.
- Inside 23 mm, the fan 13 mm above the board and 6 mm over R4. The cover would pass at 20 mm, but the
  fan would then be 3 mm over R4, too close for its air to get out; 23 mm also matches the Booster's
  plain cover, where the fan's nuts over J1/J6 set it. With the fan left on the lid it could have
  been 23.5 mm, set by the LCC jacks' wall opening.
- Light pipes instead of windows, over D2, D103/D104 (one pipe between them), D304, D307 and D308; the
  rods 23.8 mm.
- R4 standing up, as KiCad's model has it, no longer fits under the fan.
- Remade and checked by the script only; not yet built in Fusion (`enclosure/README.md`).

**2026-12-06: built in Fusion 360** (the user), 27 mm high with the fan under the lid, as above.

**2026-12-06: the cover's Fusion design and STLs (the user).** Exported into `CS_int_v2_Cover/`:
`Command Station v2 Cover.f3d` and an STL. Fusion's STL held the whole design: the cover, the plungers
in place and the Board reference, so as it was a slicer would have printed the board's part boxes too.
It was split into the cover alone (the same file name, 66 mL) and `Command Station v2 Cover
Plungers.stl` (1.2 mL), Fusion's triangles unchanged, every shell closed; the README's resin figure is
now these.

**2026-12-06: a case behind a 7-inch display (the user asked), in `enclosure/`:** `make_case.py`,
`case_settings_7in.json` and the Fusion script `CS_int_v2_Case_7in/`.
- **The arrangement:** the ER-TFTM070-6 in a bezel on the layout's fascia, and the board behind it on
  the back panel.
- **The board's parts face the display's back** (the user's choice), as with the display folded over
  the board on the bench. A 51 mm flat cable then makes one U past the board's right edge, pin 1 to
  pin 1. With the parts toward the back, pin 1 would meet pin 40, and an A-B cable does not change
  that.
- **The fan:** a 40 mm fan inside the back panel beside the board, blowing in across the board to
  vents on the far side.
- **The size:** 40.2 mm deep, 37.7 of it behind the fascia's face, and a bezel of 221 x 143 mm. Cut
  the fascia 210.7 x 119.0 mm.
- **The picture's way up:** the case holds the display with its cable on the right, the other way
  round from a display folded over int_v1, and the display library cannot turn the picture. On the
  bench the picture is upright with the cable on the right (the user, 2026-12-06), so the case is
  right.
- **Still to do:** checked by script only. Not yet built in Fusion, printed or fitted
  (`enclosure/CASE_7IN.md`).

**2026-12-06: the 7-inch case split (the user asked).** The user built the case in Fusion 360 and found
the plugs on the board's top edge 6.8 mm inside the top wall, where an LCC plug could not be unlatched.
The walls round the board are now on the Back, the walls round the display on the Front.
- **Back:** the panel and walls 27.9 mm deep, its top wall 0.5 mm from the board's top edge, so the LCC
  jacks stand 3 mm out of it, as on the top cover. The plugs' openings are open at the joint, so the
  board goes in with the jacks.
- **Front:** the bezel and a collar 9.8 mm deep, its top wall following the display, 12.2 mm further
  out than the Back's. Between the two the case is open at the back, under the display: the LCC and
  programming plugs go in there. The jacks are tab down, so a latch is pressed from behind.
- **The joint** is 17 mm over the board's parts side. A 1.0 mm lip on the Back's left, right and bottom
  walls fits inside the Front's. Four M3 x 10 screws go from behind, down counterbores in the Back's
  corner columns, into the Front's. The fascia can be up to 9.8 mm thick.
- **Unchanged:** the outline, the bezel, the fascia cutout, the display, the cable and the fan.
- **Still to do:** checked by script only. Not yet built in Fusion, printed or fitted
  (`enclosure/CASE_7IN.md`).

**2026-12-06: a Front for the 10.1-inch display on the 7-inch case's Back (the user asked),** in
`enclosure/`: `case_settings_10in.json`, the Fusion script `CS_int_v2_Case_10in/` and `CASE_10IN.md`.
- **The Back is common:** `make_case.py` builds the 7-inch case's plan first and takes its Back as it
  is (`back_from`). The two plans' Back bodies are identical.
- **The display (ER-TFT101B4-1-5553)** covers the Back on every side but the right and stands 3.2 mm
  higher, over the Back's lip and corner columns. A 60 mm flat cable makes the U past the Back's right
  wall, which stays where it is.
- **The Front:** a bezel 288.9 x 178.3 mm and walls 270.9 x 153.3 mm, 14.8 mm deep. It meets the Back
  on the right wall only, over the lip. Cut the fascia 271.9 x 154.3 mm. The case is 45.2 mm deep.
- **Holding the Back:** two screws at its right corner columns; the display covers the left two. On the
  left a Bracket, screwed with the display's three left holes to the Front on spacers, rests on the
  Back's left wall, and two catches on its posts turn over the Back's panel edge.
- **Printing:** the Front needs a bed at least 289 x 179 mm (277.9 mm wide with the window off
  centre); a 220 to 256 mm bed cannot print it whole.
- **Still to do:** checked by script only. Not yet built in Fusion, printed or fitted
  (`enclosure/CASE_10IN.md`).

**2026-12-07: a tabletop case for the 7-inch display (the user asked),** for the bench or travel, in
`enclosure/`: `case_settings_7in_tabletop.json`, the Fusion script `CS_int_v2_Case_7in_Tabletop/` and
`CASE_7IN_TABLETOP.md`.
- **From the fascia case:** its settings give everything the new file doesn't (`settings_from`): the
  board, the display, the cable, the joint, the columns, the posts and the openings.
- **No wings:** the front plate is the walls' outline, 210.8 x 118.0 mm.
- **The fan in the left wall,** beside the display's edge, blowing in. Over it the Back's wall rises to
  the front plate through a gap in the Front's, so its grille is all in the Back. The Back is 5.2 mm
  deeper for it: the case is 45.4 mm deep.
- **Two separate wedge stands** (the user's choice), one under each end of the bottom wall:
  - the case leans back 20°, its bottom edge 40 mm over the table;
  - the bottom wall's plugs hang down between the stands;
  - a peg on each goes into a corner column's counterbore;
  - lift the case off them to travel.
- **The generator:** `make_case.py` now also builds a front without wings, a fan in a side wall and the
  stands. The Fusion script has two more shapes, a cylinder along x and a convex prism. The fascia and
  10.1-inch outputs are unchanged.
- **Still to do:** checked by script only. Not yet built in Fusion, printed or fitted
  (`enclosure/CASE_7IN_TABLETOP.md`).

**2026-12-16: int_v2 built, and tagged.** JLCPCB built and assembled the board from the production files
of 2026-12-04, and it arrived 2026-12-16. The user fitted the hand-mounted parts and the jumpers.
- **The tag** `int_v2` is at dfc23f1, the commit those files came from. The commits since change only
  the enclosure and the documents: the schematic, the board, `project.db` and the production files are
  identical.
- **The bring-up** is the firmware's `int_v2_bringup.md` (2026-12-16). It found one risk while being
  written, before the bench. While U201 sleeps, nothing holds KIN and KOUT near GND, and R603/R606 may
  lift U601's inputs past the LM393B's range. RC_DIR on gp15 is then undefined at boot, and a low one
  would make Blue alone a factory reset. Its A4 measures this before any firmware runs.

**2026-12-20: int_v2's bring-up passed.** The firmware's `int_v2_bringup.md`, from A1 (2026-12-17) to C5
(2026-12-20), the layout run with the Booster's int_v1. What it found for this design:
- **The ground-level detector works** (B6, 2026-12-19).
  - In the cutout the bridge brakes and KIN sits at GND.
  - A reply steps 48 mV across R4 (26.9 mA), 4.6 times the comparators' 10.6 mV threshold.
  - RC_DIR tells West from East; the firmware's rule for now is J1 pin 2 (KOUT) on the rail to your
    right as you look West.
  - No framing error in 5736 frames.
  - It stretches every low bit by about 1.4 µs: about 0.6 µs in the 22 kΩ × 22 pF input filters and
    0.8 µs in the LM393B. The bench decoder did not mind. If one ever does, C601/C602 at 10 pF in place
    of 22 pF, or a faster comparator, are where to look.
- **The risk found while the checklist was written did not show** (A4, 2026-12-17). With U201 asleep,
  KIN read 0.49 V and both comparator outputs were high, and Blue alone boots normally (B1).
- **Short circuits** (B7). Derailments trip on U201's chop count (139-173 chops in 5 ms), and a dead
  short at J1 trips on the fault line. SP went no lower than about −68 mV.
- **D5/D6's heat** (B8). At 8 A without a fan both reached about 83 °C. The board was on standoffs with
  foam under the bridge, since the Pico on the back keeps it off a mat, so int_v1's 80 °C and 77 °C
  (flat on a mat) do not compare directly. A 40 mm fan 13 mm above D5/D6 held them at 50-52 °C, with the
  FETs at 30-33 °C: the fan is what helps.
- **24 V** (B9). Edges are 0.40-0.50 µs. A loaded edge rings as on int_v1, 5-7 crossings at 2.4-3 MHz,
  so the snubbers stay unfitted. VM stayed under 27 V through derailments with the electrolytic C210.
- **F1/F2** (C1). A short held at the LCC jack trips one in about a second at 12 V, and in 0.36 s at
  24 V. R7 reached only 30 °C, and DCC returns once the PTC cools.
  - Into 100 Ω the repeater gives about ±11.4 V at 12 V. S-9.1.2's ±8.5 V needs VM of 9.5 V or more.
  - The bleed reads 9.98 kΩ, and the label is legible.
- **JLC's parts:**
  - Y301 (3225, 18 pF) runs the CAN bus, at 8 A too (C2);
  - J311 takes both the 7" and the 10.1" panel (C3);
  - the new U402 gives 12.15 V at its 12 V setting, and 14.6 V at its 14.5 V one (C2).
- **WiFi with the Pico on the back** (C4). About one ping in a hundred was lost, with the track off
  too, so the losses are the network's rather than the power stage's.
- **U402 burned** on 2026-12-18, when the bare tip of a scope's ground clip touched it with VM on. That
  was handling, not the design; a new U402 was fitted 2026-12-19.
- **Nothing it found calls for a change to the board.**

## Planned for v2

- Whatever int_v1's bring-up finds.
- **The repeater's label (S-9.1.2 §5)**, on the silkscreen by the LCC jacks J301/J302 (the user,
  2026-11-24, from int_v1's bring-up, C1 check 6). The standard asks a station to state:
  - the interface type: Full Scale Power Station Interface;
  - its output current: about 200 mA, F1/F2's hold (int_v1 without them: U1's 475 mA);
  - which terminal is A (positive) and which B: pin 5 ALT_H is DCC A, pin 4 ALT_L is DCC B, as TCS
    names them (`command_station_design.md`, "LCC-cable repeater", in LCC_RPiPico_CommandStation).

  **Done** (the user, by 2026-12-01): on the silkscreen by J301, "Full Scale Power Station
  Interface / about 200 mA, externally powered / LCC pin 5 ALT_H = A, pin 4 ALT_L = B".
- **D5/D6's heat** (int_v1's bring-up, B8, 2026-11-23). The board ran at 7.76 A for 42 minutes, taped flat
  to a mat in a 25 °C room, with the thermocouple held under a paper-towel wad. Readings:
  - D5 80 °C, D6 77 °C;
  - R201 66 °C, the FETs up to 56 °C, U201 55 °C;
  - the board 53 °C in the hot area.

  Every part is inside its rating (SS10P4: 150 °C at the junction). It is still about 15 °C over alt v2's
  bench figures, and the two were not set up alike. In a 40 °C enclosure D5 would be near 95 °C.
  - The copper is int_v1's, and alt v2's is the same: KOUT (D5's tab) 164 mm², KIN (D6's tab; int_v1's
    GND_ANALOG) 1553 mm².
  - To weigh in the layout: more KOUT copper at D5's tab, on other layers through vias. KOUT swings with
    the track, so that copper also adds capacitance there. v2's layout has about twice int_v1's ("The
    board redrawn", above).
  - Either way, for the build notes: mount the board on standoffs, with air under it.
  - A switched 5 V fan header is on the sheet since 2026-12-01 ("Done for v2", above).
- **The loaded edge at 24 V** (int_v1's bring-up, B9, 2026-11-23/24). R204 is 33K, the slow gate drive
  (alt v2's J201 1-2).
  - With 6 Ω at J1, each edge flips only halfway, then both outputs float. The track rings at about
    2.4 MHz for about 1 µs: 5-7 zero crossings, swinging back toward the old side by up to 8 V. Then the
    incoming low side turns on, about 1.7 µs in.
  - At the far end of 19 ft of 12 AWG, the bus leaves one dip: 70-200 ns long, at most 1.3 V past zero, in
    13 of 105 edges. S-9.1's slope passes (17-30 V/µs).
  - int_v1's layout run (C5) decides whether a decoder minds. If one does, two places for a remedy:
    - values for the snubbers R210/C212 and R211/C213, kept as copied and not fitted. Their 2.2 Ω and
      2.2 nF were meant for tens of MHz; 2.4 MHz wants a larger C and R.
    - a faster gate drive through R204. On alt v2, faster settings cost emissions (J201's sweeps,
      2026-11-01).
  - **C5, 2026-11-24** (the user): two locomotives ran fine on the layout's own supply, so no decoder
    minded. That was at the layout's voltage, not 24 V. Nothing to change for v2 unless one does at 24 V;
    the snubber footprints stay, unfitted.

Kept on purpose: F301/F302, the LCC injection PTCs, stay 0ZCG0050AF2C (500 mA hold, the user,
2026-11-12).

## Options for later

Not planned for v2; kept so they are not lost.

- None now: the fan header, kept here in the morning of 2026-12-01, went onto the sheet that day
  ("Done for v2"). The fan mounts in the case, blowing across D5/D6 and the FETs.

## Checks now (2026-12-01)

Run with KiCad 10's `kicad-cli` on a copy, the zones refilled for DRC.

```
kicad-cli sch erc RPiPico_CS_int_v2.kicad_sch --severity-all
kicad-cli pcb drc --schematic-parity --refill-zones --severity-all RPiPico_CS_int_v2.kicad_pcb
```

- **ERC, 124 entries:**
  - 4 errors, all `label_dangling` on the root sheet: MAIN_CS and MAIN_nFAULT, two each, as copied;
  - warnings: 78 `lib_symbol_mismatch`, 19 `lib_symbol_issues`, 21 `multiple_net_names`,
    1 `same_local_global_label` and 1 `pin_to_pin`.
- **DRC: 5 warnings, nothing unconnected:**
  - 4 `silk_edge_clearance`: J301/J302's outlines, where the jacks overhang the edge;
  - 1 `connection_width` in the GND pour, under the board's 0.15 mm minimum.
- **Parity: 9 warnings, all expected:**
  - the Pico symbol's SWD pins 41–43, which the header footprint leaves out;
  - SW301–SW303's pins 3/4, as copied.

  Re-run after the fan's Update PCB (2026-12-01, the board saved 17:41): the same 124 ERC entries
  (one `multiple_net_names` names another member of the +3V3 net), the same 5 DRC warnings, the same
  9 parity warnings. The netlist is 218 parts and 166 nets.
- **The Pico's pin labels** (by you, 2026-12-01; 40 texts on F.Silkscreen, one per pin, the Pico on
  the back): every one names the pad beside it, GND and AGND included. GP26 sits 0.9 mm below GP27's pad and 1.6 mm
  above its own (pin 31): D202 is left of that pad and JP309 right of it.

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
