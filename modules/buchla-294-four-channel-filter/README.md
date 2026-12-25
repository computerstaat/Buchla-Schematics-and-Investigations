# Buchla 294 Four Channel Filter

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-294-four-channel-filter/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 4 sheets: open `buchla-294.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `294_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2940, 11-17-70, revised 5/71 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: R9 is hard to read (18k used). As drawn, the top band starts near 7 kHz, not 4 kHz; the values are kept as drawn. Which of the eight equal compensation pairs belongs to which amplifier is chosen here.
No footprints are assigned. Not measured on a real module.
