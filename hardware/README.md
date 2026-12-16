# Hardware

These are the electronics of the final prototype, as built (setup C21 in [`research/setup_register.json`](../research/setup_register.json)). The figures are the same as in the report's appendix.

## Pin-out

![Pin-out of the Pico H and MCP6004](pinout_pico_mcp.svg)

(a) Raspberry Pi Pico H from above, with the nine pins in use. The three disc channels enter the RP2040's ADC inputs (GP26, GP27, GP28) and the LED ring is driven from GP15. (b) MCP6004 quad op-amp from above: amps A, D and C carry discs A, B and C. Amp B was faulty in the first chip, so channel B moved to amp D on 10 Dec.

## One disc channel

![Schematic of one disc channel](channel_schematic.svg)

The same circuit is built three times (A: op-amp pins 3/2/1 → GP26; B: pins 12/13/14 → GP27; C: pins 10/9/8 → GP28). The bias divider is shared by all three. The planned 2.2 nF anti-alias capacitor at the ADC input was never fitted.

## LED ring

![LED ring wiring and numbering](led_wiring.svg)

(a) Wiring. The diode drops the 5 V supply to about 4.3 V, so the ring reads the Pico's 3.3 V data as high without a level shifter. (b) LED numbering, found by calibration (firmware `LED0_DEG` = 270, `LED_DIR` = −1).

## Other files

- [`gain_stage_wiring.svg`](gain_stage_wiring.svg): the breadboard wiring of the first ×5.7 gain stage on channels A and B (planned 18 Nov, setup C8). This is an earlier stage of the build. The schematic above is the final circuit.
- `*.pdf`: vector copies of the three figures above.
- [`cad/`](cad/): the 3D-printed puck (frame, feet with a pocket for each disc, LED holder, tray) as STL files. `HERD_puck_plate_1.stl` is the first print, with all parts on one plate. `parts/` holds single parts for reprints, including the later revisions (`_v2`, `_v3`, and the feet for 20 mm discs).

## Parts

Raspberry Pi Pico H (MicroPython) · 3 × piezo discs (Farnell, F1–F3 in the register) · MCP6004 quad op-amp · 1N4148 clamp diodes · WS2812B 24-LED ring (The Pi Hut Ring24) · 1N4001 · resistors and capacitors as in the schematic. The register lists each setup's exact parts and values.
