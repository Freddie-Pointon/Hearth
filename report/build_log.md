# HERD IoT – Build Log (DESE71003 Sensing & IoT)

Double-tap puck: piezo contact mics locate a double tap on the table; beamforming mics then stream audio from that direction.
One entry per chat, appended on "log session". Tags: [Sensing] [IoT] [DSP/technical] [Integration] [Perf/Scal/Sec]

---

## 2026-11-12 – Contact mic front-end build (workshop session)
Chat: contact mic front-end build, continuing from "Contact mic system setup" (2026-11-11)

### What I worked on
Built and bench-tested the full 3-channel piezo analogue front end on a breadboard (Raspberry Pi Pico H RP2040 + MCP6004 quad op-amp), stage by stage with a meter check after each stage, then verified each channel live with MicroPython ADC scripts.

### Hardware as built
- [Sensing] Op-amp confirmed MCP6004 (14-pin DIP), notch facing the Pico, straddling the centre gap.
- [Sensing] Parts checked before use: 10 kΩ ×5, 1 MΩ ×3, 1 kΩ ×3 all in tolerance on the meter; 1N4148 ×6 forward ~500–750 mV, open in reverse; 100 nF ceramics measured 104 nF; 10 µF electrolytic measured 14 µF (accepted: only slows VBIAS settling, τ ≈ 70 ms vs 50 ms).
- [Integration] Power: Pico pin 36 3V3(OUT) → top + rail; pin 38 GND → top − rail; pin 33 AGND → top − rail. Top and bottom rails bridged (+ to +, − to −). Pins 37 (3V3_EN), 39 (VSYS), 40 (VBUS) left empty. Measured 3.25 V on both rail pairs.
- [Sensing] VBIAS: 10 kΩ/10 kΩ divider from the top rails into column V (third column right of the Pico's last pins); jumper across the gap (row f→e) joins both halves; 10 µF from V (bottom half) to bottom − rail. Measured 1.63 V on both halves.
- [Sensing] Op-amp power: pin 4 (VDD) → bottom + rail; 100 nF from pin 4 → bottom − rail; pin 11 (VSS) → top − rail. Spare amp D tied off as a buffer at VBIAS: pin 12 → V, pins 13–14 joined. Measured pin 4 3.3 V, pin 11 0 V, pin 14 1.6 V.
- [Sensing] Each channel = piezo → 10 kΩ series → op-amp +IN; 1 MΩ +IN → VBIAS; 1N4148 clamps (anode at +IN → cathode 3V3; cathode at +IN → anode GND); unity-gain buffer (OUT tied to −IN); 1 kΩ series output → Pico ADC.
  - Channel A: amp A pins 1/2/3; output via column Y (between V and chip) → Pico pin 31 (GP26/ADC0); piezo A into column X (left of V).
  - Channel B: amp B pins 7/6/5; VBIAS carried by jumper from V (row d) to column W (2nd column right of chip); output column Y_B (3rd right) → Pico pin 32 (GP27/ADC1); piezo B into X_B (1st right).
  - Channel C: amp C pins 8/9/10 on the top half; W joined across the gap (row e→f) to carry VBIAS up; output Y_C top → Pico pin 34 (GP28/ADC2); piezo C into X_C top.
- [Sensing] 2.2 nF anti-alias caps (with the 1 kΩ, fc ≈ 72 kHz) NOT fitted – none available; a free hole is left in each Y column.

### Problems and fixes
- [Sensing] ANENG DM850 has no capacitance mode and showed low battery → switched to FTIKE DT-9205A+. Its capacitance read 0 because the probes were in COM/VΩ; capacitance uses the Cx pair (red in mA, black in COM). Probe returned to VΩ afterwards.
- [Sensing] Amp D output (pin 14) read 0 V. Columns read correctly (pin 4 col 3.3 V, pin 12 col 1.63 V) but pin 4's leg read 0.05 V: chip legs not gripped by the breadboard contacts. Reseating the chip fixed it (pin 14 → 1.6 V). Lesson: measure on the chip legs, not just the columns; reseat first if readings go odd.
- [Integration] AGND jumper was in pin 32 (GP27) instead of pin 33; moved. No harm (GP27 was an unused input) and it freed pin 32 for channel B.
- [IoT] Thonny's "Install MicroPython" dialog showed empty family/variant lists (online list didn't load). Fixed by dragging the RPI_PICO .uf2 from micropython.org onto the RPI-RP2 drive. Thonny "Connection lost – EOF" after unplugging was cleared with Stop/Restart.

### Decisions and reasons
- [Sensing] Keep unity gain for now; decide on gain (e.g. 100 kΩ/10 kΩ non-inverting, G = 11, Rg to VBIAS) only after DMA firmware measures true tap peaks at realistic distances.
- [Sensing] Do not substitute 100 nF for the 2.2 nF filter cap: with 1 kΩ it gives fc ≈ 1.6 kHz and would blunt the tap onset that the timing relies on. Acceptable alternatives: 1–4.7 nF ("102"–"472").
- [Integration] VBIAS split across both halves of column V, and extended to column W for channels B and C, because one half-column (4 free holes) cannot hold all bias connections.
- [DSP/technical] Thonny for bench testing (flashes firmware, no project setup); VS Code later for the laptop-side Python reader. MicroPico extension is an option for Pico work in VS Code.
- [Sensing] Coupling: brass side down, thin double-sided tape (not foam); heavy workshop bench damps taps more than typical tables.

### Results and data
- [IoT] MicroPython v1.29.0 (2026-08-24) on RP2040, Thonny 5.0.1 (x64), Pico on COM7. Blink test passed.
- [Sensing] Channel A alone (100 ms windows, peak = max|v − 32768|): rest 1.65 V, noise pk 0.02 V, light taps 0.05–0.11 V, firm double tap ≈ 0.7 V.
- [Sensing] A + B: both rest 1.66 V, noise pk 0.02–0.03 V; both respond to taps.
- [Sensing] A + B + C with GP23 driven high (Pico SMPS PWM mode): rest A 1664 mV, B 1663–1664 mV, C 1666–1667 mV; pk A 23–24 mV, B 21–22 mV, C 25–27 mV. All three detect taps.
- [Perf/Scal/Sec] The pk figures include a 13–17 mV offset from the assumed 1650 mV centre; true noise about each channel's own mean ≈ 9–10 mV (~12 LSB at ~0.8 mV/LSB, 12-bit ADC). Firm-tap margin ≈ 70:1. GP23 high gave no clear noise reduction (20–30 → 21–27 mV pk).
- [DSP/technical] The Python polling loop samples only a few kS/s per channel, so tap peaks are underestimated; light taps may be missed.
- Files: no data or scripts saved to C:\IoT this session (screenshots were shared in chat only). Test scripts: 1-, 2- and 3-channel ADC monitors (ADC 26/27/28, 100 ms windows, mV output, GP23 high).

### Open issues / next steps
- [Sensing] Confirm tap-by-tap mapping: tapping beside each disc should give that channel the largest peak (not yet confirmed).
- [DSP/technical] Write DMA firmware: round-robin ADC on GP26–28 (500 kS/s total, ~166 kS/s per channel), per-channel baseline subtraction at startup, adaptive threshold (~5× noise RMS), GP23 high, tap timestamps; then laptop Python reader computing TDOA, ideally by cross-correlation of the tap waveforms.
- [Sensing] Measure true peaks at realistic tap distances → decide on gain; fit 2.2 nF caps if aliased noise shows up.
- [Integration] Transport: tape the board to card, tape over jumpers and chip, carry flat; re-run the 3-channel script on arrival. Take from workshop: ≥3 × 2.2 nF, ≥3 × 100 kΩ, spare 10 kΩ/1 MΩ/1 kΩ/1N4148, multimeter or 9 V battery, ruler.
- [Sensing] Mount discs in the puck triangle (~7–8 cm) once timing works; beamforming mics and LED are a later build stage.
- Report: save a top-down photo of the breadboard, a photo of the discs, and the 3-channel noise screenshot into C:\IoT\report\.

---

## 2026-11-14 – Testing workflow set-up for tap localisation
Chat: testing workflow and research workbook planning (title not visible to Claude). Follows "Contact mic setup progress" (13 Nov), which planned today's steps.

### What I worked on
Planned today's tap-localisation work (board re-check → geometry → DMA burst capture → gain decision → first TDOA), taped the three discs into the test geometry, and designed an automated testing and logging workflow: one command per test, automatic data capture and figures, and a single-file research workbook updated after every test. Set up the laptop Python environment and wrote the workflow spec. No tests run and no code written yet.

### Hardware as set up (config C1)
- [Sensing] Discs taped brass side down at the vertices of an equilateral triangle drawn on the home wooden desk, side 7.5 cm centre-to-centre. Placement approximate; centre-to-centre distances not individually measured.
- [Sensing] Black duct tape covering a different area of each disc; leads not taped down. Left as is for now.
- [Integration] Pin mapping confirmed: A = Pico physical pin 31 (GP26/ADC0), B = pin 32 (GP27/ADC1), C = pin 34 (GP28/ADC2). Pin 33 is AGND. Circuit unchanged from 12 Nov (unity gain, no 2.2 nF caps).

### Problems and how they were solved
- [DSP/technical] Is exact disc placement important? Worked through it: a 2 mm error on the 75 mm baseline is under 3%, about 1–2° of angle error at worst. That is comparable to one sample per channel (6 µs ≈ 2–6 mm of path at an assumed 300–1000 m/s bending-wave speed in wood). The ~3 cm disc diameter adds the same early arrival at every disc for a distant tap, so it cancels in the time differences. Talkers sit tens of degrees apart and the beam is wide, so ±5° is acceptable. Fixed placement offsets can be calibrated out with marked tap points. Decision: measure rather than perfect, refine later if needed.
- [Sensing] Uneven tape coverage and loose leads flagged as a possible cause of differing waveforms between channels (which matters for cross-correlation) and cable-borne signals. Recorded in C1 as a known risk to revisit if channels mismatch.
- [IoT] pip warned that its Scripts folder is not on PATH. No action needed: everything runs as `py -m ...`.
- [Integration] Confusion between physical pin numbers (31/32/34) and GPIO names (GP26/27/28) resolved: they are the same pins.

### Decisions and reasons
- [DSP/technical] Capture with a continuous DMA ring buffer and pre-trigger (target ~50 ms per capture including ~10 ms before the trigger). Reason: 50 ms at 500 kS/s is ~50 KB against 264 KB of Pico RAM, so the Pico can't record for long, and a capture started by the trigger would lose the first arrival that the timing depends on.
- [DSP/technical] Time taps by onset (or by cross-correlating a short window around it), not the whole waveform. Reason: bending waves in a plate are dispersive, so the ringing smears; clipped peaks barely affect onset timing.
- [IoT] Burst transfer only, never continuous raw streaming. Reason: 3 channels × 500 kS/s × 2 bytes ≈ 1 MB/s, at the limit of the Pico's full-speed USB.
- [Integration] Test loop: Claude writes code straight into C:\IoT\code\ via the Filesystem connector. The user runs one command per test; the script uploads the firmware with mpremote (no Thonny, so no COM-port clash), captures, saves data and metrics, prompts for physical observations, makes figures and copies a "done T###" message to the clipboard. The user pastes it, and Claude writes the test's entry.
- [Integration] Research workbook = one self-contained HTML file (C:\IoT\research\workbook.html) with figures embedded, rebuilt automatically by a watcher script from per-test entry.md files. Reason: the user wants a single scrollable file; Word can't be updated directly through the connector and is clumsy for long, figure-heavy documents; a Claude Doc would live away from the data.
- [Integration] Figures are made by analysis scripts on the laptop, not in Claude's sandbox. Reasons: reproducible from code + data (good for the report), faster, and avoids moving binary image files through the connector.
- [Integration] Test IDs T001, T002, … with one folder each; hardware configurations tracked as C1, C2, … in a setup register so data stays comparable after changes. Angle convention: 0° = from the triangle centre towards disc A, anticlockwise viewed from above; distances in cm from the centre.
- [Integration] Scripts find the Pico by USB vendor ID 2e8a, not by COM number, which can change between USB ports.
- [Integration] Code under git where possible; the code version is stamped into every test's test.json.
- [Integration] Per-test workbook entries are the one exception to "don't log during a session"; this build log refers to tests by ID. Project instructions updated with a Testing workflow block.
- [Integration] Claude Code considered (could run tests itself with no paste step) but not used for now, as it doesn't share this Project's chats or memory.

