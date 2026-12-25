# Buchla 207 Mixer / Preamplifier

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-207-mixer-preamp/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 5 sheets: open `buchla-207.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `207_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2070, 5/25/78 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: IC supply pins, switch contact positions and the photoresistor behaviour (the drawing gives no type). R82 is used twice on the drawing: the 120k at the left output is R182 here.
No footprints are assigned. Not measured on a real module.
