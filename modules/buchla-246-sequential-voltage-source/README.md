# Buchla 245/246 Sequential Voltage Source

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-246-sequential-voltage-source/

| Folder | Contents |
|---|---|
| `schematics/` | Complete redraws: `246_pulser_full.svg` (B2460-2A), `246_sequencer_full.svg` (B2460-1A), both in `246_Full_Schematic.pdf` (11×17) |
| `docs/` | `246_Pulser_How_It_Works.pdf`, `246_Sequencer_How_It_Works.pdf`, and simplified block-diagram PDFs |
| `scans/` | Original Buchla scans the redraws were made from (Dave Brown) |
| `simulation/` | `spice.py` (small transient circuit simulator), `pulser.py` (pulser netlist), `simfig.py` (makes `pulser_sim_waveforms.png`) |

Clone PCB mapping (246 BOM Rev 1.0) is in the schematic title blocks and the how-it-works PDFs.
Pulser repair on this build: solder bridge on PCB1 header PLD1 between pin 1 (expo base) and the pin below it.
