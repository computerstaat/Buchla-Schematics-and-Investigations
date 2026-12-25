# Buchla 204 Quad Locator (1970)

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-204-quad-locator/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 15 sheets: open `buchla-204.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `204_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing C2040, 9/9/70, and layout C2041-2 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: VR4 and R12 go to 0 V instead of +15 V; supplies of the ICs assumed; R315 may need another value, see the explanation.
No footprints are assigned. Not measured on a real module.
