# RPiPico_CS_alt_v2: command station with a DRV8701E main-track driver

`RPiPico_CS_alt` with the main-track DRV8874 replaced by a **DRV8701E gate driver and four
external N-channel FETs**. The service (programming) track and the LCC-cable repeater stay on
DRV8874s. Started 2026-09-28.

Two jobs:
- a command station for larger scales and for layouts that don't want a separate booster
  ("tweeners"): **8 A continuous**, chopping at about 11.5 A;
- the A/B comparison against the working v1C carrier board, which decides the power stage
  for `LCC_RPiPico_Booster`. Going back to a DRV8874 main driver stays possible.

**State: schematic done and checked (ERC, netlist); firmware variant written (`CS_TRACK_HW_ALT_V2`). PCB not started.** The PCB file is the alt
board's, copied unchanged; that board was only partly placed and never routed, so v2's layout
is new work. In KiCad, run Tools → Update PCB from Schematic first.

**Done 2026-10-10 (the user; schematic and PCB, not ordered), for NMRA S-9.1.2:**
- R7/R8, the repeater's series resistors: 100R → **2.2R** (2512; a value change only).
- **R11, 10k 0805, from ALT_L to ALT_H**, so the pair does not float when the station is off.
  Its Description field still reads "taps KOUT into the comparator pair's shared sense node",
  carried over from the part it was copied from.

The firmware for this board's Blue/Gold buttons (gp14/gp15) is `CS_BOARD_INT_V1` in the
command station's `BoardSettings.h` (2026-10-10).

Why the resistor changes: `LCC_RPiPico_CommandStation/command_station_design.md`, "Output protection". At 100R the
output cannot deliver ±8.5 V into 100 Ω at any legal supply voltage, which limits it to about
four boosters.

**After alt v2's bench (2026-11-02, by script, schematic only; also made in `RPiPico_Booster_int_v1`):**
- **J201, R205 and R206 are gone.** R204 (33k) goes straight from U201's IDRIVE to GND, the setting
  alt v2's bench settled on. A shunt could fall off, and no jumper is the fastest setting, which rang
  an open bus to 21.7 V across the rails at VM 12 V. R204 at 200k gives the 25 mA setting if it is
  ever wanted. Alt v2 keeps its J201.
- **IC305 is a 24LC256.** Value and part-number fields; the LCSC field is left empty for the JLC spin.
  The symbol and footprint stay, since the pinout is the same. FRAM fits, but it is not fitted because
  of its cost. It must be the narrow /SN package.
- Checked: netlist (only R204 pin 1 joining U201 pin 12, and the three parts gone; all other pins
  as before) and ERC (unchanged).
- **To do in KiCad:** Update PCB from Schematic. Put R204 next to U201's IDRIVE pin (pin 12), with its
  other end on GND, and clear the old 32 mm IDRIVE track. The unnamed keepout at J201's old place can
  go, if it was only for the header. Then rerun `silkscreenvalues.py` and regenerate the gerbers.
- Backup: `RPiPico_CS_int_v1-backups/pre-j201-removal-2026-11-02/`.

**AGND/ADC_VREF fix (2026-10-10, schematic only; also made in `RPiPico_Booster_int_v1`).** The
root sheet had orphan `AGND` and `AREF` global labels at (22.86, 168.91) and (35.56, 168.91), each
capped with a no-connect flag, left over from the daughter card's IO3 header. Through the labels,
those flags marked Pico pins 33 and 35 as no-connect, so every Update PCB put the footprint's
stacked through-hole and SMD pads 33/35 on separate nets (`AGND`/`AGND_1`, `AREF`/`AREF_1`), which
DRC reported as two shorts that came back after every update.
- The orphan labels and their flags are removed.
- Pin 33 (AGND) is tied to GND (`#PWR0309`, on the node sheet). The Pico datasheet allows this;
  the board's ADC inputs are ground-referenced.
- Pin 35 (ADC_VREF) has a no-connect flag on the pin, like pins 36 and 37: the Pico filters its
  own ADC reference. Its two pads still get separate `unconnected-…` nets, which DRC ignores.
