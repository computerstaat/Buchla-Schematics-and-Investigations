# Buchla 230A Triple Envelope Follower (1974)

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-230A-triple-envelope-follower/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 4 sheets: open `buchla-230A.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `230A_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2300A (10/4/74) and layout 2301A; the folder also holds the 1970 version's drawing (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: 4136 supply pins; C5 and R26 are from the layout drawing, not the schematic
No footprints are assigned. Not measured on a real module.
