# Buchla 257 Dual Control Voltage Processor

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-257-dual-cv-processor/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project: open `buchla-257.kicad_pro`. Sheet 1 is the shared oscillator, clamp and supplies; sheets 2 and 3 are channels A and B |
| `schematics/` | The same three sheets as PDF and SVG |
| `docs/` | `257_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original drawing B 2570, 9-20-74 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files |

Inferred, not on the original: IC supply pins, IC3 for the output filter, the lower end of C101, and a separate lamp supply.
No footprints are assigned. Not yet measured on a real module.