- Netlist checked: no other connection changed. ERC: one more "library symbol mismatch", for
  the new GND symbol, like the other GND symbols.
- **To do in KiCad:** Update PCB from Schematic once; pad 33 then becomes GND on both pads.
- Backup: `RPiPico_CS_int_v1-backups/pre-agnd-fix-2026-10-10/`.

**One supply, and LCC power injection at 12 V or 15 V (2026-10-10, schematic only).** The user's
decision: one power supply and one ground. J6 (9–24 V) feeds the track drivers, the logic and LCC
injection. This is the Node Standard's §4.1 (Rev 25): the command station never takes bus power,
and it injects through its own regulator. Before, the logic ran from a separate VEXT jack through
two TPS54228s, rated 18 V, and injection passed VEXT straight to the bus.
- **New sheet `PowerSupplies.kicad_sch`** ("Power Supplies", page 5, a box under LCC Node on the
  root sheet):
  - FB401, a 1206 ferrite, from VM to VLOGIC (the net was VEXT). VLOGIC then goes through D309,
    C302 and J327 (MasterPower) to VINPUT, as before. D309 and C302 hold the logic up through a VM
    dip.
  - U401, LMR33630BDDA (1.4 MHz, 3.8–36 V in, 3 A): VINPUT to +5V. R401 100k / R402 24.9k =
    5.02 V (VFB 1.0 V). L401 4.7 µH on L302's footprint. It replaces IC306.
  - U402, LMR33630BDDA from VM: the injection supply. L402 10 µH (footprint
    `L_Bourns_SRN6045TA`; check the part's saturation current, 2 A or more), then D401 (SS34) to
    INJ_OUT. The feedback is taken after D401, so the jacks get the set voltage, and D401 stops
    another LCC supply back-feeding VM.
  - J401 sets the injection voltage. Open, or shunt on 2–3: R403 100k / R404 9.09k = 12.0 V.
    Shunt on 1–2: R405 40.2k joins R404, 14.5 V nominal and 14.98 V worst case (VFB +1.5 %, 1 %
    resistors), so never over 15 V. A missing shunt can only give 12 V. The regulator holds its
    setting down to about 1 V above it; below that it follows the supply.
  - A PWR_FLAG on VINPUT: U401's VIN is a power input, and nothing else drives that net.
- **LCC Node sheet:**
  - Removed: J320 (the VEXT jack), R311/D305 (the VEXT LED), D310, D302/D303 (the BUS diodes),
    and IC306 with R308, C307, C317, C301, L302, R301, R302, C308, C309, C310.
  - IC301 (3.3 V) and its EN pull-up R309 run from +5V instead of VINPUT. The TPS54228 works from
    4.5 V.
  - J303 pin 1 is INJ_OUT: a shunt on INJECT turns injection on. Pins 2 (BUS) and 4 are not
    connected, so BUS, LOCAL or no shunt means off.
  - J307 pin 1 (VEXT) has a no-connect flag, leaving GND and +5V. Delete J307 if it is not wanted.
  - C302 reads "470uF 35V". Check the fitted part's rating (the BOM's LCSC C48935389 does not
    say). The 22 µF 1206 parts (C45783) are 25 V; none is left on the 24 V side.
  - The J303 and supply notes are updated.
- **Checked:**
  - ERC: no errors. Warnings: 21 multiple_net_names, 22 lib_symbol_issues, 66
    lib_symbol_mismatch and 1 pin_to_pin, each fewer than or equal to before. The VINPUT
    local/global label warning went with the label.
  - Netlist: 224 components (216, less 17 removed, plus 25 new). VLOGIC, VINPUT, +5V, INJ_OUT and
    VLCC each connect as described above.
  - The edit was made by a script, not in KiCad, so open the schematic once and save it to let
    KiCad normalize the files.
