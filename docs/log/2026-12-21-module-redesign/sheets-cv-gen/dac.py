from draw import Draw
from common import *
D = Draw("hardware/module/dac", "A4", "DAC80508 (hardware/module/dac)", "ADR 0019, ADR 0032 - the CV board's converter: eight 16-bit outputs, its own 2.5 V reference",
         {"GND": "GND", "AVDD": "+5V", "VIO": "+3V3"})
D.part("U-DAC", "woody:DAC80508xRTE", (58, 34), footprint="woody:Texas_RTE0016D_WQFN-16-1EP_3x3mm_P0.5mm_EP0.8x0.8mm",
       pins={"REF": 1, "OUT0": 2, "OUT1": 3, "OUT2": 4, "OUT3": 5, "GND": 6, "VDD": 7, "OUT4": 8, "OUT5": 9, "OUT6": 10, "OUT7": 11,
             "CS": [12, "~{CS}"], "SCLK": 13, "SDI": 14, "SDO": [15, "SDO/ALARM"], "VIO": 16, "PAD": [17, "EP"]},
       pins_source="datasheets/analog/TI-DAC80508.pdf p.5, RTE (WQFN-16) pin functions: REF 1, OUT0-OUT3 2-5, GND 6, VDD 7, OUT4-OUT7 8-11, CS 12, SCLK 13, SDI 14, SDO 15, VIO 16, thermal pad")
passive(D, "C-DEC-AVDD", (66, 23.5))
passive(D, "C-BULK-AVDD", (74, 23.5))
passive(D, "C-REF", (46, 47.5))
# SPI in, from the left
for pin, net in (("CS", "CS_B"), ("SCLK", "SCLK_B"), ("SDI", "MOSI_B")):
    D.port(net, f"U-DAC.{pin}", "left", 12)
# outputs, to the right
for i, net in enumerate(("DAC_PITCH", "DAC_MOD1", "DAC_MOD2", "DAC_MOD3", "DAC_MOD4", "DAC_ZERO", "DAC_MODREF")):
    D.port(net, f"U-DAC.OUT{i}", "right", 14)
# reference
D.wire("U-DAC.REF", (46, 35), "C-REF.1")
D.wire((46, 44), (78, 44))
D.label("VREF", (78, 44), "right")
# supply and its decouplers at pin 7
D.wire("U-DAC.VDD", (59, 22), "C-DEC-AVDD.1", "C-BULK-AVDD.1")
D.ps("AVDD", (59, 22))
D.wire("U-DAC.VIO", (57, 25), (53, 25))
D.ps("VIO", (53, 25))
# the rails' ports
for k, (net, y) in enumerate((("AVDD", 14), ("VIO", 19), ("GND", 24))):
    D.wire((12, y), (18, y))
    D.label(net, (12, y), "left")
    D.ps(net, (18, y))
D.note(8, 9, "RAILS IN (cv-supply; GND is the module's one ground)")
D.note(34, 20, "SPI mode 1, 24-bit frames, no LDAC, no readback.\nThe M variant: every output at midscale from reset.")
D.note(86, 30, "OUT0 pitch\nOUT1-OUT4 mods 1-4\nOUT5 the breath receiver's zero\nOUT6 the mods' reference tap\nOUT7 spare (no copper beyond the pad)")
D.note(62, 14, "C-DEC-AVDD and C-BULK-AVDD at pin 7")
D.note(50, 50, "C-REF at pin 1: the internal 2.5 V reference's\nown capacitor. VREF is the REF pin itself.")
D.emit(flags_at=(8, 40))
