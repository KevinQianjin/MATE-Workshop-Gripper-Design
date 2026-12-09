# Documentation index

[Project home](../README.md)

| Document | Purpose |
|---|---|
| [R3 assembly and calibration](r3_assembly.md) | Side-loading motor carrier, revised jaws, hardware and closing limits |
| [R3 build and validation](r3_build.md) | Rebuild, check, render and package the current repair |
| [R3 models and print list](../output/r3/README.md) | Current complete assembly and printable files |
| [R3 illustrated guide](../output/r3/R3_assembly_guide.pdf) | Current four-page assembly and calibration guide |
| [R2 inspection report](reviews/R2_mechanical_review.pdf) | Evidence of the original jaw contact and insertion faults |
| [R2 assembly and trial printing](assembly.md) | Servo and horn interfaces, fit checks, print settings, hardware, and assembly order |
| [R2 models and print list](../output/README.md) | Baseline STL quantities, part STEP files, trial parts, and naming conventions |
| [Arduino control](../firmware/README.md) | Uno R4 WiFi sketch, D9/D10 wiring, Serial Monitor commands, and endpoint calibration |
| [R2 build and delivery](build.md) | Baseline dependencies, script order, ZIP generation, and checksums |
| [R2 validation reports](validation.md) | What the baseline reports check and what still requires physical testing |
| [R2 PDF assembly guide](../output/assembly_and_print_guide.pdf) | Retained six-page baseline guide |
| [Hardware BOM](../BOM.csv) | Servos, metal horns, screws, nuts, and washers |
| [Changelog](../CHANGELOG.md) | Design revisions, firmware and repository maintenance history |
| [R1 baseline notes](../reference/README.md) | Evidence used for geometry-preservation and backlash comparisons |

## Directory responsibilities

- `output/r3/` contains the current R3 repair. The rest of `output/` retains the R2 baseline and its check results. Use STL for slicing and STEP for CAD inspection.
- `firmware/` contains the Uno R4 controller and host behavior tests; calibrate pulse endpoints on the actual mechanism.
- `scripts/`, `parameters.json` and `parameters_r3.json` support rebuilding. After changing the design, rerun the relevant checks.
- `upstream/` preserves the original project files pinned by `source_manifest.json`.
- `reference/` stores the R1 data used by `verify_revision.py` and the gear comparison plot.
- `dist/` and `work/` contain local generated files and are excluded from version control.

Current assembly instructions are maintained in [r3_assembly.md](r3_assembly.md).