- **To do in KiCad:**
  - Update PCB from Schematic, then place U401 and U402 with their inductors and capacitors:
    short SW loops, input capacitors at VIN/PGND.
  - Silkscreen: J303's "BUS" becomes "OFF". Remove J320's "9-25V", the back-side note under J320,
    and the injection note that lies outside the board outline. Mark J6 "9–24 V", and add the
    label "LCC power: 12 or 15 V, 500 mA per jack".
- Backup: `RPiPico_CS_int_v1-backups/pre-single-supply-2026-10-10/`.

**PCB for the power rework (the user, 2026-10-11).** Updated from the schematic and laid out.
- **Changed in the schematic by the user:**
  - J303 is a 2-pin header (value "Inject LCC"): pin 1 INJ_OUT, pin 2 VLCC. A jumper turns
    injection on.
  - J307 pin 1 is INJ_OUT, an auxiliary power tap (12/15 V, live whenever the board has power, not
    fused). It is not expected to be used on the command station and may be deleted or become test
    points.
- **Checked 2026-10-11:**
  - DRC: 0 errors, 0 unconnected, 10 warnings (silkscreen, and one dangling stub below).
  - Schematic parity: 9 warnings, none new to this change. They are the Pico's debug pads 41–43,
    and SW301–SW303 pins 3/4, which the symbol has and the footprint does not.
  - U401: its input capacitors bridge pins 1–2, and L401, the BOOT and VCC capacitors and the
    feedback divider all sit at their pins. The SW nodes have short pours, and the injection path
    is 1.2–1.5 mm wide and 1 mm or more from the board edge.
  - The silkscreen is updated: J6 "9-24V", "LCC power: 12 or 15 V, 500 mA per jack", J401
    "12V"/"15V", J307 "Inject +V", and the J6 note on the back.
- **Finished the same day:**
  - U402's input capacitors C408/C407 now sit against pins 1–2, as on U401.
  - The 0.01 mm +5V track stub and the two off-board back-side texts are deleted.
  - Footprint values are on the silkscreen (`silkscreenvalues.py`).
  - DRC: 0 errors, 0 unconnected, 6 warnings, all there before: the RJ45 outlines at the board
    edge, and two Pico pin labels on the mask opening.

## What changed from RPiPico_CS_alt

| Where | Was | Now | Why |
|---|---|---|---|
| Root sheet | Main-track DRV8874 block (U104, C101–C103, C107, C109, R109, R111, C112) | Sheet 3, **Main Track Driver**, same control nets | The new power stage |
| J1, main track | Phoenix MC 1,5 3.5 mm (8 A) | Phoenix MSTBA 2,5 5.08 mm (12 A), like J6. **3 positions since 2026-09-30:** 1 MAIN_OUT1, 2 KOUT, 3 **BOOSTER COMMON** (= GND). Phoenix 1757255, Mouser 651-1757255; mating plug MSTB 2,5/3-ST-5,08, Phoenix 1754478, Mouser 651-1754478 | Track current. Booster Common next to the rails, as Balazs Racz (TCS) advised on the OpenLCB list |
| Q1, reverse polarity | AO4407C, −30 V, SOIC-8 | IPD90P04P4-05, −40 V, 4.7 mΩ, DPAK (C536914) | 24 V large-scale supplies, and 0.4 W instead of ~1.3 W at 8 A |
| RailCom detector D5/D6 | S5A, 5 A rectifiers (SMC) | SS10P4, 10 A Schottky (TO-277A, C968538) | They carry the whole track current outside the cutout |

| RailCom isolation (U7, sheet 2) | 6N137 opto with R11 470 Ω, R12 330 Ω and IC2 inverter; IC1 74LVC1G00 NAND | **TI ISO6720BDR** (SOIC-8) with C19/C20 100 nF bypass caps; IC1 **74LVC1G08 AND**; R11, R12 and IC2 removed (2026-09-30) | Logic levels on both sides, no LED current, fewer parts. See below |

Unchanged:
- the pull-downs R3/R6/R15;
- J3/J4/J5/J6;
- the service and repeater DRV8874s and JP101;
- the rest of the RailCom detector.

The netlist check confirms that nothing outside the main driver changed its connections.

## The main-track stage (sheet 3)

