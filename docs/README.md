# Documentation index

[Project home](../README.md)

| Document | Purpose |
|---|---|
| [R4 assembly and calibration](r4_assembly.md) | Installation sequence, cable routing, gear pivots and first powered test |
| [R4 models and print inventory](../output/r4/README.md) | All 15 pieces and the four replacements for an R3 upgrade |
| [R4 illustrated guide](../output/r4/R4_assembly_guide.pdf) | Six pages for the workshop |
| [R4 complete hardware list](../output/r4/BOM_R4.csv) | Current screws, nuts, washers, spacers and purchased components |
| [R4 build and validation](r4_build.md) | CAD reproduction, inspection results and downloadable pack contents |
| [R3 inspection report](reviews/R3_assembly_inspection.pdf) | Historical assembly faults. Follow the R4 guide for the final repair. |
| [R3 assembly and calibration](r3_assembly.md) | Side-loading motor carrier, revised jaws, hardware and closing limits |
| [R3 build and validation](r3_build.md) | Reproduce the earlier carrier revision |
| [R3 models and print list](../output/r3/README.md) | R3 baseline assembly and printable files |
| [R3 illustrated guide](../output/r3/R3_assembly_guide.pdf) | Earlier four-page assembly and calibration guide |
| [R2 inspection report](reviews/R2_mechanical_review.pdf) | Evidence of the original jaw contact and insertion faults |
| [R2 assembly and trial printing](assembly.md) | Servo and horn interfaces, fit checks, print settings, hardware, and assembly order |
| [R2 models and print list](../output/README.md) | Baseline STL quantities, part STEP files, trial parts, and naming conventions |
| [Arduino control](../firmware/README.md) | Uno R4 WiFi sketch, D9/D10 wiring, Serial Monitor commands, and endpoint calibration |
| [R2 build and delivery](build.md) | Baseline dependencies, script order, ZIP generation, and checksums |
| [R2 validation reports](validation.md) | What the baseline reports check and what still requires physical testing |
| [R2 PDF assembly guide](../output/assembly_and_print_guide.pdf) | Retained six-page baseline guide |
| [R2 hardware BOM](../BOM.csv) | Servos, metal horns, screws, nuts, and washers |
| [Changelog](../CHANGELOG.md) | Design revisions, firmware and repository maintenance history |
| [R1 baseline notes](../reference/README.md) | Evidence used for geometry-preservation and backlash comparisons |

## Directory responsibilities

- `output/r4/` contains the current gripper. The R3 baseline is in `output/r3/` and the R2 files remain under `output/`. Use STL for slicing and STEP for CAD inspection.
- `firmware/` contains the Uno R4 controller and host behavior tests. Calibrate pulse endpoints on the actual mechanism.
- `scripts/`, `parameters.json`, `parameters_r3.json` and `parameters_r4.json` support rebuilding. After changing the design, rerun the relevant checks.
- `upstream/` preserves the original project files pinned by `source_manifest.json`.
- `reference/` stores the R1 data used by `verify_revision.py` and the gear comparison plot.
- `dist/` and `work/` contain local generated files and are excluded from version control.

Current assembly instructions are maintained in [r4_assembly.md](r4_assembly.md).
