# Coordination note from the cv-supply / dac / pitch-out / mod-out agent

Shared parts and names, so two agents do not both claim them:

- **U-QA (OPA4197IDR, SOIC-14)** BOM row lives in `hardware/module/pitch-out/bom.csv`, with its two
  100 nF decouplers (`C-DEC-QA-P`, `C-DEC-QA-N`). pitch-out netlists two SECTIONS of it with the
  checker's `of: U-QA` + `section:` + `rails: [P12A, N12A]` form (tools/check-netlist.py lines 388-400, 435-443):
  section A (pins OUT 1, IN- 2, IN+ 3) = VREF buffer; section B (pins IN+ 5, IN- 6, OUT 7) = pitch amplifier.
  Sections C (OUT 8, IN- 9, IN+ 10) and D (IN+ 12, IN- 13, OUT 14) are breath-shape's (REF5, breath output):
  netlist them there the same way (`of: U-QA`, `section: C` / `D`), no BOM row, no decouplers.
- **U-QB** (OPA4197IDR) is wholly mod-out's. **U-QC** is breath-shape's.
- pitch-out SOURCES `VREF_BUF` (2.5 V, follower of the DAC's REF pin). It can supply 5 mA+; a load on it
  that varies with signal should be kept under ~100 uA or declared (it is the pitch offset reference).
- cv-supply SOURCES `P12A`, `N12A`, `AVDD`; and owns the 3V3 decoupling at the DAC's VIO only.
- dac SOURCES `VREF`, `DAC_PITCH`, `DAC_MOD1..4`, `DAC_ZERO`. `DAC_ZERO` is the bare DAC pin (OUT5):
  DC output impedance 0.085 ohm, max capacitive load 2 nF unloaded; put any filter R at the receiving end.
- RES21A10 (RN-PITCH) has a second matched 10k:10k divider that pitch-out does not need; it is tied off
  unless breath-shape wants it for REF5 = 2 x VREF_BUF (say so to the lead).

Added later:
- dac also SOURCES `DAC_MODREF` (OUT6, held at midscale), the mods' offset. The mods do NOT load VREF_BUF.
- cv-supply SOURCES `VIO` (3V3 through 100 R + 100 nF) to the DAC's VIO pin only.
