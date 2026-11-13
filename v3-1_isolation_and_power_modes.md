# LCC-Pico-Node v3.1: LCC grounds, CAN protection and the power select

Changed 2026-09-30 in `LCC-Pico-Node_v3-1 - 1206.kicad_sch`. The rules are in
`LCC_RPiPico_Common/LCC_NODE_STANDARD.md` §4.1 (Rev 24).

**History.** Earlier the same day this board got an isolated CAN transceiver (ISO1044) and a
BUS / INJECT / ISOLATED switch with MOSFETs. Balazs Racz (TCS) then pointed out, on the OpenLCB
list, three things:
- OpenLCB devices tie CAN_GND, CAN_SHIELD and PWR_NEG together;
- the command station is the ground reference;
- isolated CAN only pays off in boosters and USB-LCC adapters.

So the board went back to a plain, non-isolated interface and keeps only the useful changes.
The isolated version is saved as
`LCC-Pico-Node_v3-1 - 1206-backups/*.kicad_sch.isolated-version-2026-09-30`, a reference for the
Booster.

**Build flow.** 1206 board, hand-assembled with parts from Mouser; an 0805 JLCPCB spin later.

## What changed from v3.0

| Was (v3.0) | Now (v3.1) |
|---|---|
| RJ45 pin 3 (`CANGND`) and pin 6 (`ShldGND`) separate, both unconnected | Tied as `CANGND` (S-9.7.1.1 "shall"), and tied to GND by **JP4** (solder jumper, ships bridged) |
| Pin 7 (`BGND`, PWR_NEG) to GND by JP1 (bridged) | Unchanged. Pins 3, 6 and 7 are now all tied to GND, as OpenLCB devices do |
| No CAN ESD protection | **D13 NUP2105L** on CANH/CANL |
| F1/F2 0ZCG0035AF2C (350 mA) | **0ZCG0050AF2C**, 500 mA hold, as already populated |
| J3 CUI SLW-864587 SPDT, 300 mA: bus power in or out | **J3, four header pins in a T plus one shunt: BUS / INJECT / LOCAL** |

The transceiver is still IC3 MCP2562FD. The sheet is now 11×17 (USLedger); D13, JP4 and J3 are at
the top right. Revision 3.1, dated 2026-09-30.

## J3, the power select (T header)

A slide switch was tried first, but INJECT passes both jacks' current through J3 (up to 1 A: one
500 mA PTC per jack, as TN-9.7.1.1 allows), and the Same Sky slide switches top out at 500 mA.
Header pins and a 2.54 mm shunt are rated 2–3 A.

Footprint: `LCC:PinHeader_T4_P2.54mm_LCC_PowerSelect`. BUS, INJECT and LOCAL are printed on the
silkscreen. J3 keeps its reference and identity, so Update PCB swaps the footprint in place.

```
   BUS (2)  -  COM (1)  -  INJECT (3)
                  |
             LOCAL (4, parking pin)
```

| Shunt on | Power |
|---|---|
| COM–**BUS** | Bus power into the rail through D2/D3. VEXT, if connected, is OR-ed in but never reaches the bus |
| COM–**INJECT** | Rail wired to VLCC: VEXT feeds both jacks, up to 500 mA each through F1/F2, or the bus feeds the node without VEXT |
| COM–**LOCAL** (or no shunt) | Bus power not used; VEXT only |

- **Safe by geometry:** a shunt can only join COM to one neighbour. The outer pins are 5.08 mm
  apart and the diagonals 3.6 mm.
- **Grounds:** tied in every position.
- **INJECT:** VEXT must be 9–15 V, from a supply that powers nothing else ground-referenced.
  Never inject from a track supply.
- **Labels:** mark the node with its maximum supplied current, 500 mA per jack.

## Parts

| Ref | Part | Mouser | LCSC (0805 spin) |
|---|---|---|---|
| J3 | Four 2.54 mm header pins (cut from a strip) and one 2.54 mm shunt | any | n/a (THT) |
| D13 | onsemi NUP2105LT1G, SOT-23 | 863-NUP2105LT1G | C14486 |
| F1, F2 | Bel Fuse 0ZCG0050AF2C, 1812 | 530-0ZCG0050AF2C | C3762102 |
| JP4 | Solder jumper, bridged | n/a | n/a |

## Open items

1. **The current label: done 2026-09-30.** The PCB's bottom-side label at (178.2, 80.7) is now
   `LCC:power-provider-500mA`, a copy of the 400 mA label with the text changed. The labels are
   PCB-only items, not in the schematic. Still check that the `power-usage-100mA` label matches
   what the node draws from the bus.
2. **In KiCad:** Tools → Update PCB from Schematic. J3's footprint changes; D13 and JP4 are added.
   RPiPico1's footprint changes to `LCC:RPi_Pico_SMD_TH_RF_Keepout` (set 2026-10-01), so expect a
   warning that pins 41–43 have no pads (they are unconnected).
3. **Pico 2 W antenna placement.** The new footprint carries KiCad's Pico W antenna keep-outs,
   with no copper on any layer:
   - between the pin rows (±7.1 mm), from 17 mm off the module's centre to its antenna end (the
     end away from the USB connector);
   - 42 mm wide for 10 mm beyond that end.

   Pins 18–23 stay usable, routed from the outside of the pad rows. Overhanging the card edge is
   not needed and would cost those pins.
   - **Recommended:** turn the Pico 180° so the antenna end is flush with a card edge and the USB
     faces inward. USB is bench-only now (firmware updates go over LCC), so leave a clear lane in
     front of it for a cable on the bench.
   - **If the USB end stays at the edge,** the keep-out cuts a slot in the planes under the
     antenna, mid-board. That still works, but with less range.
   - Either way, keep the display, its ribbon and any metal away from the antenna end. Header
     sockets that raise the module also help.
4. **ERC** shows no errors. Warnings that remain:
   - the library warnings, as before, plus two for the new ground symbols;
   - four `global_label_dangling` warnings for the parked INT0/INT1 labels. These labels were
     there before.
