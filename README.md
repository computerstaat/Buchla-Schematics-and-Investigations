# Buchla module documentation

Clean, complete redraws of original Buchla & Associates schematics, with theory of operation, clone PCB mapping and bench-debug records.

**Browse online:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/ (GitHub Pages)

| Module | Contents |
|---|---|
| [245/246 Sequential Voltage Source](246/) | Full pulser (B2460-2A) and sequencer (B2460-1A) redraws (SVG + PDF), how-it-works PDFs, Python pulser simulation |
| [296 Programmable Spectral Processor](296/) | SAModular 296s seven-sheet schematic set (SVG per sheet + PDF) |

## Layout
```
index.html            landing page
assets/               site.css, viewer.js (pan/zoom sheet viewer, no dependencies)
246/schematics/       full redraws: 246_pulser_full.svg, 246_sequencer_full.svg, 246_Full_Schematic.pdf
246/docs/             how-it-works and block-diagram PDFs
246/scans/            original scans the redraws were made from
246/simulation/       spice.py (small transient simulator), pulser.py (netlist), simfig.py
296/sheets/           sheet0–6.svg ; 296/296s_schematic_set.pdf
```

## Adding a module
Put its files in a new folder, add it to `tools/build_site.py` and run it or copy `296/index.html` and edit the sheet list.

## Conventions
Original designators are kept. Red flags are named nets (same name = connected). Crossing wires without a dot are not connected.
Sections marked *inferred* / *verify* were not traced pin-by-pin.

Original designs © Buchla & Associates. Source scans: Dave Brown (modularsynthesis.com). Redraws for study, building and repair.
