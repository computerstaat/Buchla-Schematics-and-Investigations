# Buchla 295 Ten Channel Filter

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-295-ten-channel-filter/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 5 sheets: open `buchla-295.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `295_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2950A, 11-16-70, revised 1971 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: R40 (220k) is hard to read; R94, R95 and R96 are added numbers; IC pins are those of the 8 pin N5556V
No footprints are assigned. Not measured on a real module.
