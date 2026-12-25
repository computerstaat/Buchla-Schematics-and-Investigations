# Buchla 230 Triple Envelope Detector (1970)

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-230-triple-envelope-detector/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 4 sheets: open `buchla-230.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `230_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2300 (9-15-70, rev 4/71) and layout B2301; the folder also holds the 1974 version's drawings (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: 741 supply pins (+15 V and -15 V) and zero trim pins
No footprints are assigned. Not measured on a real module.