- **U201 DRV8701ERGER** (C90964). It takes the same PH/EN interface as the DRV8874, and
  EN low **brakes** the bridge (both low-side FETs on), so the RailCom cutout works as today.
  nSLEEP low puts the outputs in high-Z, as before.
- **Q201–Q204 CSD18532Q5B**: 60 V, 2.5 mΩ, SON 5×6 (C882766).
  - The alternate is BSC034N06NS (C534325), same footprint.
  - The TDSON-8 footprint takes most 5×6 power FETs, so there are many second sources.
- **R201 current sense**: 10 mΩ 3 W 1 %, Bourns CRA2512-FZ-R010ELF (C840621).
  - Low-side, shared by both half-bridges.
  - SP and SN run as Kelvin traces; NT201 marks the SN tie at R201's GND pad.
- **Bulk:**
  - C210, 220 µF 50 V (C88818);
  - C208/C209, 10 µF 50 V X7R at the bridge;
  - the root's C1/C2 (100 µF 35 V) are still on VM.

### Numbers

| Quantity | Value | From |
|---|---|---|
| Chop limit (ICHOP) | (VREF − VOFF) / (20 × R201) = (2.40 − 0.05) / 0.2 = **11.75 A typ, 9.5–13.7 A worst case** | VREF = 2.40 V from IOREF by R202/R203 (3.74k/10k); VOFF 0–250 mV, gain 18–22 V/V |
| While chopping | Bridge brakes for 25 µs; SNSOUT pulls MAIN_nFAULT low; D201 lights | SNSOUT wired onto nFAULT |
| MAIN_CS | **0.2 V/A + VOFF** (VOFF 50 mV typ, 250 mV max) | 20 V/V × 10 mΩ, via R209 2.2k / C211 22n (τ = 48 µs) |
| Hard-short backstops | Shut down after 4.5 µs, then retry every 3 ms with nFAULT low | VDS OCP 0.8–1 V across any FET; VSP OCP 0.8–1 V on R201 (80–100 A) |
| Conduction loss, 8 A | ~0.2 W per conducting FET; R201 0.64 W | 2.5 mΩ, ×1.4 when hot |
| Switching loss, 8 A, 18 V, 280 ns edges | ≤ 0.7 W for the whole bridge (upper bound, all-'1' bits) | 17,241 transitions/s per half-bridge |
| RailCom D5/D6, 8 A | **~3.6 W shared, ~1.8 W per diode**: the largest heat source on the board | SS10P4 0.45 V at 8 A |

MAIN_CS is clamped to 0–3.3 V by D202 (BAT54S). SO can reach AVDD (4.8 V) in a hard short.

### Edge speed: R204

R204 sets IDRIVE, the gate-drive current, and so the edge time. The edge time is Qgd / IDRIVE,
with Qgd = 6.9 nC for CSD18532Q5B:

| R204 | Source current | Edge |
|---|---|---|
| **33k to GND** | **12.5 mA** | **~550 ns (fitted)** |
| 200k to GND | 25 mA | ~280 ns |

Alt v2's J201 also offered 68k to AVDD (150 mA, ~45 ns) and no jumper (100 mA, ~70 ns). Its bench
picked 33k (`alt_v2_bringup.md` B9): the faster settings cost a lot and gain nothing.

The 6 mA setting (IDRIVE tied to GND) is left off on purpose. VDS monitoring starts after
tDRIVE (2.5 µs), and at 6 mA these FETs would still be in the Miller plateau then, so U201
would report overcurrent.

NMRA S-9.1 needs 2.5 V/µs through ±4 V. Even the slowest setting is ~40 V/µs on a ±15 V track.

R210/C212 and R211/C213 are RC snubber footprints, DNP. Fit them only if the bench shows ringing;
start with 2.2 Ω and 2.2 nF.

### SNSOUT shares nFAULT (changed 2026-09-28, before layout)