### Results and data
- [IoT] Laptop: Python 3.12.7. Installed numpy 2.5.4, matplotlib 3.11.2, pyserial 3.5, mpremote 1.29.0, watchdog 7.1.0 (pip 24.2). Import check printed "all ok".
- [IoT] `py -m mpremote devs`: Pico on COM7, USB ID 2e8a:0005 (MicroPython), serial E664A836A357C429. Other COM ports are Windows Bluetooth serial ports.
- Files: C:\IoT\research\WORKFLOW.md v1.0 created (roles, folder layout, test IDs, setup register with C1, environment, session procedure and keys, data formats, workbook, entry template, Claude's steps on "done T###", provisional test plan). No test data yet.

### Open issues / next steps
- [Sensing] Tap-beside-each-disc mapping check still not done → becomes T001 label_check.
- [Integration] Next chat: write the Pico burst-capture firmware, run_test.py, the T001 analysis, build_workbook.py and start_session.bat into C:\IoT\code\, one piece at a time; run T001 as a dry run of the full loop, then T002 burst_capture. Start-of-chat prompt prepared.
- [DSP/technical] Provisional plan (WORKFLOW.md §12): T001 label_check, T002 burst_capture, T003 gain_headroom, T004 arrival_order, T005 angle_sweep, T006 puck_geometry (4.5–5 cm triangle).
- [Sensing] Revisit tape coverage and lead taping if channel waveforms differ; measure actual centre-to-centre distances if angle errors show a fixed bias.
- [Integration] Check whether git is installed. WORKFLOW.md change log uses a placeholder chat title.
- Build log: the 13 Nov chat "Contact mic setup progress" (day plan, Bela comparison, piezo output and clipping/gain discussion) has no entry here yet.

---

## 2026-11-17/18 – Workshop session: disc checks, heavier table (T011), gain stage plan
Chat: workshop set-up changes, disc checks and gain stage (title not visible to Claude). Follows "Capturing waveforms at A, B, and C" (17 Nov, T001–T010), which has no build-log entry yet.

### What I worked on
Back in the workshop: decided what to change in the set-up, checked the piezo discs with a multimeter, re-ran the two-disc tap test on a heavier workshop table (T011, config C7), and designed a gain stage for channels A and B to make the system respond to lighter taps. Ended by moving to a new location and desk.

### Problems and how they were solved
- [Sensing] Do the piezo leads need to be the same length? No. 20 cm of extra wire adds ~1 ns, against lags of ~300–1000 µs and a 6 µs sample period; lead capacitance is negligible next to the disc's ~28 nF. What matters is that leads don't move (a tap on a lead gave 743 mV in T007): twist each pair, tape it flat with a small slack loop at the disc, route it away from tap spots.
- [Sensing] Multimeter checks, done off the breadboard (in circuit the meter reads the 1 MΩ bias as well) and without holding both probe tips (body resistance is a few MΩ): resistance on the highest range (OL = no leak) and capacitance. Disc S broke during handling and was retired (it was the leaky, strongest outlier anyway). The other three discs read 27–30 nF (~11% spread). That spread is far smaller than the 2–4× strength differences seen in T005–T007, so mounting and coupling, not the discs, cause most of the mismatch. Electrically the spread only moves each disc's low-frequency cut-off with the 1 MΩ bias from ~5.3 to 5.9 Hz.
- [Sensing] Mounting: thin double-sided tape discussed (foam tape rejected, it damps the vibration); used the same amount of masking tape on each disc instead.
- [Sensing] On the heavier workshop table taps had to be knocks to trigger at 30 mV, and some hit the discs directly. T011: see workbook.
- [DSP/technical] A direct hit on disc B was reported as "C first". Cause: each channel's onset is 20% of its own peak. On the empty channel C that is under 2 mV, so a noise spike counts; B swung rail to rail (0–3.3 V), so its 20% point came later. Scoring artefact, not a signal on C.
- [Sensing] Pre-tap hump (T003–T007) gone on the workshop table (T011). The user's arm was not on the desk in earlier tests either, so the likely cause is the light home desk flexing or rocking as a whole.

### Decisions and reasons
- [Sensing] Add gain on channels A and B (not yet tested): remove the OUT–(−IN) jumper, fit 47 kΩ from OUT to −IN, and 10 kΩ in series with a 100 nF ceramic ("104") from −IN to GND. Channel A: pins 1 (OUT) / 2 (−IN); channel B: pins 7 / 6; pins 3, 4, 5 untouched. Gain = 1 + 47/10 = 5.7 for taps, 1 at DC, so each output still rests at VBIAS ≈ 1.65 V. Reason: the heavier table moves less for the same force and the discs fed the ADC at unity gain; the ADC's own noise likely dominates, so gain should improve the real signal-to-noise ratio. The capacitor to GND keeps the DC gain at 1 and avoids loading the shared VBIAS node (supersedes the 12 Nov idea of 100 kΩ/10 kΩ with Rg to VBIAS).
- [Sensing] 100 nF instead of the planned 1 µF (only 104 ceramics available): gain starts at fc = 1/(2π · 10 kΩ · 100 nF) ≈ 160 Hz instead of ~16 Hz. Accepted: the tap onset is a sharp edge (kHz content) and still gets ×5.7, while slow knocks and the 46–48 Hz / 130–230 Hz desk motion get less gain. Identical parts on both channels, so the filter's delay cancels in the time difference. Electrolytic 10 µF was the fallback (polarised, leakage shifts the resting level a few mV).
- [Sensing] Trigger: resting noise is 1.8 mV rms but the diag shows spikes of 15–19 mV, so at unity gain the threshold cannot safely go below ~20 mV. Re-set it from the diag after the gain change.
- [Integration] Parts to keep: 4–5 each of 47 kΩ, 10 kΩ and 104 (2 now, 1 for a third channel, spares); 1% metal-film resistors preferred so gains match.
- [Integration] Setup register: C3–C6 were missing and have been backfilled from the T003–T010 entries; C7 added. The gain stage and the new desk will each be a new config.

### Results and data
- [Sensing] T011 (C7, workshop table): sign of the lag correct in every usable tap; lags about half of T007's, so the wave travels ~2–3× faster on this table (~170–290 m/s vs ~75–115 m/s); hump gone; stronger-disc onset bias still present. See workbook T011. Data: C:\IoT\research\T011_table2_two_disc\.
- [Sensing] Disc capacitances 27–30 nF (three remaining discs).
- Files: C:\IoT\research\T011_table2_two_disc\entry.md (new); C:\IoT\research\setup_register.json (C3–C7 added); C:\IoT\report\gain_stage_wiring.svg (breadboard wiring diagram for the gain stage, for the report appendix).

### Open issues / next steps
- [Sensing] Gain stage: confirm it is built as in gain_stage_wiring.svg, then run the hands-off diag (`py C:\IoT\code\check_pico.py --diag --secs 10`): resting ~1660–1670 mV expected, noise higher than before. Set the trigger from it.
- [Sensing] New location and desk = new config: record table type and weight, which disc is on which channel (by capacitance label), and the leak-test results.
- [Sensing] Repeat T011 on the new desk (more taps beyond B: only 2 usable in T011), then the cap-1.4 double-tap rerun of T010 (written, never run).
- [DSP/technical] Single-tap mode should skip unplugged channels (as `--discs AB` does in double-tap mode); replace the 20%-of-own-peak onset with a method that doesn't favour the stronger disc (fixed mV threshold or cross-correlation); plan per-surface calibration of the lag scale.
- [Sensing] B rested at ~1659 mV in T011, just under the 1660–1670 target: watch for a slight leak.
- Build log: entries still missing for 13 Nov and for 17 Nov ("Capturing waveforms at A, B, and C", T001–T010).

---

## 2026-11-18/19 – Dining table: gain stage, metrics v2, sharp-tap finding (T014–T023)
Chat: new testing session at a new location (title not visible to Claude). Follows the 17/18 Nov workshop session.

### What I worked on
Moved to a solid dining table and brought up the x5.7 gain stage on channels A and B. Defined config C8 and repeated T011 on the new table (T014–T016). Rewrote the onset analysis (metrics v2) after channel B's electrical noise broke the scoring. Found that tap sharpness, not the table, decides whether a tap can be located (T016 vs T017). Ran the first working double-tap tests, with a pen (T018) and with a finger (T023). Chased channel B's 31 kHz noise (T019–T022). Planned the next build stage: a 3D-printed puck shell for the contact mics, and INMP441 beamforming mics.

### Hardware and configs
- [Sensing] Disc labelled "A" broke during setup. Now: 30 nF disc on channel A (pin 31, GP26), 26.9 nF disc on channel B (pin 32, GP27), C empty. No spare disc left.
- [Sensing] C8 (18 Nov): solid wooden four-person dining table (weight not recorded); discs 7.5 cm apart in a line, masking tape, brass side down; tap spots 15 cm beyond each disc (measured with a ruler) and 15 cm out on the halfway line. Gain stage on A (pins 1/2) and B (pins 7/6): 47 kΩ OUT to −IN, 10 kΩ + 100 nF (104) in series from −IN to GND, as in gain_stage_wiring.svg. Gain 5.7 above ~160 Hz, 1 at DC. cap-1.4, 20/30 ms, 30 mV trigger.
- [Sensing] C9 (used for T019–T023, not yet in setup_register.json): B's gain stage re-laid, with the 10 kΩ in a new hole on pin 6's row, the 104 in a new end column, and wiring tidied.

### Problems and how they were solved
- [Sensing] Gain stage brought up one channel at a time.
  - With gain on A only, the hands-off diag gave A resting 1666 mV (2068 counts), B 1633, C 1669 mV, and max deviation A 10–12, B 11–15, C 8–15 mV per 250 ms. So A's 104 blocks DC and the stage is stable.
  - After wiring B: resting A 1668, B 1679, C 1670 mV; max deviation A 9–11, B 12–18, C 8–15 mV.
  - A hands-off diag shows DC level and stability, not tap gain.
- [Sensing] T014: B's gain stage was miswired, so A read first in 29/30 taps. User rewired B. See workbook.
- [DSP/technical] T015: every capture was rejected as "desk wasn't quiet", and quiet taps were biased towards A.
  - Cause: B carried 5.7–6.2 mV rms of electrical noise around 31 kHz (A 2.1–2.4), just over the 5 mV quiet limit.
  - The per-channel onset threshold (3 × own noise) was also ~18 mV on B against ~7 mV on A, which caused the A bias.
  - Fixed with metrics v2 (below).
- [DSP/technical] Metrics v2 (`code\analysis\common.py`, `standard_plots.py`, `tap.py`, `double_tap.py`):
  - A causal 4th-order Butterworth low-pass at 15 kHz is applied before every metric except clip fraction. It is identical on all channels, so lags are unchanged. Gain 0.707 at 15 kHz, 0.037 at 31 kHz.
  - One onset threshold shared by the discs in use: max(8 × the largest high-passed quiet-window rms, 3 mV), exceeded for 3 samples in a row.
  - `--discs AB` now works in single-tap mode; empty channels are ignored. `--replot T### --discs AB` re-scores a test.
  - New columns noise_raw_mV and onset_thr_mV.
  - Bug found in testing: starting the filter from the first raw sample inflated B's threshold to 24 mV. It now starts from the mean of the first 50 samples.
  - T014 and T015 re-scored. Do not replot T001–T013: their entries quote v1 numbers.
- [Sensing] T015/T016: soft and firm fingertip taps carry no timing on this table. The whole top flexes at ~200 Hz, A and B cross-correlate within 0–30 µs at every spot, and "first" goes to the bigger disc (B in T016). See workbook.
- [Sensing] T017: sharp taps with the end of a pen fix it. See workbook.
- [Sensing] B's 31 kHz noise, in steps:
  - (1) Taping a resistor on B and then re-seating it: no change (diag B 17–21 mV against A 10–11).
  - (2) Re-laying the 10 kΩ and 104: diag B 11–12 mV. But in T019 B's peaks fell 3–8× and its raw noise (1.8 mV rms) matched the empty unity-gain channel C. The meter showed the wiring correct.
  - (3) Red-lead swap (T020): disc B on channel A gave 574 mV with A noise 2.3 mV rms; disc A on channel B gave 704 mV with B noise 6.4 mV rms.
  - Conclusions: both discs, their leads and their ground points are fine. The noise belongs to channel B's board-side input area. T019 most likely had disc B's red lead poorly seated, which weakened both signal and noise.
  - (4) 60 s live diag while moving B's lead and the USB cable: B's settled reading stepped 20 → 27 → 31 → 37–45 → 68–75 mV and its resting level moved to 2133 counts (1718 mV). A rerun was back at ~22. The steps were B's resting level shifting with handling (likely leakage at the 1 MΩ input from skin moisture), not extra noise. No routing change brought B below ~20 mV.
  - B's resting level so far: 1633, 1679, 1694, 1648, 1652, 1718 mV, each change after handling.
- [Sensing] T018 event 4: tap 2 beyond A read B first. The user noticed that second tap was weaker. A's front crossed the ~12 mV shared threshold ~80 µs late. This is the remaining amplitude bias (B is 1.4–2.9× more sensitive than A).

### Decisions and reasons
- [Sensing] Keep gain 5.7 on A and B. Pen taps peak at 165–808 mV with no clipping.
- [Sensing] Triggers:
  - Single-tap mode: 30 mV (largest A/B diag deviation 18 mV × 1.5–2; C's spikes peak at 15 mV).
  - Double-tap mode (raw fast-rise trigger, no filtering): 40 mV for pen taps, 30 mV for finger taps.
- [DSP/technical] Metrics v2 is the standard from T016 on.
- [Sensing] Key finding: localisation needs a sharp tap onset. Pen taps launch a travelling wave with a clear front; soft fingertip taps only flex the whole top. The pen is the reference tap for now.
- [Sensing] Fix B's noise in hardware rather than by more searching, identically on both channels:
  - 10 nF ("103") from each ADC-side Y column to GND: ~16 kHz with the 1 kΩ. 4.7 nF ("472") is acceptable; not 100 nF.
  - 220 pF ("221") across each 47 kΩ: ~15 kHz.
  - Do not put a capacitor directly on the op-amp output.
- [Sensing] Disc sensitivity mismatch (to do later):
  - Better mounting first.
  - Then either per-disc thresholds scaled by a calibration ratio (B/A ≈ 2.3–2.9 at the middle spot in T017/T018), or amplitude-independent timing: constant-fraction of each disc's own front peak, or cross-correlation of the first ~0.3 ms.
  - Compare the methods on the T017/T018 data before changing firmware.
- [Integration] Puck rig (3D-printed shell, CAD to start):
  - The three discs are the puck's feet, so the load is shared equally and no tape is needed.
  - Each disc sits in a soft isolation ring, so taps can't travel disc-to-disc through the shell.
  - Spacing as large as the shell allows (7.5 cm gives a maximum lag of only ~90 µs on this table; 4.5–5 cm would give ~55 µs).
  - Brass side down, directly or through a thin hard pad; no foam on the contact face.
  - Short twisted leads with strain relief, routed away from the Pico.
  - Order spare discs from one batch.
- [Sensing] Beamforming mics: INMP441 (I²S MEMS). Digital, so it avoids the analogue noise issues; two mics can share a data line (L/R), and the Pico reads I²S via PIO.
- [Sensing] Soft finger taps: double-tap detection works, but direction would need a hard tap surface, calibrated amplitude, or another source (e.g. the talker-localisation mics).

### Results and data
- [Sensing] T014 (fail), T015 (partial), T016 (info), T017 (pass): entries written; see workbook.
- [IoT] T018: first working run of cap-1.4 double-tap mode with pen taps, 15/15 double taps detected (T010: 0/20 with cap-1.3). Lags match T017. See workbook once the entry is written.
- [Sensing] T019 (C9): pen taps time correctly even with B at about a fifth of its usual size; shared threshold 6.1–7.2 mV. T020–T022: red-lead swap diagnostics (T021/T022 reused the swap tag, so lead state is to be confirmed). T023: double taps 15/15 detected, mixed finger and pen (pen = events 2, 12, 13, 14 by amplitude, to confirm). Soft finger taps read B first by 0.7–2.3 ms; pen taps timed correctly.
- Files:
  - Tests: C:\IoT\research\T014_table3_two_disc, T015_table3_two_disc, T016_table3_firm, T017_table3_sharp, T018_pen_double, T019_table3_sharp_lownoise, T020/T021/T022_lead_swap, T023_finger_double.
  - entry.md written for T014–T017.
  - setup_register.json: C8 added, then a note on T014's miswiring, the 31 kHz noise and the polarity.
  - Code: C:\IoT\code\analysis\common.py, standard_plots.py, double_tap.py, C:\IoT\code\tap.py (metrics v2; code hash files-efdb6fc268, later files-b004dcb0fc).

### Open issues / next steps
- [Sensing] Fit the capacitors (C10), then run the diag (B should fall from ~20 towards A's ~10–11 mV) and a pen test (`table3_sharp_filtered`).
- [Sensing] Third disc plus a gain stage on channel C (pins 8 OUT / 9 −IN / 10 +IN, same parts and capacitors), then the first three-disc direction test with the pen.
- [Integration] Weight test for the shell: loose discs, an equal weight on each through the same soft pad (e.g. 0 / 50 / 100 / 200 / 500 g), 5 pen taps per step at one spot. Find where peaks and lags stabilise; the puck needs at least 3× that load.
- [Integration] Start the CAD for the shell; INMP441 prototyping after that.
- [DSP/technical] Quality check should require an onset on every disc in use (T017 cap 12 passed with only B). Double-tap "ringing died" level (15 mV at a 30 mV trigger) sits below B's noise; reporting only.
- [Sensing] A and B swing in opposite directions for the same tap: probably one disc's leads reversed. Allow for the sign in any cross-correlation.
- [Sensing] B's resting level drifts after handling: handle leads by the insulation and let the board settle before tests.
- Workbook: entries for T018–T023 to write; C9 and C10 to add to setup_register.json; confirm the lead state for T021–T023 and which T023 events were pen taps.
- WORKFLOW.md §2 still says tests live in research\tests\; they are in research\ directly (code uses TESTS = RESEARCH). Update the spec.
- Build log: entries still missing for 13 Nov and for 17 Nov (T001–T010).

---

## 2026-12-03 – Channel C, B↔C swap diagnosis, mounting, first angle sweeps (T024–T033)
Chat: electronics session on the puck (title not visible to Claude). Logged 4 Dec. Follows the 18/19 Nov session and the planning chats of 20 Nov ("Piezo sampling rate") and 26 Nov ("Piezo direction sensing project"), which are not in this log yet.

### What I worked on
Re-checked channels A and B with freshly fitted discs (which of the four discs went where is unknown), found the laptop charger was doubling the noise, built channel C's gain stage, and ran the first three-disc tests. A B↔C lead swap separated disc, channel and mounting effects. Retaped the discs, then added direction finding (plane-wave TDOA) and a sweep mode to tap.py and ran two rough 40° sweeps. Started the weighted-mounting test with a 102 g mass on disc A.

### Hardware and configs
- [Sensing] Channel C gain stage built as a copy of A: removed the pin 8–9 jumper, 47 kΩ from pin 8 (OUT) to pin 9 (−IN), 10 kΩ from pin 9 to a free column, 104 (100 nF) from that column to the GND rail. Pins 10–14 untouched; pin 8 → 1 kΩ → Pico pin 34 (GP28) as before. Gain 5.7 above ~160 Hz on all three channels now. Breadboard diagram shown in chat, not saved.
- [Sensing] Filter capacitors (103 / 221) still not fitted.
- [Sensing] Geometry: three discs in an equilateral triangle, side 7.5 cm (radius 4.33 cm). Viewed from the user's side: A far left, B right, C top middle, so A 0°, B 120°, C 240° anticlockwise from above (WORKFLOW convention, confirmed with a photo). Table: wooden; whether it is the C8 dining table is not recorded.
- [Sensing] Mounting sequence: T024 two discs, masking tape. T027 three discs, masking tape. T028 same, with B and C leads swapped at the board. T029 retaped with firmer green/yellow striped tape, swap still in. Swap undone before T032 (same tape). T033: 102 g mass on A (whether A's tape stayed on underneath not recorded); B and C tape removed, so loose and unloaded.
- [Sensing] Configs: every test this session reads "setup C?". New config IDs still to define (see open issues).

### Problems and how they were solved
- [Sensing] Laptop charger: on charge, hands-off diag max deviation A 23–24, B 43–48, C 23–25 mV. Off charge: A 11–14, B 19–22, C 9–16 mV. Empty channel C rose too, so the interference was board-wide (supply/ground via USB). Rule: run tests on battery.
- [Sensing] T024 (A/B check, discs AB, 40 mV trigger): side ID 10/10, peaks 590–1660 mV, no clipping. Mid spot: A first 4/5, lag +38 µs (median), so ~40–55 µs offset in A's favour; B's waveform slower and lower in frequency than A's. B/A at mid 0.69 (old pair 2.3–2.9), so the old 2–3× gap followed the discs/mounting, not channel B's gain. B raw noise 6.4 vs A 3.0 mV rms with a different disc. A and B still swing in opposite directions at onset.
- [Sensing] Channel B noise: user's reading (wiring) confirmed. Channel C, built like A, has A's noise (diag 9–12 mV; raw 1.9–2.4 vs B 6.1–6.4 mV rms in T027–T033). Parked until soldering. Components on B were checked earlier by the user.
- [Sensing] Channel C bring-up: resting 1603 mV just after wiring, 1615 mV a few minutes later, 1660 mV by T029 (handling leak drying out). Max deviation 10–14 mV settling to 9–12 mV.
- [Sensing] B's resting level crept up through the session: 1741 → 1748 → 1771 mV, unchanged by disc swaps, so it belongs to channel B's input (likely leakage). Still ~1.5 V from the top rail.
- [Sensing] One diag ended with max deviation 599 / 626 / 611 mV on all three channels together with no row above 20 mV: a mechanical knock on the table at the end, not electrical. Keep the laptop off the tap table.
- [Sensing] T027 (three discs, masking tape): side check 15/15. Centre (10 taps): B/A 1.12 (1.07–1.14), C/A 0.70 (0.66–0.74); C first 9/10, A +14 µs, B +38 µs after A (medians). B was the strongest disc but the latest, so not the amplitude-threshold bias. Tap 7: B's noise crossed the 7.9 mV onset threshold 9.7 ms early (scoring artefact).
- [Sensing] T028 (B↔C leads swapped at the board, tap spots unchanged): the delay followed the disc at position B (now on channel C, +34 µs after A, vs +38 µs on channel B before). Sensitivity followed the channel (channel B/A 1.13, channel C/A 0.78). Noise stayed on channel B (6.4 mV raw). Conclusions: the disc at position B was poorly coupled (user: less well mounted; user ruled out grain); channel B has ~13 % more gain and channel C ~25 % less than A (part tolerance, likely the 104 ceramics); channel B's noise is its wiring.
- [Sensing] T029 (firmer tape, swap still in): centre onset spread halved (A +8 µs, position-B disc +24 µs after the first channel, medians), so mounting caused much of the delay. But A's peaks fell from ~860 to ~310 mV (B/A ~3.0, C/A ~3.4): each remount reshuffles amplitudes by up to 3×, swamping the channel differences. User reports A was taped the same as the others.
- [DSP/technical] First angle scoring of T027/T029 edge taps against exact 0/120/240° was invalid: the user tapped spread around each disc's side, not on the line. The per-disc offset fit and the direction-dependent speeds from that analysis are withdrawn. The centre taps (a fixed spot) still pointed to ~285°, directly away from the position-B disc: a real bias from that disc.
- [Integration] T033 stopped part way into the second circle: `--dist 15 30` runs one full circle per distance (the block header shows the distance). 32 taps saved.
- T025, T026, T030, T031: the user's own scratch runs, not written up.

### Decisions and reasons
- [Integration] Solder once, after the three-piezo + LED system works on the breadboard (from 26 Nov, unchanged). Fix B's noise and resting drift in the soldered layout, not now.
- [Sensing] Mounting is the dominant variable for both amplitude and onset timing. Test mounting with weighted discs rather than a better tape, because in the puck the discs are feet under load (user's decision).
- [Sensing] B and C leads swapped back so that position = channel again.
- [DSP/technical] Direction method: plane-wave TDOA. Each disc hears the tap at t_i = t0 − p_i·s (s = slowness vector, towards the tap, length 1/speed). The lags B−A and C−A give s exactly: angle = atan2(s_y, s_x) needs no wave speed; speed = 1/|s| is a sanity check on the onsets. Valid while the tap is far relative to the 4.33 cm disc radius.
- [Sensing] The measured sweep (protractor-marked spots, angle tags) waits until coupling is sorted; it will double as calibration data.
- [Sensing] Weight test: user tests A alone first (102 g), and will use one known spot 15 cm away as a fixed control rather than marking a circle. Proposed: B and C re-taped firmly as an untouched reference, then 10 pen taps per condition (A_102g, A_tape, optionally A_200g), compared by A/B and A/C peak and early ratios. ~100 g per foot matches a ~300 g puck.

### Results and data
- [Sensing] T024, T027, T028, T029: as above.
- [DSP/technical] T032 sweep40 (three discs, firmer tape, no swap, pen at 15 cm, 5 taps every 40°, spots placed by eye, 45/45 good): estimates follow the tap round the full circle in order (medians 30, 37, 65, 80, 121, 178, 225, 264, 293° for spots 0–320°). In most blocks the five estimates sit within 3–6° of each other (wider at 0°, 160°, 200°). Median |error| 23°, 21/45 within ±20°, 37/45 in the correct disc's sector. Errors mostly clockwise (−15 to −40°), largest near 120° (B's direction). The 200° block had the weakest signals (A, C ~100 mV) and the widest spread (153–205°). Spots unmeasured, so the error includes placement.
- [Sensing] T033 weight_A_sweep (102 g on A; B, C loose and unloaded; 3 taps per spot at 15 cm, then 0° and 40° at 30 cm): A strongest channel at every spot and first on its own side; taps towards A accurate (0° at 15 cm → 8–12°, at 30 cm → 356–1°). B weak everywhere (~100–200 mV). C never first, even at 240° (estimates 3–22°); C's side (200–320°) off by +30 to +140°. Unloaded discs fail to couple. A at 0°/15 cm peaked 747 mV vs 504 mV in T032 with tape (tap force uncontrolled and references changed, so suggestive only).
- Files:
  - Tests: C:\IoT\research\T024_ab_check, T027_abc_check, T028_abc_check (B↔C swap, despite its name), T029_abc_remount, T032_sweep40, T033_weight_A_sweep. Scratch: T025_ab_check, T026_ab_check, T030_abc_remount, T031_sweep40.
  - Code: new C:\IoT\code\analysis\angle.py (plane-wave TDOA; angles.png = top-down polar plot of discs, spots and estimates + error per tap). C:\IoT\code\tap.py: with all three discs, each tap prints its angle, error against an angle= tag and implied speed; the summary adds an angle section; new `--sweep STEP`, `--taps`, `--dist` (one or more distances), `--tool`, `--tags`. Code hashes files-14e51ab40f (T032), files-e38533a183 (T033).
  - No entry.md written this session.

### Open issues / next steps
- [Integration] Weight test: re-tape B and C firmly and leave them; at the 15 cm control spot run A_102g, A_tape and optionally A_200g (10 pen taps each); compare A/B and A/C. Then an equal mass (~100 g) on all three discs and repeat the 15 cm sweep for comparison with T032/T033.
- [DSP/technical] Measured angle sweep with protractor-marked spots once coupling is settled; use it for calibration. Look again at an amplitude-independent onset method.
- [Sensing] Channel gain mismatch (B +13 %, C −25 % vs A): measure and match the 47 kΩ / 10 kΩ / 104 parts before soldering, or calibrate per channel.
- [Sensing] Channel B: 31 kHz noise and rising resting level (1771 mV). Fix at soldering; include the 103 / 221 filter caps in the soldered design.
- [Sensing] Reversed-polarity disc (A and B swing opposite at onset) still to confirm physically.
- [Sensing] Run on battery, laptop off the tap table, handle leads by the insulation and let the board settle.
- [Integration] LED ring wiring and an on/off noise check, then solder the whole board (plug-in disc connectors, socketed MCP6004).
- Configs: T024–T033 all read "setup C?". Define and register the three-disc taped triangle (T027–T032) and the weighted-A setup (T033); confirm which table. C10 was earlier reserved for the filter caps, which are not fitted yet.
- Workbook: entries to write for T024, T027, T028 (record as the B↔C lead swap), T029, T032, T033; still also T018–T023. The weighted-mounting note goes in T024's Decision & next.
- Build log: entries still missing for 13 Nov, 17 Nov (T001–T010), and the 20 Nov and 26 Nov planning chats.
- Optional: save the channel C wiring diagram to C:\IoT\report\ next to gain_stage_wiring.svg for the appendix.

---

## 2026-12-05 – Disc selection → mass coupling → why finger taps can't be timed → P3 found damaged (T034–T048)
Chat: piezo matching / coupling session (title not visible to Claude). No workbook entries written yet for these tests.

### What I worked on
Planned to pick the 3 best-matched of 5 new piezos (capacitance, then pen-drop response against a fixed control disc on C). Discs broke, leaving two (P3, P4), so the session became: a mass-coupling test, a range check for the pen drop, finger taps (which time wrongly), an offline re-analysis of timing methods, a mass sweep on A, a lead swap and a location swap to separate electronics / table position / disc, a foot fix, and finally capacitance + leakage checks that point to P3 being damaged.

### Hardware and configs
- [Sensing] Five Amazon piezo discs, labelled P1–P5 on the leads (not on the disc). Capacitance on the meter: P1 190 nF and drifting (rejected, unstable – likely leak/crack), P2 31.2 nF, P3 27.1 nF, P4 26.5 nF, P5 broke before measuring. P2's ceramic came off during handling; the other breakages were leads pulling off at the joint. Left with P3 and P4.
- [Sensing] Setup used in this session (tagged `--config C9` in tap.py, not yet added to setup_register.json): two discs 7.5 cm apart on a line, each under a 3D-printed leg (foot recess clears the solder joint, contact on the outer disc), loaded by a water bottle standing on its lid. Discs brass side down. P3 on channel A (pin 31, GP26), P4 on channel C (pin 34, GP28), channel B empty. Tap spots on the same line: 10 cm past A (T034, T037, T039), then 24 cm past each disc (T040 on). The spot past P3 is towards the table centre (deeper sound); the spot past P4 is towards the edge (higher pitch).
- [Sensing] Masses (leg + bottle): C fixed at 110 g; A 46 g (leg + empty bottle) → 74 → 110 → 198 → 110 g.
- [Sensing] Channel B empty input swung ~2440 mV (resting 2443 mV) and raised the noise on A (max dev 20–31 mV) and C (39–77 mV); C is sampled straight after B. Shorted B's disc input points with a jumper: B steady (resting 139 mV, slow drift 31 → 56 mV), A back to 10–16 mV, C 23–56 mV. Crosstalk at onset afterwards ~1.5 % (B early 11.6 mV vs A 793 mV, T034 cap 1).
- [Sensing] Op-amp D of the MCP6004 (pins 12–14) is unconnected (the draft report says it is tied off – it isn't). To do: pin 14 → pin 13, pin 12 → VBIAS.
- [Integration] Trigger raised to 60 mV (C's hands-off max deviation reached 56 mV). Pen drops: first a pen from 5 cm and 3 cm, then a lighter pen from ~1 cm through a guide.
- [Integration] tap.py: new `--enter` option (single-tap mode waits for Enter before arming each tap – lets a bouncing pen settle and the setup change at the start of a block; recorded in info.md). Used from T037. A timed `--wait` was added first and replaced.

### Problems and how they were solved
- [Sensing] Disc breakage: strain-relieve leads (tape ~1 cm from the joint), thin stranded wire, small quick joints, never lift by the leads, slide discs off rather than peel. Keep foot contact flat and clear of the solder blob.
- [Sensing] Pen bounces captured as extra taps (T034 cap 2 was counted good): `--enter` + catching the pen. A precursor 3–12 ms before the main hit in some drops (T034 caps 5 and 7, T037 cap 1), probably the pen rubbing the guide; T039 was clean.
- [Sensing] Saturation: pen drops clip at G = 5.7. 5 cm (T034) and 3 cm (T037) reached the rails; the light pen from 1 cm (T039, 10 cm spot) still pinned C at 1285–1312 mV (2 % spread while A varied 23 %), i.e. the op-amp output limit (~2.95 V), which the clip detector (ADC rails only) does not flag. Moving the spot from 10 to 24 cm (T040) did not reduce the peaks. Accepted for timing, because onsets occur before the clipping.
- [Sensing] False triggers on C from the user's hand resting on the table (T040: 10 of 15 captures, C 40–115 mV, A 5–7 mV). Hands off the table while armed.
- [DSP/technical] Pen drops time correctly: A first every time, A leads C by 82–94 µs at 10 cm (T039) and 94–100 µs at 24 cm (T040) → ~750–800 m/s over the 7.5 cm.
- [DSP/technical] Finger taps time wrongly with the current shared-threshold onset (T041 46 g, T042 74 g, T043 110 g, all past A): C first 3/5, 10/10, 10/10; C ahead by up to 176 µs, 86–206 µs, 206–290 µs; expected A first by ~95 µs.
- [DSP/technical] Offline re-analysis (35 captures T039–T043, later T044–T048): finger taps are a slow 2–5 ms table bend (10–90 % rise 1332–4950 µs vs pen 54–186 µs) with almost no high-frequency content (3–15 kHz peak/noise 2.9–37.9 vs pen 696–1645). Methods compared: shared threshold (current), per-channel fraction of own peak (10/20/50 %), envelope onset, cross-correlation (full band, >300 Hz, >1 kHz, >3 kHz). All give A first on pen drops (49–132 µs, tight); all fail on finger taps (scattered, or xcorr pinned at the search limit). No onset-type method recovers ~95 µs from soft taps at 7.5 cm.
- [DSP/technical] First-bump peak timing (2 kHz low-pass, peak in 0.5–3 ms): taps past A (T043, 110 g each) A first 10/10, by 364–640 µs; taps past C (T044) C first 10/10, by 80–398 µs (one peak-picker error, corrected by eye). Asymmetry → real delay ≈ 310 µs plus a bias of ≈ 140 µs towards A. The 310 µs fits slow low-frequency bending waves (rough estimate ~250 m/s at ~200–250 Hz vs ~800 m/s for pen fronts). Trough and later peaks do not flip with the tap side (A first on both sides), so averaging several features was tested and fails.
- [Sensing] More mass on A made it worse (T045, 198 g): taps past A – A has no positive first bump at all; taps past C – A first 10/10 (100–286 µs by peak, 88–214 µs by xcorr), wrong order. A's slow swing stretched (trough → next peak 3.2 ms at 110 g, 5.4 ms at 198 g). Hypothesis: the weighted leg is a mass on a compliant contact and the mass shifts its response in the finger-tap band.
- [Sensing] Lead swap at the board (T046: P4 → channel A, P3 → channel C, discs not moved, 110 g each): P4's large slow bump stayed with P4; the channels differ by ~20–30 % (as on 3 Dec). Electronics are not the main cause.
- [Sensing] Location swap (T047: discs moved with their legs, wiring as T046, P4 now centre side, P3 edge side): P4 kept its positive first bump, P3 stayed negative-first wherever it sat → the shape follows the disc/leg, not the table position. Position changes the overall level (edge-side taps larger on both discs).
- [Sensing] P3's foot was not flat; sanded flat (T048): no change. Inverting P3 does not line it up with P4 (P4 first on both sides by ~0.6–1.1 ms, shape match ~0.5), so not a polarity issue. User confirmed leads not reversed and both discs brass side down. The earlier "reversed polarity" idea is withdrawn: the pen first-swing sign changed with distance for the same disc (P3 up at 10 cm in T039, down at 24 cm in T040).
- [Sensing] P3 diagnosis: capacitance 27.1 → 29.6 nF (+9 %) while P4 26.5 → 26.3 nF; leakage P3 77 MΩ, P4 open ("1"). Together with the response change after the 198 g load: P3 is damaged (likely cracked or partly debonded ceramic). Its bump was already weak in the morning (early peak ~6 % of its peak vs ~15 % for P4). The 77 MΩ leak itself is electrically negligible here (resting shift ~20 mV, input corner ~6 Hz).

### Decisions and reasons
- [Sensing] Retire P3 from direction work. P4 is the reference disc (stable all session).
- [Sensing] Mounting: ≤110 g per disc, flat feet, the same contact on every disc, never overload a mounted disc. Mount so one strain mode dominates (e.g. rim on a ring, centre point load): the slow response is a near-cancellation of opposite strains across the disc and flips with small mounting changes. Applies to the puck feet (stiff, light, repeatable).
- [DSP/technical] Sharp taps: keep onset TDOA. Soft finger taps: first-bump peak order/timing as a coarse direction (three discs → 6 sectors of 60°), plus a sharpness gate (rise < ~500 µs and HF peak/noise > ~100 → onset method; otherwise bump method or "no direction"). The double tap gives two measurements and an agreement check (reduces random error, not bias).
- [Sensing] Disc selection criterion: finger-tap response shape matches P4 (positive first bump, order flips with the tap side), plus baseline capacitance and leakage for every disc. Start each session with a quick health check (5 finger taps at a fixed spot vs a stored reference).
- [Sensing] Sourcing: buy a batch of branded discs (e.g. Murata 7BB series) from RS/Farnell; optionally 1–2 TE CM-01B contact microphones (~€61 each, 8 Hz–2.2 kHz, needs ≥ 4 V) to compare; MEMS accelerometers (ADXL1002) as a longer-term option.

### Results and data
- Tests (C:\IoT\research\T###_name; config tag C9, discs AC, trigger 60 mV): T034 range_check (5 cm pen), T037 range_check (3 cm), T039 range_check (light pen 1 cm, 10 cm spot), T040 range_check (light pen, 24 cm – tag wrongly says 30 cm), T041 range_check (finger, 46 g, 24 cm – tags wrongly say light_pen/30 cm), T042 finger_mass (74 g), T043 finger_mass (110 g, past A), T044 finger_side_C, T045 finger_mass_both (198 g, both sides), T046 lead_swap_finger, T047 location_swap_finger, T048 foot_fixed_finger. T035, T036, T038: false starts, abandoned.
- Re-analysis scripts and figures were made in the chat sandbox and shown in chat, not saved to disk (look.png, T043_peaks.png, T044_peaks.png, T045_peaks.png, A_only_pastA.png, lead_swap.png, location_swap.png – coloured by position, foot_fix.png, P3_vs_P4_consistent.png).

### Open issues / next steps
- [Sensing] **Next session: tie off op-amp D** (pin 14 → pin 13, pin 12 → VBIAS) – user asked to be reminded.
- [Sensing] Tonight: solder new leads/discs; baseline capacitance + leakage; mount identically at 110 g; finger-tap shape test against P4 at both 24 cm spots; keep the discs that match.
- [DSP/technical] With a matched pair, repeat the both-sides finger test: does the ~140 µs bias shrink? Then three discs, then a `--double` test at the same spots (tap 1 / tap 2 agreement).
- [DSP/technical] Implement the sharpness gate (common.py / angle.py, old tests unaffected) and a more robust bump-peak picker (search near the other disc's peak, require prominence).
- [Integration] Register C9 in setup_register.json; correct the T040/T041 tags; mark T035/T036/T038 abandoned.
- Workbook: entries to write for T034–T048.
- Optional: save the re-analysis scripts and figures to C:\IoT\research\ for the report.

---

## 2026-12-05/06 (late night) – Disc health screen, disc matching against P4, reference swap and load swap (T049–T055)
Chat: piezo re-measurement / disc matching session (title not visible to Claude). No workbook entries written yet for T049–T055 (waiting for "done T049–T055").

### What I worked on
Wired more piezos and re-measured the existing ones, then ran a disc-matching test: P4 fixed on C as the reference, each candidate in turn on A, same protocol for every disc. Rejected two leaky discs, then swapped the reference (P6 on C, P4 on A) and the two load objects to find out whether the finger-tap timing bias belongs to the disc, the position, the channel or the mounting.

### Hardware and configs
- [Sensing] Meter readings, 5 Dec ~23:40 (capacitance / resistance): P1 25.2 nF / 1 MΩ; P3 26.5 nF / open; P4 25.3 nF / open; P5 42.1 nF / 7 MΩ; P6 35.3 nF / 19.3 MΩ; P7 32.3 nF / 140 MΩ and rising. P5–P7 are newly soldered (the P5 label now belongs to a new disc; the earlier P5 broke). Old P2 retired (damaged); **P7 relabelled P2b** (written as P2b in tags so it is not confused with the old P2 in T035–T048). All readings ~1–1.5 nF lower than in the afternoon (temperature/meter offset).
- [Sensing] Op-amp D tied off: pin 14 → pin 13 (unity-gain buffer), pin 12 → VBIAS (recommended; GND also acceptable – confirm which was used).
- [Sensing] Disc-match setup (still tagged `--config C9`): P4 on C (pin 34, GP28) untouched all session; candidate discs swapped on A (pin 31, GP26) in the same foot outline; 110 g per disc (leg + load object); channel B empty. Load objects: **glass mixed-herbs jar on A, water bottle on C** for T049–T054; swapped in T055 (tagged load_A / load_C).
- [Sensing] Protocol per disc (one test each, `--enter`, trigger 60 mV, discs AC): 5 pen drops 24 cm past A → 5 finger taps 24 cm past A → 5 pen drops 24 cm past C → 5 finger taps 24 cm past C (24 cm measured outward from the disc on the A–C line, as in T043/T044). Pen drop 5 cm in T049; **2 cm from T050 on**, because C clipped at 5 cm (1544–1693 mV).
- [Sensing] In-circuit leak screen before each disc: `check_pico.py --diag --secs 5`, read `base_counts` (counts × 0.806 = mV). Healthy: ~2040–2055 counts (~1645–1656 mV) with steady ~10–15 mV max deviation.
- [Sensing] Channel B (empty): resting level wandered (763 → 407–528 counts), crosstalk peaks 60–100 mV in T051–T055; after the T054 swap B rests at 14 counts (input pulled to ground – something moved on B's row). Doesn't affect A/C.

### Problems and how they were solved
- [Sensing] Meter resistance on piezos: readings above ~20 MΩ are not reliable (the meter's test current is tiny; charge from handling, warmth or fresh soldering shifts them), which is why P3 read 77 MΩ in the afternoon and open tonight. Readings below ~20 MΩ were real: the in-circuit diag confirmed P1, P5 and P6 at roughly the leak the meter showed. **Correction to the 5 Dec entry:** P3's 77 MΩ was within meter noise; tonight it reads open and 26.5 nF (back to baseline), so the evidence for P3 being damaged now rests only on its finger-tap response.
- [Sensing] P1 rejected: diag base 242 counts (~195 mV, ≈130 kΩ leak to ground), spikes of 200–411 mV in quiet windows (crackling). T050 is a 3-tap partial run, abandoned. Consistent with the afternoon's 190 nF drifting reading.
- [Sensing] P5 rejected: diag base 1694 counts (~1365 mV, ≈5 MΩ leak), noise creeping 15 → 29 mV; during T052 A self-triggered (pen block past C: C peaked ~10 mV, so those captures were not taps). Only T052's first pen block is real.
- [Sensing] P6 has a small leak: base 1959 counts (~1579 mV, ≈20 MΩ) on A; 1918 counts (~1546 mV, ≈15 MΩ) on C half an hour later, noise 15 → 22 mV. Re-check after resting.
- [Sensing] Clipping on C (5 cm pen, and hard finger taps past C) → 2 cm pen drops and lighter finger taps past C.

### Results and data (C:\IoT\research\T###_name)
- [DSP/technical] T049 disc_match_P3 (5 cm drop, C clipped): pen taps correct side; finger taps past A C-first by onset 5/5 (as in T043 this morning). P3/P4 first-bump (`early_mV`) ratio, taps past A: 0.30 (T043 0.19, after 198 g T045 0.13); past C 0.08.
- [DSP/technical] T051 disc_match_P2b: healthy (base 2044). Pen 10/10 correct. Finger past A: P2b/P4 early ratio 1.17, peak ratio 1.66; onset C first 4/5 (lags −22 to +236 µs). Past C ratio 0.085 – same as P3, so the far-side ratio reflects geometry/window, not the disc.
- [DSP/technical] T053 disc_match_P6: all 20 taps first on the correct side, including finger taps (onset lag A−C: past A −40 to −88 µs, past C +650 to +824 µs). P6 finger peaks only 0.2–0.3× P4. Apparent built-in lead of P4 vs the disc on A (mean of the two sides, finger): P3 ~900, P2b ~570, P6 ~345 µs.
- [DSP/technical] T054 ref_swap_P4 (P4 on A, P6 on C): prediction from a fixed per-disc bias (past A ≈ −750 µs, past C ≈ +65 µs) **failed**: past A −604 µs, past C −502 µs (A first 5/5 on both sides). P4 on A clipped (~1650 mV) on taps past C but read ~800 mV on taps next to it → it mostly senses whole-table bending, not the direct wave. Pen timing unchanged by the swap: −58 / +44 µs (T053: −64 / +62 µs).
- [DSP/technical] T055 load_swap (bottle on A, jar on C, discs as T054): finger P6/P4 peak ratio 0.46 → 1.18 (past A) and 0.66 → 1.09 (past C) – the disc under the jar gains ~2×. Finger timing past C −502 → −58 µs median but scattered (−676 to +86 µs, 1/5 correct); past A −862 µs. Pen −46 / +44 µs (unchanged).
- [Sensing] Same-disc repeat (P3 on A, finger past A): T043 250 mV (0.53× P4) vs T049 505 mV (1.17× P4) → ~2× between placements (confounded by the 198 g event and P4 being moved).

### Decisions and reasons
- [Sensing] Finger-tap onset bias is not a fixed property of the disc, the channel or the table position: it follows signal size, which the mounting (disc + foot + load object) sets. Channel ruled out because channel A gave both the weakest (P6 ~100 mV) and strongest (P4 ~800–1650 mV) readings while channel C gave both discs similar levels. So: no per-channel time-offset calibration, and no hunting for discs with matched onset timing.
- [Sensing] Choose discs on health (no leak, clean diag, similar capacitance), not tap timing. **Trio for next session: P4, P2b, P3** (diag P3 first); **P6 spare** (timing advantage looked placement-driven, its leak is a disc fault and grew ~20 → ~15 MΩ). P1, P5 rejected.
- [Sensing] Loads: two identical, rigid, flat-based weights, no liquids. Every test since T034 used mismatched loads (bottle vs jar).
- [DSP/technical] Pen/sharp taps: onset TDOA is disc-independent (±~60 µs symmetric across both swaps). Finger taps: move off onset to first-bump peak timing or cross-correlation of the low-frequency part (consistent with the 5 Dec finding).
- [Sensing] Solder a few spares to replace P1/P5: iron ~300 °C, < 2 s per joint, brass near the rim, quick dab on the silver, IPA clean, rest 30 min before measuring, strain relief. Screen: meter (steady < 20 MΩ = reject) → diag base counts → tap test.

### Open issues / next steps
- Workbook: on "done T049–T055" write the entries, including an offline first-bump peak and cross-correlation timing analysis of T049–T055 raw data. Record T050 (P1) and T052 (P5) as rejects with the diag outputs; note T049 used a 5 cm drop and that T054 is the reference swap (the planned P3 repeat was not run).
- [Sensing] Reseat test: P2b on A, identical rigid loads, 3 placements × 5 finger taps past A; within ~20–30 % → mounting under control and disc comparisons become meaningful; several × → fix the mount (rigid foot, fixed clamp force, or discs fixed in the puck shell) first.
- [Sensing] Diag P3; re-diag P6 after resting. Check channel B's breadboard row (base 14 counts).
- [Integration] Register C9 and a new config for identical rigid loads in setup_register.json (C10 was earlier reserved for the filter caps – use the next free ID if needed).
- [Sensing] Solder and screen a new batch of discs.
- Report: draft_report.md still gives the deadline as 4pm 10 Dec 2026 with ~0.4 of 6 pages of main text – confirm the deadline.

---

## 2026-12-06 – Three discs on legs, faulty op-amp, 10 cm triangle sweeps, learned direction model (T056–T065)
Chat: three-disc triangle / angle testing session (title not visible to Claude). No workbook entries written yet for T056–T065 (waiting for "done").

### What I worked on
Put three discs (P2b, P4, P3) under the 3D-printed legs in a 10 cm equilateral triangle on a paper template, fixed a faulty MCP6004, then measured direction accuracy: pen drops (single tap), then hand double taps with a pen, fingertip and knuckle. Rules-based timing was limited by the table, so I trained a small classifier on several timing and amplitude features, tested it on fresh runs and on spots it had not been trained on.

### Hardware and configs
- [Sensing] Config **C11** registered in setup_register.json (C9, the two-disc leg setup of 5–6 Dec, is still unregistered). P2b on A (pin 31, GP26), P4 on B (pin 32, GP27), P3 on C (pin 34, GP28). Same load on all three legs (type and mass not recorded – record next time).
- [Sensing] P3 and P4 leads came off while fitting the legs and were resoldered. Meter: P3 26.5 → 26.4 nF, P4 25.3 → 25.4 nF, both open; P2b 32.3 → 30.4 nF (−6 %), ~190 MΩ and unsteady (above the meter's ~20 MΩ limit). Watch P2b.
- [Sensing] Geometry: triangle side widened from 7.5 to **10 cm** (disc centres 5.77 cm from the centre) for larger lags. 0° towards A, anticlockwise from above (B 120°, C 240°). Spots 12 cm from the centre, every 30° (ruler + protractor, no compass). Paper template taped down, holes cut for the legs (tag paper=holes). Table grain runs parallel to the A–C line (30°/210° axis).
- [Integration] Code: `analysis/angle.py` – block tag `side=10` sets the triangle side (default 7.5, old tests unchanged; only the speed check depends on it); bad-onset gate (onsets spread > 1.5 ms are skipped); new `make_double()` scores tap 1, tap 2 and the combined (circular-mean) angle of double taps plus tap 1/tap 2 disagreement. `tap.py` – `--sweep` also works with `--double`; live angle per tap in double mode.
- [DSP/technical] New `analysis/tap_model.py` – learned direction model (features + random forest + evaluation). Run from C:\IoT\code, e.g. `py -m analysis.tap_model --train T062 T063 --test T065 --skip T062:1-3`. Needs `py -m pip install scikit-learn` on the laptop (scipy optional). Reproduces the results below.

### Problems and how they were solved
- [Sensing] Channel B stuck: diag base 3500 counts (2.82 V), max deviation 91–156 mV and climbing; later 14 counts, then 4095. Checks: pin 5 (+IN) 1.46–1.64 V (correct – 1.63 V × 10/11 because the meter's 10 MΩ loads the 1 MΩ bias), 47 kΩ pin 7–6 measured 45.7 kΩ, 104 cap good (climbs to OL), but pin 6 = pin 7 = 3.2 V with pin 5 at 1.64 V – the output was high while +IN < −IN. A loose 1 kΩ (pin 7 → Pico pin 32 row) was also found and reseated. **Fix: replaced the MCP6004** (old chip's amp B faulty; keep it out of the parts box). Diag after: resting 2059 / 2066 / 2064 counts, max deviation 11–12 / 10–11 / 10 mV. B's raw noise fell from 10.4 (T055) to 2.3 mV rms, so the ~31 kHz noise on B since T015 was probably this amp.
- [Sensing] T056 (channel check, pen drops 2 cm, ~3 cm outside each disc): wiring confirmed (near disc largest early amplitude 15/15), but beside B, C tied with B. The paper near B was loose; taped down → T057 B first 5/5, estimates 125–133° (true 120°).
- [Integration] Double-tap mode sometimes records a "tap 2" exactly ~101 ms after tap 1 (ringing just past the 100 ms min gap): all of T063's 180° block and T065's 165°/195° blocks. Consider raising `--min-gap` to ~130 ms.
- [Integration] T064 labelling error: tagged 15/75/135/195/255/315° but tapped at 15/45/75/105/135/165°. Tags in events.csv corrected, note added to info.md, raw .npz untouched; T064's printed summary is invalid. T062 events 1–3 (the whole 0° block) excluded – hand hit the cable. As a result the T062-trained model never saw 0°, which explains T063 0° → 330° on 6/6.

### Results and data (tests in C:\IoT\research\T###_name, config C11)
- [DSP/technical] **T058 tri_sweep30** – pen drops (2 cm), 12 spots × 5, plain TDOA: median |err| 22°, 28/60 within ±20° (**fails** pre-set criteria: median ≤ 15°, ≥ 80 % within ±20°); first disc right 58/60. Errors repeatable per spot (5 taps within a few degrees), e.g. 0° → 330–337°, 300° → 224–259°; spots 210–300° bunch at ~250–262°. Offline (sandbox, not saved): other onset pickers (lower shared thresholds, own-peak 10/20 %, AIC) no better (22–33°); fit v ≈ 920 m/s, per-disc offsets ≈ 0 to −37 µs, timing residual ~35 µs rms, not distance-dependent; curved-wavefront error only ~5–6° (on-axis spots exact). Direction-dependent speed: fast axis fitted at 25° (≈ grain at 30°), ~20 % faster (1050 vs 860 m/s) but rms only 35.1 → 34.5 µs – grain is real but minor. Calibration from per-spot medians (leave-one-out): median 8° but cannot separate bunched spots.
- [DSP/technical] **T059 tri_double30** – hand pen double taps, 12 spots × 3: combined median 19°, 18/36 within ±20° (fail); within ±30° 78 %, ±45° 97 % (35/36). Tap 1/tap 2 disagree by a median 4°, so combining adds little. Per-spot errors match T058: same sign at 12/12 spots, r = 0.89 → error fixed by the table/layout, not the tap. T058 calibration → T059: median 15°; nearest-spot lag fingerprint 49 % exact, 83 % within ±30°.
- [DSP/technical] **T060 tri_finger30** – fingertip double taps: plain timing fails (median 84°; most taps unscored). Waveforms (C:\IoT\research\T060_tri_finger30\finger_waveforms_by_spot.png): B (P4) gives the same large bump at every spot (median 771 mV vs A 167, C 233 mV). Single methods, within ±30°: first-bump peak 19 %, xcorr 14 %, AIC 43 %, loudest disc 25 %, sensitivity-normalised loudest disc 54 %, normalised amplitude vector 56 %. AIC nearest-disc-first 40/54 (74 %) vs 22/25 on 5 Dec (two discs, on-line taps – an easier question).
- [DSP/technical] **Learned model** (`tap_model.py`): 11 features per tap – AIC, first-bump-peak and 20 %-crossing lags (B−A, C−A), log amplitude ratios B/A and C/A, first-bump sign A/B/C – on a 2 kHz low-passed signal; random forest (300 trees). Smooth angle = probability-weighted circular mean of the class angles. Most important features: log amp B/A (~0.2), then the B−A lags.
- [DSP/technical] Finger, fresh run (**T060 → T061**): 77 % exact spot, **86 % within ±30°** (pass, target ≥ 80 % set before T061); reverse 82 %; logistic regression 87 %, kNN 85 %. Misses: 180° → 60° (4/6), 90° → 150° (3/6), a few 180° front/back flips. Combining both taps did not help (83 %).
- [DSP/technical] **T062 tri_knuckle30** – knuckle double taps: plain timing 39 % within ±30° (pen 75 %, finger 0 %); spots 270–330° read ~150–180°. Finger-trained model on knuckle taps: 52 % → models do not carry over between tap styles; training on finger + knuckle handles both (97 % LOEO).
- [DSP/technical] Knuckle, fresh run (**T062 → T063**): per tap 94 % within ±30° (smooth angle median 8°), **per double tap 100 % (36/36)**, 86 % exact; reverse 98 %. Here combining the two taps helps (74 → 86 % exact).
- [DSP/technical] Untrained in-between spots (**T062 + T063 → T065**, 15°…345°): neighbouring trained spot **96 % per tap (66/69), 100 % per double tap (36/36)**; smooth angle median **12° per tap, 10° per double tap**, 96 / 100 % within ±30° (pass, target ≥ 80 %). T064 (corrected labels, 15–165°): 75 % per tap, 83 % per double tap, median 13°. Weakest region 0–15° (15° → ~345° in T064).

### Decisions and reasons
- [DSP/technical] Sharp taps: plane-wave TDOA gives a smooth direction but this table limits it to ~75 % within ±30° (4 sectors reliable, 97 %). Soft/knuckle taps: use the learned model; it reaches ~10° median on this table, including between trained spots. On the report: frame it as a per-table learned calibration, rules-based (≤ 56 % for finger) vs learned (86–100 %), with held-out runs and held-out spots.
- [DSP/technical] Pre-register pass criteria before each test and evaluate on fresh runs / unseen spots, never only on the training session.
- [Integration] Next plan (user): rig the LED and check it adds no noise; then set up the test on different tables and tap positions and build a large dataset to train a general model. Evaluate by holding out whole tables (train on some tables, test on an unseen one); expect a general model to trail a per-table one – a short "tap at each seat" calibration may still be needed.

### Open issues / next steps
- [Integration] LED ring wiring + on/off noise check (diag LED off vs on, then 3 spots × 5 vs T058/T065).
- [DSP/technical] Not yet tested: distance (30–50 cm, real seats), other tables, other people, moving/remounting the puck, taps spread around a seat area. Record the leg loads.
- [DSP/technical] Raise the double-tap min gap (~130 ms) to stop ringing being taken as tap 2.
- [Sensing] Check the 0–15° marks with the protractor (weakest region in T063–T065).
- [Sensing] P4 dominates finger taps (3–4× the others at the same load) – consider a fresh disc for B when the new batch arrives.
- Workbook: entries to write for T056–T065 (and still T018–T055). Register C9.
- Report: deadline confirmed as **16 Dec 2026** (time of day to check; the draft's earlier "4pm 10 Dec" was wrong and has been corrected). Main text still ~0.4 of 6 pages.

---

## 2026-12-06 (evening) – LED ring wired and noise-checked, ring calibrated, first live product loop (T066–T069)
Chat: LED ring wiring / noise check / live product loop session (title not visible to Claude). Workbook entry written for T067; T069's entry waits for "done T069". T066 and T068 are false starts (no entries).

### What I worked on
Wired the 24-LED ring to the Pico on a separate breadboard, added LED control to the capture firmware and checked whether the ring adds noise to discs A, B and C (T067) – **main result: it doesn't, as long as the arc is held still**. Then calibrated which LED points at 0°, and ran the whole product loop live for the first time: double tap → learned model → LED arc glides to the estimate (T069). Ended by planning the next stage: build the actual puck, collect a large varied dataset, and make the model robust to replacement piezos.

### Hardware and configs
- [Integration] LED parts (from the 20 Nov "Piezo sampling rate" and 4 Dec "LED ring piezo wiring" chats): **WS2812B Ring24 (RGB, The Pi Hut)**, 1N4001, 100 µF 50 V electrolytic, 510 Ω. Wiring on a **separate breadboard**: Pico **pin 40 (VBUS)** → + rail → **1N4001** (band towards the ring) → ring VCC (~4.3 V; lowers the WS2812's logic-high threshold so the Pico's 3.3 V data works without the out-of-stock 74AHCT125); **100 µF** across the ring supply (stripe to GND); ring GND on its **own wire to Pico pin 18** – not pin 38 as in the 4 Dec diagram, because pin 38 already carries the piezo board's GND (pin 33 AGND untouched); **GP15 (pin 20) → 510 Ω at the ring end → DIN**; DOUT unused. No jumpers between the LED rails and the piezo rails (grounds meet only inside the Pico).
- [Integration] First light: `C:\IoT\code\pico\led_test.py` (one LED, R/G/B on all 24, chase, warm arc; brightness capped at 25/255). Worked first time. Run with `py -m mpremote run led_test.py` (mpremote's Scripts folder is not on PATH).
- [Integration] Config **C12** = C11 + LED ring, registered in setup_register.json.
- [IoT] **Ring direction calibration** (`C:\IoT\code\led_calibrate.py`, one button per LED): **LED 16 points at 0° (disc A), LED 8 at 120° (B), LED 0 at 240° (C)**; numbering runs clockwise from above. Firmware constants `LED0_DEG = 240`, `LED_DIR = -1`. Ring must not be rotated without recalibrating.
- [Integration] Firmware (capture code of cap-1.4 unchanged throughout; cap-1.4 backed up in `C:\IoT\code\_backup_cap-1.4\`):
  - **cap-1.5**: `LED OFF | ARC <deg> <bright> | FULL <bright> | SWEEP <a> <b> <leg_ms> <bright>` and raw untriggered `SNAP` (whole 60 ms ring). Arc = warm (255, 100, 0) × bright/255, firmware cap 80/255, 5 lit LEDs (linear fall-off over 3 LEDs), drawn by a viper function straight into the NeoPixel buffer so animating allocates nothing (DIAG/SNAP run with gc disabled). DIAG advances an active SWEEP (50 frames/s) and reports `led_frames`.
  - **cap-1.6**: `LED ONE <i> <bright>` (calibration).
  - **cap-1.7**: `LED GLIDE <deg> <ms> <bright>` – product glide from the current arc to a new direction, eased, 50 frames/s, blocking, sent **between events only**.
  - **cap-1.7a**: double-tap buffers made once at full size when `capture.run()` starts (2 × 30 000 B snapshots, envelope 6 × 1030 uint16). Heap free at start 73 KB (was 143 KB) – reserved, not lost.
- [Integration] `picolink.py`: `led()`, `snap()`; **firmware now uploaded as a compiled `capture.mpy`** – `upload_firmware()` runs mpy-cross (`-march=armv6m`; mpy-cross 1.29.0 matches MicroPython v1.29.0; .mpy 15 KB vs 45 KB source), removes `:capture.py` from the Pico (.py is found before .mpy) and copies the .mpy; falls back to uploading the .py if mpy-cross is missing. Installed with `py -m pip install mpy-cross`. Applies to tap.py too.
- [Integration] New scripts in `C:\IoT\code\`: `led_noise.py` (T066/T067), `led_calibrate.py`, `live.py` (live product loop; trains `tap_model` at start-up; writes events.csv + live.csv; `--train`, `--thr`, `--tags`, `--glide`, `--bright`, `--n`).

### Problems and how they were solved
- [Integration] `mpremote` not recognised in PowerShell → use `py -m mpremote …` (as WORKFLOW.md §5 says).
- [Integration] **T066 false start**: led_noise.py crashed parsing the DIAG column-header line (it contains "|" like the data rows) → parser skips non-numeric rows; re-run as T067. Second crash at the plotting step: snapshots come back 9999 or 10000 samples per disc (ring start alignment) → trimmed to 9999 before the spectrum.
- [Integration] **T068 false start – MemoryError**: DARM failed allocating 11 040 B – the envelope array was built from a temporary Python list (`[0] * 2760`), and no 11 KB block was free although 143 KB was free in total. Pre-allocating the buffers at start-up (cap-1.7a) then failed at the second 30 000 B snapshot. **Root cause: the Pico compiled the 45 KB source itself on every start, leaving compiled code scattered through the heap** (the LED code added ~10 KB and tipped it over). **Fix: compile to .mpy on the laptop** (above). T069 then ran without problems.
- [DSP/technical] T069 tags are wrong: the user **did finger taps, not knuckle**, and tapped at various distances (some > 30 cm), not 12 cm. To correct in the T069 entry. live.py also wrote "0 double taps" for the training set in T069's info.md (variable reused) – line corrected to 105 with a note, bug fixed.

### Results and data (tests in C:\IoT\research\T###_name, config C12)
- [Perf/Scal/Sec] **T067 led_noise** (hands off; off → arc → full → glide → arc → off; 10 s DIAG + 5 raw 60 ms snapshots per step; brightness 60/255). DIAG 250 ms max-deviation median A / B / C: off 11 / 12 / 10 mV, **arc 10 / 12 / 9**, full (all 24 LEDs) 10 / 12 / 9, glide 19 / 14 / 12. Trigger signal (fast rise, 3 samples in a row) peak: off 5.3 / 5.9 / 4.4, arc 6.6 / 5.9 / 4.4, full 4.6 / 4.9 / 3.0, glide 6.8 / 6.1 / 3.9 mV (trigger 40 mV). **Arc vs off: −1 / 0 / −1 mV → PASS** (pre-set: rise < 2 mV, nothing ≥ 20 mV). No LED PWM line in the spectrum; the ~35–40 kHz hump is present with the ring dark too. Glide: 1–2-sample spikes (6–12 µs) up to ~23 mV on A (B 13–15, C 10–15 mV) every 20 ms = every frame write (~0.7 ms for 24 LEDs); ignored by the 3-in-a-row trigger; A's resting level drifts ≤ ~1.5 mV as the arc moves. See workbook T067.
- [DSP/technical] **T069 live_knuckle** (live loop; model = tap_model random forest on T062 + T063 + T065, skip T062:1–3: 206 taps / 105 double taps, 24 spots every 15°; trigger 40 mV; glide 400 ms): **12/30 judged right (40 %)** vs ≥ 80 % proposed beforehand – **fail**. Actual taps: finger, free distances (see above). 11/30 estimates fell at 150–180° (7 of them wrong). Confidence (max class probability) median 0.36 right vs 0.20 wrong; keeping only ≥ 0.30 → 7/10 right but 20/30 taps ignored. 30/32 double taps detected; Pico lag max 11–14 ms. Timing (median): model 21 ms, glide 401 ms, capture received → arc arrived 477 ms; the capture is sent after the 450 ms envelope, so tap 1 → arc in place ≈ 0.9 s (estimate, not measured end to end). No true tap positions recorded, so error vs distance is not measurable from T069.
- [Sensing] Live features from `live.py` identical to `tap_model.load_test` (checked on T063: 72 × 11 features match); leave-one-event-out on T063 with the live prediction path: median 4°, 36/36 within ±30°.

### Decisions and reasons
- [Integration] **LED ring confirmed OK for the puck**: a held arc (even all 24 LEDs) adds no measurable noise (T067). Keep the arc lit while armed and during captures; **glide only between events** (after the capture is sent, before re-arming). Gliding while armed would first need the frame-write spikes dealt with.
- [Integration] Firmware is uploaded as compiled .mpy from now on (heap fragmentation, T068).
- [DSP/technical] The 100 % offline result (T063/T065) did not carry over to free tapping live (T069: 40 %): the offline tests used the same spots, distance and tap type as training. Report point: offline accuracy on the training conditions overstates product performance.
- [Integration] (user) **Next: build the actual puck** – full CAD frame with 3 legs, housing the breadboard and the LED ring – then **a better model trained on lots of data**: different surfaces, tap types and positions. (user) **The model should be robust to new piezos.**
- [Sensing] Suggestions recorded for the puck and the model (not yet decided): strain relief at each disc, plug-in (keyed, polarity-marked) disc connectors, disc-and-foot cartridges, equal load per leg, LED wiring away from the disc leads; frame may couple the legs mechanically (soft-mount legs? test first). Robustness to a new disc: gain-independent features (own-peak crossings/peaks already are; amplitude ratios are the weak point), automatic per-disc gain/polarity/timing calibration from a few taps on the puck top (doubles as a health check) plus a running-median gain estimate, training augmentation (±6 dB per disc, ±40 µs), real disc swaps in the dataset; test = baseline → swap a cartridge → re-test with/without calibration.

### Open issues / next steps
- [Integration] Puck CAD (user, next).
- [DSP/technical] Data collection plan (proposed, not agreed): collection script picks spots in random order and lights the LED towards the next spot (avoids T064-type labelling errors); per surface 24 angles × 12/20/30/40 cm × finger + knuckle × 2 ≈ 384 double taps ≈ 30 min; ~4 surfaces ≈ 1 500 double taps. Before collecting: collect on the final puck hardware, one trigger for all tap types (30 mV), raise min gap to ~130 ms (ringing as tap 2), record leg loads and remounts. Model: continuous angle (+ distance), more surface-independent features, compare RF / gradient boosting / kNN, keep a "not confident → don't move the LED" rule. Evaluation: leave-one-surface-out, leave-one-session-out, per tap type and distance, live run on an unseen table; pre-register criteria.
- [DSP/technical] Optional: distance test with the current model at marked spots (12–40 cm, error measured, not judged); offline simulation of a new disc (scale one channel ×0.5 / ×2, flip polarity on T063/T065) – offered, not run.
- [Perf/Scal/Sec] DIAG runs at 125 MHz, DARM at 200 MHz – T067 noise was measured at 125 MHz.
- Workbook: entry for T069 on "done T069". Answers in T069 are user judgements ("hard to know if it got exactly the right direction").

---

## 2026-12-07 – Why the live model failed, disc matching, remount and turn tests (T070–T076)
Chat: ideation on next steps → remount / spin tests (title not visible to Claude). Workbook entries written for T071–T076 (T072 and T074 abandoned starts). Configs C13 and C14 registered. New script `C:\IoT\code\analysis\mount_checks.py` reproduces every number below and makes `T076_spin90_knuckle\mount_checks.png`.

### What I worked on
Started as an ideation session: a 4th piezo, why the "95 %" knuckle model felt much worse live with the LED, and the rig I'm CADing. Disc-matching data (T046–T054) and the triangle tests were re-read. Then tested whether the learned model survives moving the setup: put the setup back on the table (T071), two more training runs on that mount (T073, T075 with mixed force), then turned the setup and template 90° (T076) and scored yesterday's, today's and a combined model. **Main result: the model is tied to one mount; moving or turning the setup breaks it, extra mounts in training did not help, but a ~12-tap calibration recovers ~85 %.**

### Problems and how they were solved
- [DSP/technical] The ~95 % from 6 Dec (94 % per tap, 100 % per double tap within ±30°) was offline: same session, same mount, marked spots. **T070** (6 Dec, live knuckle repeat, C12, after T069) also scored 12/30 (40 %) judged; the user says it felt ~60 % at 12 cm, but many taps were at random places, so T070 is not a fair test and was not replayed. No ground truth in live.csv: `spot_deg` there is the model's top class, not the tap position.
- [Sensing] "A never fires first": with finger/knuckle taps on C11, disc A was first in ~2 of ~200 taps (T060–T065), while with pen taps (T059) A was first at every tap at 330°, 0° and 30°. Not the LED (starts at T060, before the ring; T069 with ring: 0; T067 showed no noise). Disc-match tests explain it: on finger taps P4 reached first even 24 cm beyond the other disc (T046 10/10, T054 5/5 against P6); vs P4 on their own side: P3 0/5 (T049), P2b 1/5 (T051), P5 3/5 (T052, one block looks faulty: P4 peak only 10 mV), P6 5/5 (T053). Lead swap T046: it follows the disc, not the channel. Mounting matters as much: flattening C's foot (T047 → T048) flipped edge-side taps from C first 8/10 to A first 10/10.
- [Sensing] After the move (T071), P4 no longer dominated and A was first again in its sector → P4's dominance is at least partly mounting.
- [Integration] T072 and T074: user mistakes, restarted as T073 and T075 (kept, IDs not reused).

### Results and data (C:\IoT\research\T###_name; all knuckle double taps, 12 spots every 30° at 12 cm, 3 per spot, trigger 40 mV, paper template)
- [DSP/technical] **T071** (C13, moved and put back): yesterday's model (T062+T063+T065) **31 %** within ±30°, median **52°** (pre-set: robust ≥ 90 %, fragile < 70 % → **fragile**). Trained on T071 itself (leave-one-out): 94 %, 11°. Median peak A/B/C 239/931/337 mV (T063) → 310/416/158 mV. 29/36 double taps detected.
- [DSP/technical] **T073** (same mount, ~10 min later, lighter taps): T071-only model 33 % (37°); yesterday's 42 % (36°); T071+T073 pooled leave-one-out 81 % (11°). Peaks 166/458/107 mV; log B/A loudness shifted 9× its within-run spread without the setup moving.
- [DSP/technical] **T075** (same mount, light/medium/firm at each spot): today's T071+T073 **72 %** (18°); yesterday's 33 % (36°); combined 67 % (21°).
- [DSP/technical] **T076** (C14, setup + template turned 90°): today's (T071+T073+T075) 44 % (45°), yesterday's (T062+T063) 47 % (34°), **combined 47 % (31°)** → below the pre-set 50 % → **calibration needed**. Plane-wave timing with no model: median 28°, right sector 29/36. Trained on T076 itself: 97 % (15°).
- [DSP/technical] Why: features trained on all five earlier runs, tested on T076 – timing only 50 % (31°), **loudness only 3 % (87°)**. Feature shift earlier runs → T076 (in within-run spreads): log amp B/A 20.4, C/A 3.3, 20 % lags 2.0–3.7, AIC/peak lags 0.3–0.9. Per-run loudness offset correction (no labels): loudness only 39 %, full model 39 % (not fixed).
- [Perf/Scal/Sec] **Calibration simulation on T076** (1 double tap per spot, test on the rest, mean of 3): 12 spots 88 % (16°), + older runs 82 %; 6 spots 64 % / 71 %; 4 spots 51 % / 59 %; 3 spots 54 % / 66 %. Older data helps only when the calibration is very short.
- [Sensing] Disc diagnostics (median per run, T062→T076): pre-trigger noise 2.1–3.0 mV rms throughout (no wiring fault); share of tap peak A/B/C 13/61/21 % (T062) → 37/44/19 (T071) → 22/63/14 (T073) → 41/26/32 % (T076); **B peak 99 mV in T076** (400–935 mV before). C's resting level 1616–1643 mV today vs 1665 mV on 6 Dec (small leak on channel C?).

### Decisions and reasons
- [Sensing] **No 4th piezo**: more information per tap is not the limit; it would add a channel (on a standard Pico the 4th ADC input GP29/ADC3 is believed to be wired to the VSYS sense – external ADC needed; 4 channels → 125 kS/s each), make T060–T065 unusable and add another thing to drift.
- [Sensing] P4 is the outlier on soft taps; user picked **P6 to replace it (not P5, which acted up)** – but after T071 **hold the swap until the discs are in the rig** and decide with a centre-tap acceptance test (equidistant taps: each disc first ~⅓ of the time, similar early levels). Check P6's lower finger-tap peaks (~100–230 mV).
- [Sensing] The main cause of the changing responses is **disc seating/contact** (discs change independently, even without moving; noise floor unchanged), with table position possibly adding; tap force shifts the ratios too.
- [Integration] (user) **The current setup has too many uncertainties to train a general model → next step is the CAD rig.** Rig must: give every disc the same guided, non-rocking load; bond each disc (glue, not tape) to a rigid flat foot (hard foot = sharper onsets for timing); clamp leads to the rig. Position on the table/the table itself remain for calibration or training to cover.
- [IoT] Product direction: a **per-placement calibration (~12 taps, app-guided)** is the realistic route; a fully general ±30° model (any table, no calibration) is uncertain, sector-level (3–4 sectors) without calibration looks likely. Decide the accuracy actually needed (4–6 seats ≈ 60–90° apart).
- [DSP/technical] Report framing: the learned model's offline accuracy comes from loudness clues that only hold for one mount; the cross-mount information is in timing.

### Open issues / next steps
- [Integration] Rig CAD (user, next). Then: centre-tap acceptance test; same-spot ×3 vs different-spot ×3 remounts (separates seating from table position); calibrate → wait → re-test (does calibration hold?).
- [DSP/technical] Leave-one-mount-out learning curve on ~6 mounts across 2–3 tables: rising → keep collecting for a general model; flat ~50 % → calibration.
- [DSP/technical] Rig data: vary force at every spot; keep breadboard/cables out of the tapping circle (user taps lighter near A to avoid them).
- [DSP/technical] Better timing features (sharper onsets; less low-pass than 2 kHz; speed-independent lag ratios).
- [Sensing] Meter check of channel C's leak; recheck LED direction calibration if the ring was turned with the setup in C14.
- Workbook: entries still missing for T056–T066, T068–T070 (and T018–T055); register C9.

## 2026-12-07 (afternoon) – Is 500 g too much for the rig? Load test on a board over the legs (T077–T080)

### What I was working on
The CAD rig needs a ballast mass; the plan from 6 Dec was ~300 g total (~100 g per foot), and the user had found a compact 500 g mass. Question: is 500 g + a plate too much for the tap sensing? Ran a quick test on the existing leg setup instead of reasoning from old results. Test details and numbers: workbook T077–T080.

### Problems and how they were solved
- [Sensing] My first answer ("too much, keep ≤110 g per foot") leaned on T045 (198 g on one disc). User challenged it: the response stayed changed after the load came off, so T045 points to the remount/disc, not the mass; P3's "damage" reading was later found to be within meter noise. Agreed – T045 is not evidence against a heavier load. Decided to test directly.
- [Integration] Command errors: `tap.py` lives in `C:\IoT\code` (not `code\pico`); `--tags` takes one quoted string (`--tags "side=10 chA=P2b …"`). Commands stored in info.md lose their quotes, so don't copy them verbatim. `--sweep` cannot skip angles – give explicit blocks (`"angle=90 … :5"`).
- [Sensing] Baseline surprise (T077): untouched since T076, disc B (P4) went from 98 to 800 mV median (1658 mV max, clipping on 5 events) and fired first almost everywhere → per-leg loads are not a stable reference, so the planned "back to per-leg loads" control was dropped in favour of a remount of the board stack.
- [Integration] The board covers part of the tapping circle → only 90/120/150/240/270/300° at 12 cm, 5 double taps each (half the circle; A's side mostly missing).
- [Sensing] T079 (mass loose on a hollow chess board): a slow wobble lasting > 450 ms kept B's fast-rise signal at ~40 mV, so the detector fired at 100–150 ms (19/28 false 2nd taps) and missed the real 2nd tap at 200–235 ms. Taping the mass to the board (T080) fixed it.
- [Integration] T078: abandoned start (1 event). T079 events 16–17 (240°) excluded – triggered by the laptop (press x next time).

### Decisions and reasons
- [Sensing] **500 g + a plate is acceptable for the rig, provided everything is fixed rigidly** (user + Claude). Evidence (T080): no clipping (max 859 mV), real 2nd tap 27/30, ringing dies ~150 ms (per-leg loads ~210 ms), same-run model 93 % within ±30°, model transfers T079 ↔ T080 (82–87 %), real 2nd tap only slightly worse than tap 1 (89 % vs 96 %). Supersedes the 5 Dec "≤110 g per foot" rule.
- [Integration] Frame design rules from this: bolt the mass through the centre (washer stack or the block on a bolt); solid, non-hollow plate (high infill); screw/bond the load path; nothing loose that can rock. User decision: CAD the frame next.
- [DSP/technical] Untrained plane-wave timing swung from 9° (T079) to 46° (T080) median error with only the mass taped, while the learned model transferred → plane-wave is the more fragile cue under this load.

### Results and data
- [Sensing] T077 `C:\IoT\research\T077_mass_base_knuckle\` (C14, 12 spots × 3): peaks A/B/C 151/800/90 mV; 27/36 double taps; plane-wave median 33°.
- [Sensing] T079 `…\T079_mass_plate500_knuckle\` (C15, mass loose): real 2nd tap 8/28; max peak 1246 mV; plane-wave median 9°; same-run model 89 % (3°).
- [Sensing] T080 `…\T080_mass_plate500_taped_knuckle\` (C15, mass taped): real 2nd tap 27/30; ringing died 20/30 (median 154 ms); peaks 170/482/184 mV; same-run model 93 % (5°); calibration 1 tap per spot 70 % (16°) – below the pre-set 80 % (T077 78 %); T077 → T080 model 43 % (new mount, as expected).
- [DSP/technical] Analysis script: `C:\IoT\code\analysis\mass_checks.py` (`py -m analysis.mass_checks`) reproduces all numbers.
- Config C15 registered (hollow chess board + 500 g; board mass not recorded).

### Open issues / next steps
- [Integration] CAD the frame (user, next). First run on the printed frame: the same six-spot knuckle test; accept if ringing < ~200 ms, ≥ 28/30 real 2nd taps, no channel above 1.5 V; record the total mass.
- [DSP/technical] Optional firmware safeguard: ignore a 2nd trigger much weaker than tap 1 (false ones were ~10 % of tap 1) – not a substitute for a rigid frame.
- [Sensing] P4's level keeps swinging (99 → 800 mV within hours) – still decide P4 vs P6 in the rig with the centre-tap acceptance test.
- [Sensing] Record load type and mass in every new config (missing since C11).

---

## 2026-12-07/08 – Rig frame CAD in Fusion (via Claude) → STLs → first print
Chat: CAD of the puck rig frame (title not visible to Claude). No tests run (no new T###).

### What I worked on
Connected Claude to Autodesk Fusion through Autodesk's local Fusion MCP server and Claude desktop extension. Fusion: Preferences > General > API > "Fusion MCP Server (runs locally)", endpoint 127.0.0.1:27182. Claude then built the rig as a parametric, multi-part assembly in a new Fusion document (**not yet saved – save it**). Parts were exported as STLs and the first print was started on the X1C on 8 Dec. The design went through four foot/socket versions (below); **the printed version is the simple tight press fit.**

### Design as printed (all mm)
- [Sensing] **Feet ×3**: plain tubes, OD 25, ID 22.6, height 20. The solder-joint notch is an arc cut in the bottom rim, 40° wide × 5 high (tappyv1: 25° × 5, ID 21). Turn each foot so the notch sits over its piezo's solder joint.
- [Integration] **Leg geometry**: feet 100 apart on an equilateral triangle (centres on a 115.47 circle, at 90°/210°/330°).
- [Integration] **Frame** (one print):
  - Sockets: bore 25.1 (`socket_clr` 0.05 per side, press fit), wall 2.4 (OD 29.9). Each socket slides 10 down over its foot, so the frame underside sits 10 above the table.
  - A full-ring shoulder (2.5 thick) bears on the whole foot rim. It has a 19 wire hole, and a 4 wide × 1.5 deep wire groove runs along each arm.
  - The 500 g calibration weight (Ø38.25 × 64, with a neck and knob at one end) **lies horizontally** in a trough (0.3 clearance) between two 5-thick end plates.
  - The trough is shifted 1.5 towards the tray's USB end, to put the weight's estimated CoG (≈1.5 off centre towards its plain end; estimated from a photo, not measured) over the centre. **Knob end towards the USB slot.**
- [Integration] **Tray**:
  - Breadboard pocket 164.6 × 51.6 (0.3 clearance), 2 floor, 5 rim, 16-wide USB slot at the +x end. Located on the frame end plates by 4 friction pegs (Ø3.0 into Ø3.1 holes).
  - The tray traps the weight (0.5 gap).
  - 4 posts (5 × 5) carry the LED holder 22 above the floor (above the 20 component height). Pegs Ø2.4 go into Ø2.5 holes.
- [Integration] **LED holder**: pocket for the 67/58 × 4 LED ring, with a wire slot **at the end opposite the USB slot** (moved there to meet the breadboard).
- [Performance/Scalability/Security] **Overall**: ≈ 80 tall. Fusion interference check shows no clashes.
- [Performance/Scalability/Security] **Computed load split** (PLA parts at ~40 % effective density, breadboard 80 g, LED 10 g, weight centred): **33.4 / 33.3 / 33.3 %**. Arm length doesn't change the split; only the CoG position relative to the feet does.
- [Integration] **Files**:
  - `C:\IoT\cad\HERD_puck_plate_1.stl`: all six parts laid flat on one 256 × 256 plate, extent 231 × 198 × 42.5.
  - `C:\IoT\cad\parts\Frame.stl`, `Tray.stl`, `LED_holder.stl`, `Foot.stl` (print ×3), for single-part reprints.
- [Integration] **Slicer**: X1C, textured PEI, PLA Basic, 0.20 Standard. Wall loops 3 and Arachne wall generator (the 1.2 foot wall), no supports, Auto brim.

### Decisions and reasons
- [Integration] **Mass horizontal, not upright**: compact (≈ 80 vs ≈ 105 tall). The weight's slight asymmetry is handled by the 1.5 trough offset. Without it the split would be ≈ 34.5 / 33.3 / 32.2 %.
- [Integration] **Separate printed parts** with locating pegs, so one wrong part can be reprinted (user). **Friction-fit pegs** chosen over screws or loose stacking (user). LED ring on top (user). No compliant pad under the feet (user: fix later if needed).
- [Sensing] **Foot joint: tight press fit + full-ring shoulder, chosen by the user over point loading.**
  - Issue raised: a rigid flat ring on a flat foot rim can transmit moments. Frame flex, print warp or table unevenness then shift the load towards one side of each tube (e.g. the side nearer the mass). This could change how each piezo couples, and change it on every reassembly – the uncontrolled per-disc variation seen in T071–T076.
  - Alternatives modelled in Fusion, then dropped:
    - (a) a dome on a bar across each foot top, sitting in a 90° cone seat under a socket bridge, with a 0.4 clearance bore so the weight goes down the tube axis;
    - (b) (a) plus a quarter-turn twist-lock (lugs 1.1 × 30° × 2 under a 1.5 lip, 0.5 play) so the feet can't drop out.
  - User wanted no movement/rattle when moving between surfaces, and judged a printed snap ball joint over-engineered (magnets ruled out). Decision: **print the simple rigid version first; switch to (a)/(b) only if the data look skewed.**
- [Sensing] Point to remember: with a pivot, the joint only moves when the puck is lifted. Standing, the weight seats the dome and the cone centres it to hundredths of a mm.

### Problems and how they were solved
- [Integration] Fusion API quirks:
  - Failed scripts roll back fully (safe to retry).
  - Feature names get "(1)" if a sketch has the same name.
  - Moving the trough 1.5 split a socket off as a separate body, which then missed the bore cut. Fixed by combining all frame bodies before the bore/hole/groove cuts.
- [Integration] First pegs (3 tall) poked through the 2 tray floor into the breadboard, and the LED-post pegs into the ring. Shortened to 1.8 and 1.3; the clash check is now clean.

### Open issues / next steps
- [Integration] **Save the Fusion document** (still "Untitled").
- [Integration] **Fits untested.**
  - The 0.05 press fit is on the tight side for FDM. If too tight, sand inside the socket (~240 grit); don't force it (1.2 foot wall). If loose, glue the foot, or set `socket_clr` 0 and reprint the frame only.
  - Pegs: drill out if tight, superglue if loose.
- [Sensing] **Weight could rattle**: 0.3 end clearance and 0.5 under the tray. On 7 Dec a loose mass caused false 2nd-tap triggers (T079), and the 7 Dec rule was "bolt the ballast / nothing loose". Shim or tape the weight in place if the first run shows long ringing or false 2nd taps.
- [Sensing] **First run on the printed frame (planned)**:
  1. The 7 Dec acceptance test: six-spot knuckle test; ringing < ~200 ms, ≥ 28/30 real 2nd taps, no channel > 1.5 V.
  2. Centre/equidistant-tap test: compare per-disc levels, then take apart, reassemble and repeat. A foot that is consistently high or low, or shifts after reassembly, means uneven ring loading → go to the dome-in-cone version.
  3. Decide P4 vs P6 here.
- [Sensing] Register a new config for the rig, with total mass and load type. Weigh the printed parts.
- [Integration] Model parameters only partly drive the geometry: the foot is fully parametric; frame, tray and holder sketches use numbers fixed at build time.

---

## 2026-12-08 – Connected side: pairing phones to the puck; low-pass filter sweep
Chat: ideation on the phone/app end of the system, then an offline filter check (title not visible to Claude). No new tests (no new T###). New script `C:\IoT\code\analysis\filter_sweep.py` reproduces every sweep number below.

### What I worked on
- Ideating the connected part of the system, with no new hardware beyond cheap passive parts. The puck picks a speaker's phone from a double tap and streams that phone's mic to the laptop (stand-in for hearing aids). Went through several architectures before settling on calibrate-tap pairing (below).
- Related work on tap sensing with phones and cases, for the report.
- An offline sweep of the low-pass filter in front of `tap_model` features, prompted by a peer who got finger taps working with heavy low-pass filtering.

### Decisions and reasons
- [IoT] **Chosen architecture: calibrate-tap pairing.**
  - Each speaker opens a web page (QR code, no app install), puts the phone on the table, presses Pair and double-taps next to it. The hub stores that tap angle against that phone.
  - Later, a double tap selects the paired phone with the nearest bearing, if within a tolerance. Start at ±30° (the lit 5-LED arc) and set it from live-test data.
  - Only the selected phone uploads audio: 16 kHz PCM over WebSocket from an AudioWorklet to the laptop hub. Other phones stay connected but silent (privacy, battery, constant bandwidth).
  - The laptop plays the stream to Bluetooth earbuds as the hearing-aid stand-in; LE Audio is the stated route to real hearing aids, not a claim.
  - The hub wraps the existing `live.py` loop (angle + confidence + LED glide); the puck firmware is unchanged.
- [IoT] **Pairing rules:**
  - Only one phone pairs at a time (pairing window ~10 s), so a tap cannot be credited to the wrong phone.
  - Warn when a new phone's angle is too close to an already-paired one, since angular separation limits how many phones can be paired (a scalability point for the report).
  - If the model is unsure, or no phone is within tolerance, keep the current speaker and let the LED show the uncertainty.
- [IoT] **Moved phones:** the page watches the phone's motion sensors (browser DeviceMotion, ~60 Hz; iPhone needs a permission tap, asked together with Pair). A move-then-settle marks the pairing stale and automatically opens a pairing window for that phone, so one double tap re-pairs it. Dead-reckoning the new position was rejected for three reasons:
  - Drift: 0.02 m/s² bias gives ~4 cm in 2 s; a 1° tilt leaks ~0.17 m/s² of gravity, ~30 cm in 2 s.
  - The phone's rotation relative to the puck is unknown.
  - Pairing records an angle but no distance, so a displacement cannot be turned into a new bearing.
- [IoT] **Rejected alternatives** (for the report's design rationale):
  - Web push notification on selection: a ~1 s+ delivery and a user tap on every turn is too slow, and iOS needs Add to Home Screen.
  - Phone vibration localised by the piezos: Android only (no Vibration API on iOS), untested on a buzz, and annoying.
  - Phones listening for the tap (mic or accelerometer), used to pick the strongest phone.
  - NFC sector tags around the puck rim (reliable, but superseded by the calibrate tap).
  - BLE RSSI / BLE direction finding (no direction from one antenna, and a browser cannot advertise BLE).
  - Ultrasonic beacons plus a mic array (heavy DSP, and iOS can cut speaker output while the mic is in use).
  - UWB angle-of-arrival (needs a native app and Apple's accessory protocol, weeks of work; noted as the production route).
  - Phones as a distributed array that triangulates the tap. Simulated: 3 phones on a 0.8 m triangle need ≤ 0.1 ms timing (bearing median 3–5° at 0.1 ms with 1 cm mic-position error; breaks down at 0.5 ms). This needs acoustic clock sync (BeepBeep-style chirps) and known mic positions, too much for 8 days.
- [IoT] **Phone accelerometer tap pairing not pursued:**
  - Browsers cap motion data at ~60 Hz (iOS deliberately), which is coarse for a few-ms tap.
  - Phone cases and models vary, and it would only save a button press.
  - Kept as future work: SurfaceLink (CHI 2014) and (sp)iPhone (CCS 2011) show phones on a desk sense nearby taps.
- [DSP/technical] **No neural network.** The data cover 3 runs on one table, too little for a raw-waveform network, and the random forest's feature importances are explainable in the report. Rough estimate for the end-goal general model:
  - Random forest: ~15–20 surfaces × ~300–400 taps (~5,000).
  - Network: ~40+ surfaces (~15,000+).
  - Surface-independent features (lag ratios) and augmentation (random per-channel gain, noise, small shifts, simulating replaced piezos) cut the data needed more than the model choice does.
  - Judge with a leave-one-surface-out learning curve.
- [DSP/technical] **Keep the 2 kHz low-pass for knuckle taps and do not change `live.py` for the demo** (sweep below). If the product moves to finger taps, re-run the sweep on the first printed-rig data with 500 Hz and a 300 Hz–2 kHz band as candidates.

### Results and data
- [DSP/technical] **Low-pass sweep** (`py -m analysis.filter_sweep`, ~8 min; offline on T060–T080; only the pre-feature filter changed; features and random forest as in `tap_model`). The current setting reproduces the logged numbers exactly (seed 0: 100 % → T065, 31 % → T071, 47 % → T076, 72 % → T075). Per double tap, % within ±30°, mean of 3 random-forest seeds:

  | Case | 2 kHz o2 (current) | 500 Hz | 1 kHz | 4 kHz | 8 kHz | 2 kHz o4 | BP 300 Hz–2 kHz |
  |---|---|---|---|---|---|---|---|
  | Same mount T062+T063 → T065 | 99 (10°) | 91 | 86 | 93 | 95 | 95 | 94 |
  | Same mount T062 → T063 | 100 (6°) | 100 | 97 | 100 | 94 | 94 | 95 |
  | Finger T060 → T061 | 80 (12°) | 89 (10°) | 83 | 81 | 84 | 81 | 87 |
  | Finger T061 → T060 | 80 (14°) | 87 (12°) | 81 | 80 | 85 | 79 | 88 (9°) |
  | Moved T062+T063 → T071 | 26 (53°) | 36 | 26 | 30 | 22 | 25 | 17 |
  | Moved T071+T073 → T075 | 67 | 73 | 67 | 65 | 65 | 70 | 81 |
  | Moved 5 runs → T076 (turned) | 45 | 48 | 48 | 44 | 42 | 41 | 28 |
  | Moved T077 → T080 | 37 | 14 | 33 | 34 | 31 | 37 | 44 |
  | Moved T079 → T080 | 80 | 69 | 72 | 83 | 80 | 79 | 86 |
  | Calibration T076 leave-one-out | 97 | 89 | 97 | 94 | 89 | 97 | 89 |

  - Knuckle, same mount and calibration: 2 kHz order 2 is best or tied; nothing beats it.
  - Finger taps: 500 Hz or the 300 Hz–2 kHz band gives ~80 → ~88 % (seed ranges 75–83 vs 83–92, no overlap). That is 2–3 more double taps out of 36, from one table and one pair of runs, so treat it as a lead.
  - After a move: ~48–51 % on average for every filter, with individual cases swinging both ways (500 Hz: T071 26 → 36 %, but T077 → T080 37 → 14 %). Supports the 7 Dec conclusion that disc seating, not the DSP, limits transfer.
  - Caveats: 36 double taps per run (1 event ≈ 2.8 %); cross-run cases here use both taps, so T077/T079 → T080 differ slightly from the tap-1-only `mass_checks.py` figures.
- [DSP/technical] **Already in the pipeline** (useful for the report): 15 kHz 4th-order low-pass for metrics (removes B's old ~31 kHz noise); 2 kHz 2nd-order low-pass before model features; AIC, first-bump-peak and 20 %-crossing timing (all built for soft onsets). The build log of 7 Dec had already listed "less low-pass than 2 kHz" as an idea; the sweep shows it does not help knuckle taps.
- [Sensing] **Related work to cite:**
  - Toffee (Xiao et al., MobileHCI 2014): piezo contact sensors on a device's corners, coupled to the table by gravity; acoustic TDOA bearing of touches around the device, mean error 4.3° (laptop prototype, hard table). Closest prior art to the puck and a benchmark against the ±30° arc.
  - SurfaceLink (Goel et al., CHI 2014): devices on a shared surface, with an optional ~$0.20 contact mic.
  - (sp)iPhone (Marquardt et al., CCS 2011): a phone accelerometer decoding nearby keyboard vibrations.
  - TapNet (Huang et al., CHI 2021): a CNN on phone IMU data for off-screen taps.
  - Stane (Murray-Smith et al., CHI 2008): a piezo inside a case.
  - Mogees: a commercial contact mic for phones.
  - iPhone Back Tap (iOS 14+) and Pixel Quick Tap: the double tap is already a familiar gesture, alongside the Deaf double-tap convention. Their pipeline (filter, spike threshold, classifier, two-tap timing gate) matches the puck's.

### Problems and how they were solved
- [Integration] The sweep ran in Claude's cloud workspace on staged copies of the data (nothing written to C:\IoT during the run). The first version (13 filters × 5 seeds) took too long on 2 cores and was cut to 7 filters × 3 seeds (~8 min).
- [IoT] The coursework guide PDF says 4 pm 10 Dec; the user confirmed 16 Dec is the working deadline.

### Open issues / next steps
- [IoT] **Step 1** (not started): a minimal laptop hub (Python) plus a phone web page streaming one phone's mic to the laptop. Day-one checks:
  - eduroam likely blocks device-to-device traffic, so use a hotspot.
  - Phone mic access needs HTTPS: test a self-signed certificate on one iPhone and one Android.
- [IoT] Then: pairing and selection wired to the live model and LED; move detection; logging of pairings, selections, tap-to-switch latency, and audio latency/jitter (aim < ~100 ms for lip-reading); tests (user's choice); report and video.
- [Sensing] Farnell discs arriving: re-run the disc-match protocol (T049–T053) and measure capacitance per disc; keep the mounting identical when comparing.
- [DSP/technical] Optional, offline on existing finger runs: GCC-PHAT / envelope-peak lags and speed-independent lag ratios as extra features.
- [DSP/technical] On rig data: repeat `filter_sweep` (500 Hz, BP 300 Hz–2 kHz) if finger taps become the target gesture.

---

## 2026-12-10 – Farnell discs in the printed frame, channel B moved to op-amp D, placement data set and the general-model question (T081–T093)
Chat: new Farnell piezos → printed frame → placement data set → theory and design (title not visible to Claude; logged 12 Dec). Tests T081–T093 (details in the workbook entries). Configs C16, C17, C18 added to `setup_register.json`. New code: `code\placement.py`, `code\analysis\placement_model.py`, `code\analysis\randomisation_test.py`, `code\analysis\placement_studies.py`.

### What I worked on
- Fitting three new Farnell discs under the feet of the printed frame and testing them (balance, reseat, rotation).
- Chasing an intermittent fault on channel B, then a string of wiring and contact faults that followed.
- Collecting a placement data set (puck at the table centre, four orientations) to test whether one direction model can work for any orientation on one table.
- Theory: what the random forest uses, why Toffee's TDOA did better, how puck calibration and phone pairing combine, seats without phones, noise robustness.

### Results and data
- [Sensing] **T081 Farnell discs** (meter, loose): F1 15.0, F2 14.2, F3 14.4 nF (max/min 1.06; old set 25.4–30.4 nF, 1.20), resistance OL on all. Half the old capacitance: bias high-pass 1/(2π·1 MΩ·14.5 nF) ≈ 11 Hz (was ~6 Hz), irrelevant next to the ×5.7 stage's ~160 Hz corner and the 2 kHz feature low-pass; no front-end change. F3 later read 13.7 nF in the frame, F1 14.7 nF (OL both).
- [Sensing] **C16** (10 cm triangle, discs on double-sided tape under the frame's feet, 500 g taped to the frame, F1 A / F3 B / F2 C). Diag after a B/C lead swap: 2065 / 2068 / 2070 counts, 12–14 / 10–14 / 10–12 mV.
- [DSP/technical] **T082** first frame run (knuckle, 6 spots, 12 cm): 30/30 double taps, ringing median 166 ms, max 896 mV, tap-1 medians A / B / C 402 / 243 / 444 mV (1.8×, T080 2.8×); same-run model 100 % (2°); one double tap per spot calibration 98 % (T080 70 %). Plane-wave biased on the C side (median 18°; ≈ B −120 µs, C +100 µs vs A).
- [DSP/technical] **T083** lifted and put back: T082 model → T083 **83 %** within ±30° (median 7°), the first mount to survive a reseat (earlier remounts 26–72 %); misses at 240°; calibration 100 %; peaks +15–33 % (A max 1216 mV).
- [DSP/technical] **T084** turned 90° with the template: calibration 100 %; models from the old orientation T082 53 %, T083 27 %, both 20 %; old data + 1 calibration tap per spot 82 % (worse than calibration alone). Event 20 (tagged 180) relabelled 240.
- [Sensing] **Channel B intermittent noise** (max deviation 28–33 mV vs 10–15): followed the channel, not the disc; input held at VBIAS still noisy; every DC level matched A on the meter; came and went with handling. **Fix: channel B rebuilt on op-amp D** (disc → 10 kΩ → pin 12 with clamps, 1 MΩ to VBIAS; 47 kΩ pin 14 → 13; 10 kΩ + 100 nF pin 13 → GND; pin 14 → 1 kΩ → Pico pin 32/GP27; amp B tied off pin 7 → 6, pin 5 → VBIAS). Diag 2066 / 2066 / 2070 counts, 11–14 mV on all, and stayed clean when the board was handled (C17).
- [Sensing] **T085** balance check after the move: A / B / C 263 / 933 / 63 mV (15×), B clipped at 1640 mV. Causes found one by one: C's jumper was in the wrong hole next to Pico pin 34 (C floating: resting 901 mV, pin 34 read 0.09 V while pin 8 read 1.61 V); then disc-face contamination (a piece of tape under a disc). 100 nF capacitors had been swapped between A and C during debugging; A's was replaced at 17:22.
- [Sensing] **T087** (C18: F1 A / F3 B via amp D / F2 C): 2.7× spread (466 / 172 / 267 mV), each channel first at its own corner, 25/30 2nd taps at 40 mV. Accepted with per-channel normalisation and a stop rule. T086 = aborted start (void).
- [DSP/technical] **Placement data set** (`placement.py`): sweep 0→330° in 30° steps; at each angle knuckle near (12 cm), finger near, knuckle far (~20–30 cm), finger far; each block soft, medium, hard = 144 double taps per placement; trigger 30 mV.
  - T088 (random order, void): 10/12 events took tap 1's ringing as tap 2 at 100–108 ms → min gap 150 ms, then **180 ms** after T089 (19/144 at the 150 ms limit). Real gaps 200–340 ms.
  - T089 (0°), T090 (90°), T091 (180°): 142/144 double taps each; tap-1 medians A 417–609, B 162–313, C 257–298 mV.
  - T092 (270°): **disc A fouled** (119 / 199 / 161 mV, 136 double taps). Tap checks: A weak at 270° and again back at 0° → not the table; wiping the disc underside restored A (114 → 678 mV beside A). Excluded from the main results.
  - T093 (270°, repeat): C weak all run (257 / 293 / 94 mV, C/B 0.32 vs 0.82–1.84), 112/144 double taps, 25 tap-1 not quiet; both 270° runs had a weak disc (table at that orientation suspected). Included in the main results.
  - Label corrections in `placement_model.py` CORRECTIONS: T084 ev 20 → 240, T091 ev 133–134 → 300 (finger far), T093 ev 37 → 60. Edge spots: user reports 60/90/270/300 (T089), ~4 in T090, 60/90/120/240/270/300 (T093); `--edge` tag in T092 was on the wrong blocks.
- [DSP/technical] **Within one placement** (T089): 94 % within ±30° when other taps of the same type are in training; 65 % when the whole tap type (tool + distance + strength block) is held out.
- [DSP/technical] **Leave-one-placement-out** (T089, T090, T091, T093; `py -m analysis.placement_studies curve`):
  - Learning curve, 1 / 2 / 3 training placements: normalised + symmetry-augmented 49 / 52 / **52 %**; raw 37 / 42 / 45 %.
  - 3 training placements, norm+aug: per test placement 49 / 56 / 59 / 44 %; all 52 % (median 28°), 55 % without T093 as test; knuckle 52 %, finger 52 %, near 57 %, far 48 %.
  - Pairwise (`pairs`, norm+aug): same grain axis (0↔180, 90↔270) ~52 % vs across ~48 %; raw 41 vs 35 % → grain explains part, not most.
  - Features (`features`): new placement / same placement: all 11 → 52 / 81 %; timing only 50 / 76 %; timing + sign 51 / 79 %; timing + loudness 51 / 79 %; loudness + sign only 27 / 60 %. Timing carries the direction; loudness is not what limits transfer.
  - First-bump sign (T089): positive only 24 % on A, 21 % on B, 45 % on C.
  - Domain randomisation (`randomisation_test`): per-placement offsets ±200 µs / gains ×2 (raw) 46 %; per-tap jitter 50 %; wave-speed ×/1.3 51 %; all 50 % → none beats 52 %. Constant per-disc offsets are already removed by normalisation; the change between placements is direction-dependent.
- [IoT] **Simulated phone pairing** (`pairing`; general model on the other 3 placements; 2–4 phones ≥ 60° apart; one pairing double tap each; 15 layouts per placement):
  - Later tap of any type: calibration / general / combined = 76 / 82 / **84 %** (2 phones), 65 / 71 / **73 %** (3), 56 / 61 / **65 %** (4).
  - Later tap of the same type as the pairing tap: 86 / 86 / **90 %**, **88** / 70 / 85 %, **82** / 63 / **82 %**.
  - Combined = product of the calibration probability and the general model's probability mass within ±15° of each phone.
- [DSP/technical] **Setup sweep** (`sweep`, calibration taps only, same placement): knuckle near only: 12 spots × 1 → 78 % (median 14°), × 2 → 83 % (11°), 6 spots × 2 → 69 %; mixed tool and distance: 12 × 1 → 53 %, 12 × 2 → 63 %. Consistent tap style matters as much as the number of setup taps.
- [Sensing] **Toffee** (Xiao et al. 2014, PDF read): four 20 mm piezos at the corners of an acrylic frame (laptop 280 × 167 mm, phone 107 × 49 mm), unity-gain op-amp ~1 MΩ, 85 kHz Maple Mini; onset = derivative of a smoothed signal crossing a threshold (cross-correlation tried and rejected); bearing from hyperbola least squares (gradient descent); wave speed calibrated by one tap at a corner; laptop/tablet frames split into pieces joined by foam to stop frame-borne vibration; one IKEA Galant particleboard table; soft taps often missed. Mean error laptop 4.3°, phone 18.3° (finger 25°, stylus 11.6°); phone 8 × 45° buttons 72.7 %, 4 × 90° 91.9 %. No ML.
- [DSP/technical] **Scaling argument for the report**: angle error ≈ timing error / maximum lag. Puck: 0.10 m / ~920 m/s ≈ 110 µs; with the T058 residual 35 µs → 0.32 rad ≈ 18° (measured pen T059: 19° median). Toffee laptop: 0.28 m / ~600 m/s ≈ 470 µs → ~4° (reported 4.3°). Same timing quality, 3× smaller baseline.

### Decisions and reasons
- [Sensing] Farnell discs accepted (matched, no leakage); old P2b/P3/P4 kept as spares.
- [Sensing] Channel B moved to op-amp D rather than reworked on amp B: B's rows/amp have had faults since November (31 kHz noise, drift, faulty amp, loose 1 kΩ); D's rows were fresh and it survived handling.
- [Sensing] Pre-flight before each run: wipe the three disc faces and the table area, set the frame down without sliding, 5 s noise check, 3-tap check (each disc first and in range when tapped beside).
- [DSP/technical] Product assumption (user): the puck sits near the middle of the table → only orientation needs handling; edge/corner placements dropped.
- [DSP/technical] Data set: tap 1 always; tap 2 only if the gap ≥ 180 ms. T092 excluded (confirmed fault); T093 included (no confirmed fault; real placement variation) and also reported without it.
- [DSP/technical] Stopped collecting after 4 placements: norm+aug flat at 49 → 52 → 52 %; more placements would add a few points at most. **A general model is not the route for the demo.**
- [IoT] **Calibration-as-pairing**: pairing taps are the per-placement calibration. Use the combined general × calibration model; 2–3 pairing taps per seat; standardise the gesture (knuckle double tap); clear old calibration when the puck is placed (T084: merging old data hurt); learn from uncorrected selections; re-pair a phone when its motion sensors show a move, re-pair all when the puck moves.
- [IoT] **Seats vs audio sources** (user): direction for the Deaf user is the core product; phones are an optional audio upgrade. A host phone runs the room (add seat, name, QR to join); a seat is created by double taps at that position with or without a phone; phoneless seats run in direction-only mode (LED); future audio for phoneless seats from the puck's beamforming mics. "Identity by fingerprint, direction by physics": seat identity from template matching of pairing taps; seat direction from the physical estimate averaged over the pairing taps or from an LED-guided sweep (the ring lights a segment, the user taps there).
- [DSP/technical] Not pursued: RL (the task is supervised); a full table simulation (the failure modes are contact and table structure, hard to model; weeks of work). Rigid shared plate for the sensors: discussed, user thinks it won't work; noted direction instead = instrumented feet (bonded piezo, hard contact point, compliant isolation to the body, as in Toffee).
- [Performance/Scalability/Security] Noise: contact sensing ignores airborne noise by design; false triggers come from table-borne events. Gates: 180–400 ms gap, quiet before tap 1, tap-2 strength within ~3× of tap 1, both taps from the same direction (tap 1 vs tap 2 typically within 5–15°); a classifier needs negative data first.
- [IoT] Demo plan: pairing/calibration on one placement; phones spaced widely (3 at ~120° or 4 at ~90°); estimator pluggable in the hub; pen TDOA kept as a possible calibration-free backup.

### Problems and how they were solved
- [Integration] `tap.py` blocks must be quoted `"tags:taps"` strings (first T082 attempts did nothing).
- [Sensing] B noise intermittent → moved to op-amp D (above). A rebuild of B in fresh holes first left B stuck at 4095 counts (likely a misplaced part).
- [Sensing] VBIAS jumper left on pin 12 after D's tie-off: removed (it would have shorted B's input and fed taps into the shared bias).
- [Sensing] C floating: jumper in the wrong hole next to Pico pin 34; found by measuring pin 8 vs Pico pin 34.
- [Sensing] A capacitance measured through the 10 kΩ + 100 nF leg with an ohmmeter reads open by design (capacitor blocks DC); the useful checks were capacitance mode and the disc-lead swap.
- [Sensing] Weak disc in the A corner: swapping A/C leads showed it followed the disc/foot; cleaning the disc faces fixed it (twice).
- [Integration] Random block order too hard to follow → `placement.py` sweeps in order (`--order sweep`, `--start`).
- [Integration] Placement-to-edge predictions were wrong; edge angles are now reported by the user after each run.

### Open issues / next steps
- [IoT] **Critical path: IoT step 1** (not started): laptop hub + phone page streaming one phone's mic; then seats/pairing with the combined model, LED, logging. Hotspot instead of eduroam; HTTPS for mic access.
- [DSP/technical] Two short pen runs on the frame (12 spots × 3, 12 cm, `placement.py --tools pen --dists 12 --strengths mmm --thr 40 --min-gap 180`, at rot 0 and rot 90): plane-wave accuracy with the new discs, and whether per-spot errors rotate with the puck (puck-fixed → one correction table) or stay with the table.
- [Performance/Scalability/Security] Negative data: 10–15 min of normal table use with the detector running (false triggers/hour), plus loud speech/music beside the rig.
- [Sensing] Check the table under the frame at 270° (seam/dip) and whether contamination explains T093.
- [Sensing] Future hardware: protected contact face or instrumented feet with isolation; larger spacing (timing error scales with 1/spacing); optional 4th sensor.
- [DSP/technical] Optional: test seat direction from averaged pairing taps and an LED-guided 6–12 tap sweep on recorded data; confidence threshold for unknown spots.


## 2026-12-12 – MDF table set-up, pen TDOA, footstep gate and onset v3 (T094–T099)

### What I worked on
- [Sensing] New final calibration surface: an MDF plank that is half of a table tennis table top (~1.37 × 1.525 m, no grain). Rig set back up on it as **C19** = C18 unchanged (F1 on A, F3 on B via amp D, F2 on C; 10 cm triangle; discs on double-sided tape under the feet; 500 g taped; gain ×5.7). The puck model will be calibrated for this table only.
- [DSP/technical] Pen double-tap sweeps with plain plane-wave TDOA (no training): T095, T096, T098 (12 angles × near 12 cm / far 40–50 cm × soft/medium/hard); T099 far only with place settings on the table. T094 and T097 were stopped starts (18 and 4 events), restarted as T095 and T098.
- [DSP/technical] Why far taps failed, and a new onset picker (v3); a sensitivity-equalisation attempt for the remaining direction bias.
- [Performance/Scalability/Security] Footsteps triggering the detector → live sharpness gate.

### Results and data
- [Sensing] Set-up checks 15:40–15:45: see the C19 entry in `setup_register.json` (diag, three-tap levels). Peaks on the plank ~2–4× the dining table: light taps at 12 cm gave A 1387, B ≥ 1666 (clipped), C 730 mV.
- [DSP/technical] T095: untrained pen TDOA works near (12°, 27/31 within ±30°); far had 9 errors over 45°. T096: near 36/36 within ±30°, far worse and at different spots. T098 (not used for tuning): onset v3 far 5° median, 37/37 within ±30°. T099: objects make no measurable difference; remaining bias at 240–300°. Numbers in the workbook entries.
- [DSP/technical] Far-failure cause (T096 `far_onsets.png`): a 10–20 mV ripple 300–600 µs ahead of the main arrival on all discs, right at the v2 threshold (~10 mV), caught on some discs only. Bad far taps: threshold fires 276 µs before the 20 %-of-peak point (spread between discs 231 µs) vs 171 / 108 µs for good far taps. Plane-wave speed fitted on good near taps: 615 m/s.
- [DSP/technical] All MDF runs per double tap, v2 → v3: near 10° → 13° median (95 % → 91 % within ±30°); far 22° → 8° (57 % → 91 %), over 45° 30 → 0 of 105 (T095/T096/T098); T099 far 7°, 33/36, 0 over 45°.
- [DSP/technical] Disc sensitivity on this mount nearly equal (A / B / C 1.03 / 0.90 / 1.08); the 240–300° bias comes from B getting ~half the amplitude from that side, so its onset under the shared threshold is 60–140 µs late. Equalising disc gains or per-disc thresholds (10–30 % of own peak) made results worse (T099 entry).
- [Performance/Scalability/Security] Footstep misfires vs pen taps (T095): peak above 2 kHz 10–12 mV vs 181–1233 mV; gate rejected 7 (T096), 10 (T098), 4 (T099) events, no real tap lost.
- Files: data `C:\IoT\research\T094…T099_place_mdf_centre_rot0\`; figures `T096\far_onsets.png`, `T098\v2_v3_angles.png`, `T099\objects_layout.png`.

### Decisions and reasons
- [Sensing] Disc mapping kept exactly as C18 when moving to the MDF: changing surface and mapping together would confound the comparison with T082–T093.
- [Sensing] Gain kept at ×5.7 despite clipping on near/hard taps: TDOA onsets come before any clipping (shared absolute threshold), while clipping would distort 6 of the learned model's 11 features (amplitude ratios, first-peak lags, 20 % lags) → **pen taps only** on this table.
- [DSP/technical] **Demo direction estimator = pen double taps + plane-wave TDOA**, no training.
- [DSP/technical] **Onset v3 adopted** (`analysis/common.py`): shared threshold = max(v2 threshold, `ONSET_REL` 0.15 × the tap's largest high-passed peak from 0.5 ms before to 1.5 ms after the earliest v2 onset); v2 kept as `onset_v2_us_*`, `ONSET_REL = 0` restores v2 (401/401 recorded taps identical). Re-picking only when onsets spread > 200 µs was rejected (a ripple caught on all discs gives a plausible spread). Cost: near median 9–11° → 12–13°.
- [Performance/Scalability/Security] **Sharpness gate**: `tap.py` / `placement.py --sharp-gate 50` (tap 1 high-passed at 2 kHz, 4th-order Butterworth, must exceed 50 mV within 5 ms of the trigger; otherwise saved, flagged bad, not counted). Off by default because knuckle/finger taps are much less sharp.
- [DSP/technical] No disc equalisation; the per-direction bias (240° +27/+43°, 270° ~+15°, 300° +17/+20°, T098/T099) is left to the calibration step of phone pairing (measured → true angle). Rough check from per-angle medians: T098 correction applied to T099 leaves every far angle within ±16°.
- [Integration] Objects (plates, glasses, cutlery, a phone) need no handling for the demo.

### Problems and how they were solved
- [Sensing] Channel A rested at 1034 counts (half the bias) and drifted ~18 mV/s right after cleaning the disc faces with IPA; it cleared by itself within ~3 min (base counts 2067 / 2068 / 2071, max deviation 13 / 13 / 17 mV) → let discs dry ~10 min after cleaning.
- [Performance/Scalability/Security] Walking round the plank triggered events at 30 mV (8 in T095, flagged bad: events 25, 26, 28, 43, 46, 52, 61, 62) → sharpness gate (above).
- [DSP/technical] Far-tap failures at changing spots → ripple diagnosis → onset v3.
- [Integration] T098 event 79 tagged near but tapped far → retagged `dist=far` in `events.csv` with a note.
- [DSP/technical] I had attributed the 240–300° bias to B being a weak disc; the sensitivity check showed the discs are nearly equal and the cause is direction-dependent amplitude.

### Open issues / next steps
- [IoT] **Next: connect the phones** (calibration-tap pairing), in a new chat; include the per-direction correction from pairing taps and test it on held-out taps. Deadline 16 Dec.
- [Sensing] C19 details not recorded: plank thickness, what it rests on, which way 0° points relative to its edges.
- [DSP/technical] Run `py C:\IoT\code\tap.py --replot T095` (T096, T098) so their summaries and plots use v3.
- [DSP/technical] Real taps with no 2nd tap found in every run (e.g. T096 events 64, 70, 75, hard near taps > 1.2 V): check whether the 2nd tap lands before the 180 ms minimum gap.
- [DSP/technical] Ripple origin untested (hypothesis: a faster in-plane wave ahead of the bending wave).
- [Sensing] Knuckle/finger taps on the MDF clip at ×5.7; lower the gain (47 kΩ → 22 kΩ, ×3.2) only if non-pen taps are needed.

## 2026-12-12 (evening) – Phone link: QR join, tap calibration, speaker selection, phone audio and motion sensing (T100)

### What I worked on
- [IoT] Designed and built the connected side, in `C:\IoT\code\phone_link\`: laptop server `server.py` (aiohttp), `puck_bridge.py` (owns the Pico's USB port), phone web app `static\phone.html`, laptop dashboard `static\dashboard.html`, plus the first `mic_test.py` / `static\mic.html`. Built in steps: (1) phone mic test, (2) QR join + dashboard, (3) puck taps into the server, (4) tap calibration, (5) speaker selection, (6) audio streaming/switching/recording, (7) phone motion sensors. Android + Chrome only.
- [Sensing] Phones as extra sensors: motion sensors (accelerometer, gyroscope) and microphones. **T100** (phone_imu_sweep): can a phone on the table feel a pen double tap next to it?
- [Integration] Read the coursework guide (`SIOT_2026-27_Guide_CourseworkOutline_v1.1`) to match the phone-link work to the criteria (40 % technical/DSP incl. fusion, 10 % hw/sw integration, 20 % solution, 30 % reporting; performance, scalability, security & privacy analysis).

### Results and data
- [IoT] Step 1 mic test: Chrome blocks the mic on plain http; local mode works with `chrome://flags` → "Insecure origins treated as secure" = `http://10.124.40.157:8000`. Phone 48 kHz → 16 kHz (box-filter decimation in an AudioWorklet), 20 ms int16 frames over a WebSocket. Local: 10.1 s recorded, nothing lost, speech −26 to −33 dBFS, peaks ≤ 11 521 / 32 768. Tunnel (cloudflared 2026.12.0 quick tunnel, QUIC, edge `man01`): 6.0 s, nothing lost, per-second arrival rate 15 435–16 693 S/s (jitter) vs ~15 800–15 900 local. Phones reported input latency 0.04 s; Android 10, Chrome 158 / 159. Files `phone_link\recordings\mic_20261212_18*.wav`.
- [IoT] Step 2: join by QR (random session token per run, `secrets.token_urlsafe(6)`), device id kept in the browser, server pings every 2 s → round trip + phone clock offset (offset from the minimum-round-trip ping of the last 15). Through the tunnel both phones showed 640 ms round trip (Windows `time.monotonic` ticks every ~15.6 ms; switched to `perf_counter`), later 275 / 377 ms; clock offsets +349 / −87 ms then +369 / −66 ms.
- [Integration] Step 3: `puck_bridge.py` runs T099's settings (30 mV fast-rise trigger, tap 2 180–400 ms after tap 1, 450 ms envelope, pre/post 10/15 ms, 50 mV sharpness gate, 10 cm side) and posts each tap to `/api/tap` from a background thread; heartbeat every 5 s. Processing per event 41–114 ms; server reply 3–25 ms. Moving about rejected at 11–13 mV. Tap 1 vs tap 2 disagreement mostly 0.4–4°, two double taps 32 and 35°.
- [Integration] Step 4 calibration, real phones: U1 13° (taps 18, 6, 17°), U2 270° (267, 265, 277°), each within 8° of its mean. Later double taps at 19° and 341° fell in U1's zone.
- [IoT] Step 5 selection and step 6 audio: simulated two-phone test (tones): `listener.wav` switched exactly at the logged times (2.0 / 4.0 / 6.0 s), 0 frames lost, per-phone files kept timing with 7 lost frames filled. Real session `recordings\session_20261212_212453\` (listener 1 min 56 s) checked by ear: switching works.
- [Sensing] Step 7: Chrome devicemotion at 59.9 Hz, values in 0.1 m/s² and 0.1 °/s steps. T100 (see workbook): motion responses land exactly on both taps (tap 1 = capture arrival − 551 ms), strength depends on the phone; microphone click arrival difference follows the air-path geometry (r = 0.96, residual ≤ 0.9 ms after a fixed 12.8 ms offset), loudness does not. Earlier informal run (13 taps, `logs\events_20261212_214319.jsonl`): far phones mostly read one 0.1 step.
- Files: code `C:\IoT\code\phone_link\`; event logs `phone_link\logs\events_*.jsonl`; puck logs `phone_link\logs\puck_*\` (raw npz, events.csv, taps.csv); recordings `phone_link\recordings\session_*\`; calibrations `phone_link\calibration.json`; T100 `C:\IoT\research\T100_phone_imu_sweep\`, analysis `code\analysis\phone_imu_sweep.py`.

### Decisions and reasons
- [IoT] **Phones join a web app by QR code** (no install), laptop server, all live data over WebSockets. **Tunnel mode** (cloudflared, real https, works on mobile data, no Chrome flag) as default, **local mode** (Chrome flag) as low-latency backup. Android only (only Android phones available).
- [IoT] Security: session token in the QR link (the tunnel address is public); dashboard, `/api/state`, `/api/tap` and `/qr.svg` laptop-only, decided by the absence of Cloudflare's headers because tunnel traffic arrives from 127.0.0.1; user names rendered with `textContent`.
- [Integration] Puck stays on USB to the laptop: Pico W wireless was judged too much effort for now (Pico 2 W is not an option – RP2350 register addresses/DREQs differ from the capture firmware). Future work: Pico W, angle computed on the puck, LED kept local.
- [Integration] **Bridge as its own process**: the puck keeps working without the server, a crash in one doesn't stop the other, cleaner device → hub story.
- [Integration] **The mic is switched before the LED moves** (the LED is the cue to speak): bridge posts the tap, server selects/switches and replies, LED glides on the reply or after a 300 ms timeout (`--ack-timeout`), logged as `server reply` / `server error` / `timeout`. Calibration taps get `led: false`. `--no-led` while the ring is unwired.
- [Integration] Calibration: 3 taps (any kind, real or simulated), one phone at a time, 20 s window, circular mean, redo if any tap is > 20° from the mean; saved per phone id. Angles live in the puck's measured frame, so a fixed direction bias (T099: +14 to +43° at 240–300°) cancels.
- [IoT] Selection: closest calibrated, online, responding phone within ±60° of the double tap, else nobody (LED only); held until the next double tap; every selection logged with the angle difference.
- [IoT] Audio: **every phone streams all the time** on its own socket, server plays only the selected one → switching is instant and never needs a remote mic restart. Jitter buffer 4 frames (80 ms) target, oldest dropped beyond 15 (300 ms); a 20 ms router paced by `perf_counter` writes `listener.wav`. No live playback yet (headphones uncharged) – recordings only.
- [Sensing] Movement-triggered recalibration rejected: calibration records the seat, not the phone's exact spot (10 cm at 50 cm ≈ 11°), and a pick-up can't be told from a seat change. Preferred direction (user): **calibration-free pairing** from taps the phones feel; **if unsure, keep the current pairing**. After T100: phone evidence must be combined with the puck angle and repetition, not used alone.
- [Sensing] Motion/clock timing cannot order phones (0.9 ms arrival difference vs 16.7 ms samples and tens of ms clock error); microphone click timing can, within a session, because each recording is a continuous sample-accurate timeline.

### Problems and how they were solved
- [IoT] Phone opened the link in its default browser, not Chrome → flag only applies in Chrome. `cloudflared` not found in the VS Code terminal after `winget install` → reload PATH in the session.
- [IoT] Round trips identical on both phones (640 ms) → `time.monotonic` quantisation on Windows → `perf_counter` for ping timing.
- [Integration] `localhost` on Windows tries IPv6 first (refused connections can cost ~2 s) → bridge and tunnel use 127.0.0.1.
- [IoT] Server bugs caught by local tests before handover: `log_event(app, kind, …)` clashed with a `kind` field (every tap crashed the server); aiohttp deprecates changing app state after start-up → runtime state in `app["rt"]`; 0° shown as 360° (rounding).
- [IoT] Dashboard showed nothing new → old page cached in the tab (Ctrl+F5).
- [IoT] Phone could open the audio socket before the mic was ready (empty mic info) → `micReady` flag.
- [IoT] Phones kept retrying with the mic on after the server stopped → end the session on close code 1001 or after 30 s without the server.
- [IoT] In tunnel mode each run has a new web address, and the browser keeps the phone id per address → every restart looks like new phones and calibrations are not reused (only local mode keeps them). Not fixed.
- [Sensing] Dashboard "× background" figure misleading: Chrome's 0.1 m/s² steps make the background ~0, so even far phones show ×20–60 → use peak and margin over the next phone.

### Open issues / next steps
- [Sensing] **T101**: 3 double taps per spot at steady strength, swap the phones' positions, U2's phone with the object out of its case, microphones recorded; then repeat **with background noise** (café noise from a speaker) – noise robustness decides whether mic timing is usable.
- [Sensing] If mic timing survives noise: learn the per-pair fixed offset (fit phone positions + offsets over the first taps using the puck angle) and watch clock drift over long sessions.
- [Performance/Scalability/Security] Tests still to run: selection accuracy (intended vs selected phone), local vs tunnel (round trip, audio delay, jitter, loss), latency breakdown (tap → capture 551 ms incl. 450 ms window → processing 41–114 ms → reply 3–25 ms → switch/LED), scalability with simulated phones (CPU, ~32 KB/s per phone), long-session stability.
- [Performance/Scalability/Security] Privacy for the report and any user study: all joined phones stream and are recorded continuously (per-phone files), audio passes through Cloudflare in tunnel mode, session token, retention of recordings.
- [IoT] Calibration lost between tunnel runs (new origin each run).
- [Integration] Wire the LED ring before filming; add live playback when headphones are charged; GitHub repo for code + data; 5-minute video outline drafted in chat (problem → overview → join/calibrate → double tap demo with recorded audio → edge cases → results → next steps).

## 2026-12-12 (late) – How to pick the phone closest to a tap: methods compared, motion-sensor strength chosen (T100 re-scored)

### What I worked on
- [IoT] Settled the selection design: **no phone calibration at all** - phones join, are put on the table, and on every double tap the phone closest to the tap streams. Question: how to tell which phone is closest.
- [DSP/technical] Re-scored T100 against the truly closest phone (not "a phone right next to the tap"), for four candidate methods.

### Results and data
- [DSP/technical] T100, 10 scorable spots (60° and 240° are equidistant ties): **motion strength scaled to each phone's own quiet level 9/10** (wrong at 210°); **microphone click timing 9/10** (wrong at 270°; per-pair offset learned from the taps as the midpoint of the largest and smallest arrival difference, 13.4 ms vs 12.8 ms from the geometric fit); motion-sensor timing (earliest phone) not possible; microphone loudness no separation. Numbers in the T100 entry; per-spot table `C:\IoT\research\T100_phone_imu_sweep\nearest_phone.csv`; code `analysis\phone_imu_sweep.py` (`nearest_phone()`).

### Decisions and reasons
- [IoT] **Select by motion-sensor strength.** Score per phone = best of accelerometer / gyroscope peak at the two tap times the puck measured, divided by that phone's own 99th-percentile quiet level (copes with phones that differ 4-8× and with a phone that only rocks). A clear winner (e.g. ≥ 2× its quiet level and ≥ 1.5× the runner-up - thresholds to set) becomes the live mic; when unclear, use each phone's direction learned from earlier confident picks (puck angle of those taps); otherwise keep the current phone, so a phone is always streaming. Reasons: 9/10 in T100, no set-up step, vibration unaffected by room noise (HERD's noisy-room use case).
- [IoT] Delay accepted: the server must wait for the phones' motion samples (200 ms batches + network), est. 0.2-0.5 s before the mic switch and the LED; fine because the puck is meant to slow conversation down. To measure once built.
- [DSP/technical] Methods tried and set aside: **motion timing** (near/far arrival difference < 1 ms vs 16.7 ms samples and tens-of-ms clock matching); **microphone loudness** (whole plank radiates the click, peaks near full scale; −2.8 to +4.7 dB, no pattern); **microphone timing** (works in quiet, 9/10, but needs a learned offset per phone pair that resets on stream restart, more phones = more offsets, untested in noise) - future work / possible second vote. The earlier calibration-tap pairing (Calibrate button, 3 taps) stays as a fallback mode for the demo.

### Open issues / next steps
- [IoT] Build the selection mode in `server.py` (live per-phone quiet level, scores at both tap times, learned directions, keep-current fallback; dashboard shows scores and why a phone was picked) and measure the added delay; smaller motion batches (e.g. 50 ms) if needed.
- [Sensing] T101 should now test this rule directly: closest-phone accuracy over 3 double taps per spot, phones swapped, with background noise; a third phone if one can be borrowed (neighbours get harder to separate).
- [Integration] LED ring wiring tomorrow (user).

## 2026-12-13 – Hearth: LED ring wired, motion selection built, HERD rebrand, LED modes + foot gesture (T101), voice glow, usage numbers, on-phone haptic filtering

### What I worked on
- [Integration] Wired the 24-LED ring into the frame, ran a diagnostic, recalibrated the LED direction (setup C20).
- [IoT] Built calibration-free speaker selection by phone motion-sensor strength (designed 12 Dec), then fixed two field problems (a locked-out phone; needing two double taps after putting a phone back down).
- [IoT] UI/UX: rebranded dashboard and phone page to HERD style (Figma file `NgfDFCjUuoGTiLtpLFnanF`), product named **Hearth** (was "the puck"), dark mode.
- [IoT] Explored NFC join instead of the QR code.
- [Integration] LED ring modes stepped by a double tap on one of Hearth's feet (gesture tested in **T101**), Balance pie, voice glow driven by a new speech-beat detector.
- [Performance/Scalability/Security] Extracted report numbers from all usage logs so far; read the coursework guide again to plan tests.
- [IoT] Privacy: phones now run the Ohm stone's filter themselves and send only a 1 kHz vibration signal instead of microphone audio (haptic mode, for the PS5 DualSense output).

### Results and data
- [Sensing] Diagnostic after wiring the ring: base counts 2068 / 2069 / 2073, max deviation 13 / 12 / 18 mV, 500 002 S/s, no FIFO overflow → nothing moved in the channels.
- [Integration] LED calibration: LED 19 points at 0°, numbering descends anticlockwise towards B → firmware `LED0_DEG` 240 → **285**, `LED_DIR` −1 (LED 11 at 120°, LED 3 at 240°); arc check at 0/120/240° OK. Recorded as C20 in `setup_register.json`.
- [IoT] Motion selection, replays of real sessions: after the quiet-level fix 9 right / 0 wrong (was 5 / 0); after the settle fix 38 vs 31 motion wins, the "tap twice" cases resolved. Simulated-phone scenarios all correct.
- [Integration] Foot gesture: **T101** (foot_vs_table) – see workbook entry; foot vs table separated with no overlap, walking misfires rejected by the sharpness gate.
- [DSP/technical] Speech-beat detector (`phone_link\beats.py`) on recordings: 4.4–4.9 beats/s in speech, 1.5–5.7 per minute in quiet, 0.4 % CPU.
- [Integration] Voice glow: first version (cancel + re-arm the Pico per update) cut rise latency 164–253 → 60–67 ms but had blind time; moved the animation onto the Pico (cap-2.0); cap-2.1 swapped the mapping after it felt jittery: largest width jump per frame 2.62 → 0.21 LEDs.
- [Performance/Scalability/Security] Usage numbers (all logs 12–13 Dec: 20 server sessions, 21 bridge sessions, ~1.9 h; `phone_link\logs\`):
  - Latency, tap 1 → mic switched and LED starts moving: median **684 ms** (IQR 668–712, max 1.68 s when a phone's motion stream stalled, n = 174) = 551 ms capture (fixed by the double-tap window + 450 ms envelope) + 91 ms direction processing (IQR 85–97, n = 372) + 43 ms server selection reply (IQR 28–67; includes 31 ms waiting for phone motion data; calibration mode was 9 ms); LED glide +404 ms. ~80 % of the delay is the gesture itself.
  - Selection, 174 motion-mode taps: motion 79 (45 %), kept current 56 (32 %), direction fallback 24 (14 %), no phone 15 (9 %); winning motion score median 8× quiet (range 2–66×); 42 phone pick-ups detected.
  - Detection: 631 triggers, 247 (39 %) rejected by the sharpness gate, 380 handled (332 double, 40 single, 8 foot gestures). Tap-1 vs tap-2 direction agreement median 2.8° (upper quartile > 18°). 54 / 332 double taps (16 %) have a gap of exactly 180 ms (the minimum) – suspicious.
  - Audio: 18 phone streams, 62 min: 0 frames lost on the network; 15.6 % dropped by the 300 ms jitter cap on 13 Dec, 0 % on 12 Dec. A steady 30 s stream through the server dropped nothing, so the cause is bursty arrival (phones or tunnel), not the server – unexplained.
  - Pico processing lag per event 11.1 ms median, ≤ 18.2 ms with the voice glow running. 7 puck-offline events in 1.9 h, 1 capture timeout (fixed by restart). 2 joins with a stale QR token rejected.
- [DSP/technical] Haptic mode checks (`code\phone_link\static\haptic_dsp.js`):
  - The stone filter alone is not "fundamental only": −1.4 dB at 250 Hz, −8.9 at 500 Hz, −20.7 at 1 kHz, −33.4 at 2 kHz, −41.7 at 3 kHz → speech band only turned down, hence the extra anti-alias + decimation.
  - Phone JS vs scipy on 2 min of `recordings\session_20261213_140649\U3_05c339.wav`: max difference 1 LSB (rounding); gate open on identical frames (3411 / 6000); beats 240 vs 240 from `beats.py`; 0.4 % of real time on the workspace CPU.
  - Data rate 2.9 kB/s per phone vs 32.6 kB/s raw (~11× less).
  - End to end (simulated phone + stand-in DualSense): 1500 / 1500 frames reached `listener.wav` in order and unchanged; output on channels 3–4 only; 86.3 % of output energy at 80–308 Hz, 0.15 % above 500 Hz. Headless Chrome with a fake mic ran the real phone page: 2.9 kB/s, no rejected frames.
  - Gain: phone speech through the stone's ×4 × 2.4 = ×9.6 peaks at 0.97–1.01 of full scale (13 Dec recordings) → stone gain kept unchanged.
- Files: firmware `code\pico\capture.py` cap-2.1 (backups `_backup_cap-1.7a`, `_backup_cap-1.9`, `_backup_cap-2.0`); `code\phone_link\server.py`, `puck_bridge.py`, `picolink.py`, `beats.py`, `haptic_out.py`, `static\{phone,dashboard}.html`, `static\hearth.css`, `static\haptic_dsp.js`, `static\fonts\` (Titillium Web + OFL); server backups `_backup_pl-1.1`, `_backup_pl-1.2`, `_backup_pl-1.3`; T101 `C:\IoT\Research\T101_foot_vs_table\`.

### Decisions and reasons
- [IoT] **Selection by motion strength, no calibration.** Score per phone = peak of max(|az − running median of 30 samples|, gyro) within ±100 ms of each predicted tap time, ÷ the phone's quiet level (95th percentile of the same statistic over 30 s, taps and moves excluded). Winner needs ≥ 2× quiet and ≥ 1.5× the runner-up; a lone voter ≥ 4×. Otherwise the learned direction (last 5 confident wins) within ±60°, else keep the current phone. First phone to join goes live. Motion batches every 100 ms. Moving phones excluded (≥ 15 busy samples in 1 s, gyro > 20 °/s or hp > 1 m/s²), back after 0.5 s settle + 0.2 s margin from the last busy sample; a phone with no motion data for 1.5 s is not waited for. CLI `--select motion|calibration`, `--win-ratio`, `--lead-ratio`, `--lone-ratio`, `--tap-lead`, `--tap-win`, `--wait`.
- [IoT] Branding: product name **Hearth**; dark mode for dashboard and phone page (user preference); no moving mic meter on the phone (distracting), static "Microphone on" line; "How it works" section removed; font Soho Gothic Pro if installed, Titillium Web fallback served locally; ink #1E1E1C / magenta #EC078D. Phone colours changed to LED-friendly hues (#EC078D, #22C7E8, #F5A623, #3DD068, #9D7BFF, #F2F2F0). HERD logo slot with a text fallback (Figma asset fetch was blocked).
- [IoT] NFC: a fixed NTAG sticker on Hearth opening the join page (user won't do more soldering or wiring). Server side not built – needs a fixed table key and a stable address (named tunnel / static domain).
- [Integration] **Hearth sits in the background**, so LED behaviours are optional modes stepped by a **double tap on one foot** (not the top, where the electronics are): 1 Quiet; 2 Confidence (arc width 384–1152 /256 LED from tap-1/tap-2 disagreement 3–20°); 3 Balance (pie of each phone's *time selected*, slices rotated to face each phone); 4 Voice (loudness → width, speech beats → soft brightness swells). Foot gesture = the same disc largest in both taps, geometric-mean largest/second ratio ≥ 2.15, tap-1 largest peak ≥ 300 mV (from T101). Ring shows the mode number for 1.5 s.
- [DSP/technical] Voice glow animated **on the Pico** (single-byte commands while armed: `~` beat, `a`–`p` width step) so it never cancels a capture; it freezes during capture. Mapping chosen by feel: beats → width was "jittery… aggressive", so loudness → width (eased) and beats → brightness (cap-2.1: beat +10, max 28, attack 80, fade 240, width ease 16).
- [IoT] **Haptic mode is now the default**: each phone runs the DEAF stone biquads (HPF 80 Hz + LPF ~308 Hz, firmware coefficients at 16 kHz), the DualSense rig's noise gate (12 dB, detector in the speech band), an 8th-order 400 Hz Butterworth anti-alias filter, and decimates to 1 kHz; it also sends its frame level, speech level and beat count (for mode 4). Laptop: ×9.6 gain + hard clip, upsample to 48 kHz, DualSense channels 3–4 (`haptic_out.py`, auto-detects the controller); `--audio raw` keeps the old mic stream for comparisons. Reasons: nothing above 500 Hz leaves the phone (privacy by design), ~11× less data, and it matches the Ohm stone's purpose (tactile cue for lip-reading). Cost: no intelligible audio for a hearing-aid route. Attribution: stone filter coefficients, the gate and the DualSense rig are prior HERD work; on-phone processing, decimation, transport, routing to the controller and evaluation are new.
- [Performance/Scalability/Security] Week-of-data run dropped: not required (module leader); two weeks of tap data across tap types already cover the data side. Tests chosen by the user.

### Problems and how they were solved
- [IoT] Server crash "No module named qrcode": `py` and `python` are different interpreters → `py -m pip install aiohttp qrcode`.
- [IoT] Phone couldn't resolve the trycloudflare hostname → resolved by the user (stale link / waiting).
- [IoT] U1's phone never won selection: its quiet level was inflated by unreported knocks (p99 → 0.7) → quiet level at the 95th percentile + lone-voter rule.
- [IoT] Two double taps needed after putting a phone back down: settle time too long → 0.5 s + 0.2 s from the last busy sample.
- [Integration] Bridge timeout "got 16628 of 24996 bytes": Pico stopped mid-transfer, fine on restart (user suspects LED current). Auto-recovery not built.
- [Integration] Hearth mode name wiped by every tap post → fixed on server and bridge. Port 8000 clashes from leftover test servers.
- [DSP/technical] Voice glow latency and blind time from cancel/re-arm → animation moved to the Pico.

### Open issues / next steps
- [Performance/Scalability/Security] Tests to run (user's choice): selection accuracy with ground truth + offline motion/direction/fused comparison; scalability with simulated phones (1–20); tunnel vs local Wi-Fi (also to explain the 15.6 % drop); beat detector vs hand-counted syllables; phone battery use; 20 slow + 20 fast double taps to check the 180 ms-gap cases.
- [IoT] Haptic mode: test with a real DualSense when available (`py -m pip install numpy scipy sounddevice`); privacy test with speech recognition (word error rate raw vs stone-filtered vs 1 kHz); phone → controller delay; phones must reload the page.
- [IoT] Memory sequence game as mode 5; NFC server side; bridge auto-recovery; export the HERD wordmark to `phone_link\static\herd_logo.svg`.
- [Performance/Scalability/Security] No study with participants without speaking to the module lead first (guide); privacy section for the report; update the video outline.
