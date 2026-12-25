# Buchla 285 Frequency Shifter / Balanced Modulator

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-285-frequency-shifter/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 7 sheets: open `buchla-285.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `285_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2850-1A, B2850-2A and B2850-3, 1971 to 1973 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: select resistors R301 and R302 (placeholders), numbering of the three boards
No footprints are assigned. Not measured on a real module.