SNSOUT (low while U201 chops) is wired onto MAIN_nFAULT with nFAULT; both are open drain. D201
and TP204 sit on that line too. Found while writing the firmware:
- Each chopping brake takes the current off R201 for 25 µs. A short the chopper holds at its
  limit would therefore read on MAIN_CS as about a tenth of the real current, and the firmware's
  current trip would never fire.
- With the shared line, sustained chopping pulls nFAULT low for most readings, and the firmware's
  existing "nFAULT low for half the readings, for the trip time" rule trips it.
- Brief chopping, such as locomotive capacitors charging at power-on, fades out as before.

IO2 and IO3 have no free pin for SNSOUT on its own: IO3 pins 3 and 4 are AGND and VREF.

### VREF from IOREF (changed 2026-09-28, before layout)

R202 (now 3.74k) takes VREF from IOREF, the same 3.3 V the Pico's ADC measures against. It was
10.5k from AVDD, whose 4.4–5.2 V range made the chop point drift ±8 %. The firmware reads SO
against the same 3.3 V, so the chop point is now fixed in its units: (VREF − VOFF) / 0.2 V/A,
10.76–11.76 A, whatever the amplifier's gain.

## RailCom isolator: ISO6720 (changed 2026-09-30, during layout)

This came from the OpenLCB list: a developer uses TI's ISO67xx capacitive isolators for local
RailCom detectors. U7 is a **TI ISO6720BDR**, drawn with KiCad's `Isolator:ISO7720D` symbol,
which has the same pinout. Its footprint is `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm`.

