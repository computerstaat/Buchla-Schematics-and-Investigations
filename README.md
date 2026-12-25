# Buchla Schematics and Investigations

Clean, complete redraws of original Buchla & Associates schematics, with theory of operation, calculations, clone PCB mapping and bench notes,
made while building and repairing the modules.

**Browse online:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/ (GitHub Pages, zoomable schematic viewer)

## Modules
| Module | Folder |
|---|---|
| 245/246 Sequential Voltage Source | [`modules/buchla-246-sequential-voltage-source`](modules/buchla-246-sequential-voltage-source/) |
| 296 Programmable Spectral Processor (SAModular 296s) | [`modules/buchla-296-spectral-processor`](modules/buchla-296-spectral-processor/) |
| 258 Dual Oscillator | [`modules/buchla-258-dual-oscillator`](modules/buchla-258-dual-oscillator/) |
| 259 Complex Waveform Generator | [`modules/buchla-259-complex-waveform-generator`](modules/buchla-259-complex-waveform-generator/) |

### 200 series KiCad redraws
KiCad 7 projects drawn from the original scans, each with an explanation PDF and a simulation. Parts that are uncertain have a red `?1`, `?2`
on the sheet and a "NOT SURE" list. None have been measured on a real module. Read the warnings in the READMEs of the 215A, 215E, 216, 217, 218 and 276.

| Module | Folder |
|---|---|
| 204 Quad Locator (1970) | [`modules/buchla-204-quad-locator`](modules/buchla-204-quad-locator/) |
| 204A Quad Spatial Director | [`modules/buchla-204A-spatial-director`](modules/buchla-204A-spatial-director/) |
| 205 Matrix Mixer | [`modules/buchla-205-matrix-mixer`](modules/buchla-205-matrix-mixer/) |
| 206 Dual Mixer | [`modules/buchla-206-dual-mixer`](modules/buchla-206-dual-mixer/) |
| 207 Mixer / Preamplifier | [`modules/buchla-207-mixer-preamp`](modules/buchla-207-mixer-preamp/) |
| 208 Programmable Sound Source | [`modules/buchla-208-programmable-sound-source`](modules/buchla-208-programmable-sound-source/) |
| 215A Power Supply | [`modules/buchla-215A-power-supply`](modules/buchla-215A-power-supply/) |
| 215E Power Supply | [`modules/buchla-215E-power-supply`](modules/buchla-215E-power-supply/) |
| 216 Keyboard | [`modules/buchla-216-keyboard`](modules/buchla-216-keyboard/) |
| 217 Keyboard | [`modules/buchla-217-keyboard`](modules/buchla-217-keyboard/) |
| 218 Keyboard | [`modules/buchla-218-keyboard`](modules/buchla-218-keyboard/) |
| 227 System Interface | [`modules/buchla-227-system-interface`](modules/buchla-227-system-interface/) |
| 230 Triple Envelope Detector (1970) | [`modules/buchla-230-triple-envelope-detector`](modules/buchla-230-triple-envelope-detector/) |
| 230A Triple Envelope Follower (1974) | [`modules/buchla-230A-triple-envelope-follower`](modules/buchla-230A-triple-envelope-follower/) |
| 232 Frequency Detector | [`modules/buchla-232-frequency-detector`](modules/buchla-232-frequency-detector/) |
| 237 Keyboard | [`modules/buchla-237-keyboard`](modules/buchla-237-keyboard/) |
| 242 Programmable Pulser | [`modules/buchla-242-programmable-pulser`](modules/buchla-242-programmable-pulser/) |
| 256 Dual Control Voltage Adder | [`modules/buchla-256-dual-cv-adder`](modules/buchla-256-dual-cv-adder/) |
| 257 Dual Control Voltage Processor | [`modules/buchla-257-dual-cv-processor`](modules/buchla-257-dual-cv-processor/) |
| 264 Quad Sample and Hold / Polyphonic Adaptor | [`modules/buchla-264-quad-sample-hold`](modules/buchla-264-quad-sample-hold/) |
| 265 Source of Uncertainty | [`modules/buchla-265-source-of-uncertainty`](modules/buchla-265-source-of-uncertainty/) |
| 266 Source of Uncertainty | [`modules/buchla-266-source-of-uncertainty`](modules/buchla-266-source-of-uncertainty/) |
| 270A Quad Preamp | [`modules/buchla-270-quad-preamp`](modules/buchla-270-quad-preamp/) |
| 276 EEG Signal Conditioner | [`modules/buchla-276-eeg-signal-conditioner`](modules/buchla-276-eeg-signal-conditioner/) |
| 280A Quad Envelope Generator (B2800A) | [`modules/buchla-280A-quad-envelope-generator`](modules/buchla-280A-quad-envelope-generator/) |
| 280B Quad Envelope Generator (B2800B) | [`modules/buchla-280B-quad-envelope-generator`](modules/buchla-280B-quad-envelope-generator/) |
| 281 Quad Function Generator (281A) | [`modules/buchla-281-function-generator`](modules/buchla-281-function-generator/) |
| 284 Quad Envelope Generator | [`modules/buchla-284-envelope-generator`](modules/buchla-284-envelope-generator/) |
| 285 Frequency Shifter / Balanced Modulator | [`modules/buchla-285-frequency-shifter`](modules/buchla-285-frequency-shifter/) |
| 291 Dual Bandpass Filter | [`modules/buchla-291-bandpass-filter`](modules/buchla-291-bandpass-filter/) |
| 292 Lopass Filter (1970) | [`modules/buchla-292-lopass-filter`](modules/buchla-292-lopass-filter/) |
| 292B Quad Lopass Gate | [`modules/buchla-292B-lopass-gate`](modules/buchla-292B-lopass-gate/) |
| 292C Quad Lopass Gate | [`modules/buchla-292C-lopass-gate`](modules/buchla-292C-lopass-gate/) |
| 294 Four Channel Filter | [`modules/buchla-294-four-channel-filter`](modules/buchla-294-four-channel-filter/) |
| 295 Ten Channel Filter | [`modules/buchla-295-ten-channel-filter`](modules/buchla-295-ten-channel-filter/) |

Each module folder is self-contained (`schematics/`, `docs/`, plus `scans/`, `simulation/` or `analysis/`) and has its own README.

## Site
`index.html` and `assets/` (site.css, viewer.js: pan/zoom viewer, no dependencies). Pages are generated by `tools/build_site.py`;
to add a module, create `modules/<name>/`, add it to that script and run `python3 tools/build_site.py`.
KiCad modules are found automatically: copy them in with `python3 tools/import_kicad_module.py <folder>`, then run `build_site.py`.

## Conventions
Original designators are kept. Red flags are named nets (same name = connected); crossing wires without a dot are not connected.
Sections marked *inferred* / *verify* were not traced pin-by-pin.

Original designs © Buchla & Associates. Source scans: Dave Brown (modularsynthesis.com) and fluxmonkey.com. Redraws for study, building and repair.
