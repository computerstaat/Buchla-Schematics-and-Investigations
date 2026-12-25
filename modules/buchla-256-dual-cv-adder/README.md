# Buchla 256 Dual Control Voltage Adder

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-256-dual-cv-adder/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 1 sheet: open `buchla-256.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `256_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2560 (9/27/70, rev 4/71) and B2561 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: 741 supply pins; the wiring of the four .01 uF capacitors.
No footprints are assigned. Not measured on a real module.
