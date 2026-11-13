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

## Planned for v2

- **The RailCom detector, read at ground level in the cutout**
  (`command_station_design.md`, "Next spin: read R4 at ground level in the cutout", 2026-11-12).
  - The DRV8701E's brake already holds KIN at ground in the cutout. So comparators on GND and
    3.3 V can read R4 differentially, and R4 and D5/D6 stay.
  - Removed: D7–D10, C13–C16, U4, U5, U7 (the ISO6720) and IC1.
  - Added: a DIR output for the locomotive's direction. It needs a GPIO, and none is spare on the
    Pico 2 W. gp15 after the boot-time Gold check is the candidate, if JP334 does not take it for
    the backlight.
- **The repeater's short protection** (`work_plan.md` Phase 8; `command_station_design.md`,
  "Output protection").
  - A held short at the jack puts about a quarter of VM, in watts, into each of R7/R8.
  - Keep R7/R8 at 2.2 Ω: they hold the peak current under U1's 6 A overcurrent minimum.
  - Add a PTC in series, sized so R7/R8 survive until it trips. Perhaps also bring U1's nFAULT
    or IPROPI to the Pico.
- **R11's Description field** still describes the part it was copied from ("taps KOUT into the
  comparator pair's shared sense node").
- Whatever int_v1's bring-up finds.
- To decide: whether this is the 0805 spin for JLC assembly.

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