| Pin | Net |
|---|---|
| 1 VCC1 | 5V_ANALOG (C19 100 nF to GND_ANALOG) |
| 2 INA | COMP_OUT (IC1's output) |
| 3 INB | 5V_ANALOG (unused channel, tied high) |
| 4 GND1 | GND_ANALOG |
| 5 GND2 | GND |
| 6 OUTB | open (no-connect) |
| 7 OUTA | RAILCOM_RX_PIN |
| 8 VCC2 | +3V3 (C20 100 nF to GND) |

- **Polarity.** The isolator does not invert, so IC1 is now an AND (74LVC1G08GV, same
  SOT-753 pinout). RX idles high and goes low on an excursion, as before. The firmware does
  not change.
- **Supply.** `5V_ANALOG` load drops from about 7 mA (the idle LED) to 2–3 mA.
- **Default state.** With the track side unpowered, the output defaults HIGH (mark). Do not
  substitute the ISO6720**F**BDR, which defaults low.
- **ERC.** A PWR_FLAG (#PWR039) on 5V_ANALOG covers U7's power-input pin.
- **Mouser fields.** They are blank on U7 and IC1; fill them in when ordering.
- **Layout.** Keep C19 and C20 at their pins, as TI recommends. Keep GND_ANALOG and GND
  copper apart under U7: the isolation gap is the gap between pins 1–4 and pins 5–8. The old
  footprint was 10.16 mm wide; the new one is narrower and gives about 4 mm across the barrier,
  which is ample for rail-to-logic voltages.

**In KiCad:** Tools → Update PCB from Schematic.
- U7 keeps its UUID, so its footprint is swapped in place.
- R11, R12 and IC2 are deleted.
- C19, C20 and #PWR039 are added.

Backups taken before the change are in `RPiPico_CS_alt_v2-backups/*.pre-iso6720-2026-09-30`.

## SP/SN series resistors (added 2026-10-01, not wired yet)

R212 and R213 (10 Ω, 0805) go in series with the DRV8701E's SP and SN pins, at U201. C214 (1 nF
C0G, not fitted) goes from SP to SN on the U201 side.
- **Why:** TI rates SP and SN at only −0.5 V continuous and −1 V for 10 µs. At 12 A, switching
  edges ring on the low-side source node, and 10 Ω limits the current into the pins' clamps.
- **Cost:** the amplifier's inputs draw about 40 µA at 100 mV, so 10 Ω in each line is about a
  0.4 % reading error. The offset calibration and the chop point are unaffected.
- **C214:** with the resistors it makes a differential filter (1 nF × 20 Ω = 20 ns). Fit it only
  if the bench shows false chopping.
- **Schematic:** the parts are on sheet 3, unwired, below R201, with a note. The user wires them;
  until then ERC lists their six pins as unconnected.
- **Layout:** keep the Kelvin traces from R201, and NT201, as they are.
- **Mouser numbers** are blank (Mouser blocked the lookup); the YAGEO part numbers are filled in.

## Supply voltage monitor (added 2026-09-30, during layout)

IO2 and IO3 have no free pin, so GP28 (J5 pin 5, the service-track current sense) is shared:
- **U120 SN74LVC1G3157DBVR** (SPDT analog switch, SOT-23-6; was TS5A63157DBVR, out of stock at Mouser
  2026-10-02, same pinout and logic) has its control input on `SVC_nSLEEP`.
  - High (programming track powered): GP28 = `SVC_CS`, as before.
  - Low (almost all the time, and at boot): GP28 = `VM_SENSE`.
- **Divider:** R120 100 k / R121 9.1 k from VM, with C120 100 nF, so `VM_SENSE` = VM × 9.1/109.1.
  Full scale 3.3 V is 39.6 V.
- **Bypass:** C121 100 nF at U120's V+.
- **Nets:** the J5 pin 5 net is now `GP28_ADC`; `SVC_CS` stays on the driver side (U105
  IPROPI, R112, C113).
- **Sheet:** the root sheet is now 11×17 (USLedger); the monitor is at the top right.

| Ref | Part | Mouser |
|---|---|---|
| U120 | TI SN74LVC1G3157DBVR (TS5A3159ADBVR also fits; not TS5A3160, which is make-before-break) | 595-SN74LVC1G3157DBVR |
| R120 | YAGEO RC1206FR-07100KL, 100 k 1 % | 603-RC1206FR-07100KL |
| R121 | YAGEO RC1206FR-079K1L, 9.1 k 1 % | 603-RC1206FR-079K1L |
| C120, C121 | YAGEO CC1206KRX7R9BB104, 100 nF | 603-CC206KRX7R9BB104 |

**Firmware.**
- The current firmware is safe on this board. The service trip is ignored while the programming
  track is off, and the divider read as current stays under the trip level up to about 28 V.
- **Written 2026-09-30** (`CS_HAS_VM_SENSE`, on with `CS_TRACK_HW_ALT_V2`); not bench-tested
  until the board exists. It reads VM whenever `SVC_nSLEEP` is low, and estimates track voltage =
  VM − I × 15 mΩ − 0.45 V. It feeds the Status page, JMRI's meter window (a Supply Voltage meter
  too) and `mcur` / `meters`. Details and the bench plan are in `work_plan.md` Phase 11b.
- The dedicated command station board gets an I2C INA226 instead.

**Layout.**
- Keep U120 and C120 near the J5 end of the GP28 trace.
- Route `SVC_CS` from U105 as before, to U120 pin 1 (NO).
- Take R120's top from VM at the bulk capacitors, not from the bridge switching nodes.

Backup before this change: `RPiPico_CS_alt_v2-backups/*.pre-vmon-2026-09-30`.

## Firmware: `CS_TRACK_HW_ALT_V2` (written 2026-09-28)

`LCC_RPiPico_CommandStation` has the variant (`board_configs/CommandStationTrackHw.h`); V1C stays
selected until this board exists. To switch:
1. Uncomment `CS_TRACK_HW_ALT_V2` in `BoardSettings.h` (and comment out `CS_TRACK_HW_V1C`).
2. The build then stops at the trip-current asserts. Set `CSCFG_TRIP_CURRENT_MAX_MA` 9684 and
   `_DEFAULT_MA` 8800 in `config_mem_layout.h`, and the Trip Current `<max>`/`<default>` in
   `CDI.xml`.
3. Run `py tools/check_cdi.py --fix-array`.

Checked on a scratch copy: exactly those two asserts fire, and after the three steps it builds
clean.

