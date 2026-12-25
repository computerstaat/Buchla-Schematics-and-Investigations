# Buchla 232 Frequency Detector

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-232-frequency-detector/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 8 sheets: open `buchla-232.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `232_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2320, 2-20-72 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: the inputs of IC2 and IC13 are exchanged against the marks on the drawing (they would latch otherwise), C103 has no value there (2.2 nF simulated), Z2 is taken as 10 V, the photoresistor type is unknown, IC pin numbers.
No footprints are assigned. Not measured on a real module.