What the variant does:
- **Current:** I = (V − VOFF) / 0.2 V/A.
- **Offset:** VOFF is measured once per RailCom cutout, 290–390 µs after the brake. By then
  MAIN_CS has settled and no cutout callback is due. The readings are averaged on Core 1, and
  `mcur` shows the offset in use.
- **Trip range:** max 9684 mA, default 8800 mA.
- **Trip message:** it explains that on this board the fault line also means "holding the current
  at its limit".

## Bench plan: v2 against the v1C carrier board

On the same layout wiring:
1. At each J201 setting, measure edge time, overshoot and ringing at the far end of a real
   bus, and the S-9.1 slope and half-bit timing at no load and at 8 A.
2. Check RailCom reads in the district.
3. Apply a dead short at the far end. Scope SP (it must stay under 1 V) and MAIN_nFAULT
   (TP204). The trip should come from the nFAULT half of the rule, after the trip time.
4. Check that `mcur`'s sense amplifier offset settles to something between 0 and 250 mV within
   a second of track power, and that an idle track then reads near 0 mA.
5. Take a thermal picture at 8 A continuous: FETs, R201, D5/D6, Q1, connectors.
6. Compare emissions relatively, with a near-field loop probe and a low-cost analyzer (a
   tinySA is enough for comparison, not for compliance).

## Open items before layout and fabrication

1. **U201's exposed pad.** TI's DRV8701 datasheet only gives the generic RGE drawing. The
   footprint assumes the common 2.45 × 2.45 mm pad (`VQFN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm_ThermalVias`).
   Check it against TI's land pattern or the LCSC/EasyEDA footprint for C90964.
2. **Copper for 12 A.** The project's VM net class is 0.25 mm, inherited from the alt board. VM,
   GND, MAIN_OUT1, KIN, KOUT, the bridge nodes and the RailCom detector's KIN/KOUT path need
   pours or wide tracks. Four layers, 1 oz outer.
   - **J1 pin 3 (Booster Common)** belongs on that list. It runs straight to J6's GND at the
     star point, as wide as the rails and not through logic ground. During a short across a
     district gap, the other booster's current returns through it.
   - J1 is now 3 positions (5.08 mm longer), so check it still fits where it was placed.
3. **Heat.** D5/D6 at ~1.8 W each need copper on both layers with vias. Keep them away from the
   comparator and opto side of the detector.
4. **J6.** It feeds the whole board through one 12 A connector: fine at 8 A main plus service
   and repeater, tight at the ~11.5 A chop limit.
5. **Q1.** IPD90P04P4-05 is G = 1, D = tab (2), S = 3. Confirm against `TO-252-2`, whose pad 2
   is the tab.
6. **VM ramp.** The DRV8701E allows at most 2 V/µs on VM. The bulk capacitance and Q1 slow a
   hot-plug, but check it once.
7. **C110 and C11 (22 nF 0805), done 2026-10-28.** Their LCSC number was C337699, a 22 nF
   **0402** part (CL05B223KB5NNNC). Now JLC's C1729, Samsung CL21B223KBANNNC (0805, 50 V, X7R,
   ±10 %); Mouser 187-CL21B223KBANNNC. The MPN moved from the ±5 % J version with it, which is
   fine for the charge pump's flying capacitor. Backup:
   `RPiPico_CS_int_v1-backups/RPiPico_CS_int_v1.kicad_sch.pre-c110-2026-10-28`.

## Programming-track ACK filter: C113 10 nF (changed 2026-10-28)

C113 on `SVC_CS` was 68 nF. With R112 (24.3 kΩ) that is τ = 1.65 ms, which stretches a decoder's
ACK out of the 4.93-6.96 ms window the firmware's library accepts.
- On the alt v2 bench a bare decoder's 10 mA ACK stayed over the threshold for 4.93 ms, the very
  edge, and reads came back NO_ACK. A 60 mA ACK would last about 10 ms and be rejected as
  over-current.
- Now 10 nF, Walsin 0805N103J160CT (NP0, 16 V; LCSC C575473, Mouser 791-0805N103J160CT), the part
  C114 already uses. τ = 0.24 ms, as on the v1C board, and the DRV8874 datasheet's value. Alt v2
  reads with the same change on the board.
- C114's LCSC number was C337699 as well, a 22 nF 0402. It is now C575473.
- Backup: `RPiPico_CS_int_v1-backups/RPiPico_CS_int_v1.kicad_sch.pre-c113-2026-10-28`.
- `LCC_RPiPico_CommandStation/work_plan.md`, "To-do and findings, 2026-10-28", has the
  measurement.

## The first build's BOM and ibom (2026-11-21)

The tag `as-ordered-2026-11-02` is the board as ordered. The PCB file has not changed since: the
boards in hand are that copper.

On 2026-11-21 the schematic's fields, and nothing else, were brought to the parts bought for the
first build (the nets, values and footprints exported the same before and after):
- **Part numbers** as bought, where the Mouser orders name the reference. C15 and C16 are now the
  50 V CL31B104KBCNFNC: they hold the detector's rectified supply, about VM - 0.7 V, 23 V at 24 V,
  and the 16 V SH31B104K160CT they had is under that. C402 and C408 the same part (on VM). C405
  and C406 the 16 V CL31A226MOCLNNC from stock (on +5V), C411 and C412 the 25 V CC1206KKX5R8BB226.
  D401 SSA34-E3/61T (its value still reads SS34). Y301's Mouser number was another crystal's
  (815-ABL-40-B2F); it is 815-ABM3-40-B2-T.
- **A "Build Note" field** where the part number does not say enough: the voltages above, J316
  bridged 2-3, a header and shunt on J327, and each solder jumper open or bridged.

`bom/ibom.html` takes the parts and placement from the PCB and the fields from
`bom/RPiPico_CS_int_v1.net`, a netlist of the schematic. After any field change, export it again,
then run ibom:

```
kicad-cli sch export netlist -o bom/RPiPico_CS_int_v1.net RPiPico_CS_int_v1.kicad_sch
```

`ibom.config.ini` holds the settings, and KiCad's ibom button reads it from this folder:
- DNP field `kicad_dnp`, so R210, R211 and C212-C214, marked DNP, are left out;
- grouped by value, footprint and part number, so parts of one value but different parts get their
  own rows;
- virtual parts shown, so J316, J324, J327 and the solder jumpers are listed, but not the test
  points, mounting holes, net tie and logos (`TP*,H*,NT*,G*,REF*`);
- shown: Value, Footprint, Manufacturer_Part_Number, Mouser Part Number, Build Note.

## Files

- `RPiPico_CS_alt_v2.kicad_pro` / `.kicad_sch`: root sheet. Edit it in KiCad.
- `RailComDetector.kicad_sch`: sheet 2. Edit it in KiCad.
- `MainDriver_DRV8701E.kicad_sch`: sheet 3. **Edit it in KiCad.** Since 2026-09-30 it is
  hand-edited. **Do not run `generate_main_driver.py` again**: it would overwrite those edits.
  The script is kept only as a record of how the sheet started.
- `derive_v2_from_alt.py`: the one-time derivation of the root and RailCom sheets from
  `RPiPico_CS_alt`. Kept as a record. It refuses to overwrite unless given `--force`, which
  would discard KiCad edits.
- `sexp_util.py`, `check_balance.py`: helpers.

```
kicad-cli sch erc RPiPico_CS_alt_v2.kicad_sch --severity-all
```

ERC as of 2026-09-30 (after the ISO6720 change): no errors, 9 warnings, all understood:
- `lib_symbol_issues` ×3: the project-local DRV8701E and TO-277A Schottky symbols are embedded,
  with no library behind them.
- `lib_symbol_mismatch` ×4: Q201–Q204 carry a flattened copy of KiCad's CSD18532Q5B, which the
  library defines by inheritance. Update Symbols from Library in KiCad syncs them.
- `multiple_net_names` ×2: both were already on the alt board. One is +3V3/IOREF on one net;
  the other is KIN, which is the detector's GND_ANALOG.

The alt board's only ERC error, U104's OUT2 driving the detector's PWR_FLAG net, is gone.
