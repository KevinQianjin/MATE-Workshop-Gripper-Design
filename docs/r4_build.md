# Build and verify the R4 gripper

[Assembly guide](r4_assembly.md) · [R4 print list](../output/r4/README.md) · [CAD checks](../output/r4/validation/r4_checks.json) · [Complete hardware list](../output/r4/BOM_R4.csv)

## Reproduce the models

The [R4 dimensions](../parameters_r4.json) refer to the installed assembly in millimetres. The build uses the committed R2 and R3 geometry, the shared [servo dimensions](../parameters.json) and the [R3 carrier and jaw dimensions](../parameters_r3.json). Keep these inputs together. No baseline rebuild is needed.

Use a Python environment compatible with CadQuery 2.7.0. Run the following from the repository root with Python assertions enabled.

```sh
python -m pip install -r requirements.txt
python scripts/build_r4.py
python scripts/validate_r4.py
python scripts/render_r4.py
python scripts/make_r4_guide.py
python scripts/package_r4.py
```

The [build inventory](../output/r4/validation/build.json) records the source hashes, export hashes and quantities. The build writes the 146-solid assembly and 13 individual STEP files in installed coordinates. It places the four changed STL files on the print bed and copies the other nine R3 STLs unchanged.

## What passed

| Check | Result in the supplied R4 files |
|---|---|
| Export integrity | 13 closed, consistently wound STL meshes, 13 individual STEP files and an assembly of 15 printed pieces and 131 hardware references |
| Palm mounting | Four open bores through M01 and N02, with screw and driver access from the gear side |
| Installation | 685 sampled positions across 46 checks, including side entry of the opening motor with M02, vertical gear insertion, cover installation and pivot access |
| Gear screws | The left M3 × 16 tip clears the M02 flange by 2.03 mm. The two idler screws extend 0.57 mm beyond their modeled locknuts. |
| Jaw motion | 30 poses across nominal gear phase and both backlash limits. The original jaw bodies remain at least 5.0 mm apart at the sampled first-contact brackets. |
| Yaw | 19 poses from −45° to +45° in 5° increments |
| Lead exits | A 5 mm round routing gauge clears each arch in M09 by 3.5 mm |

The validator reads back the exported geometry and tests solid intersections using a 0.01 mm³ threshold. It checks the closing stop separately from the working range. Sampling cannot rule out contact between samples. The servo and horn are nominal envelopes. The hardware omits thread form and vendor center screws. Verify the real nut height, locking engagement, center screw, wire bend and strain relief, printed clearances and unloaded travel before applying any load. No payload rating has been tested.

## Distribution

The packager requires a passing report and compares its input and export hashes with the files on disk. It checks the CRC and contents of every archived file. Three archives are written to the local `dist/` folder.

| Archive | Contents |
|---|---|
| `R4_upgrade_from_R3.zip` | Four replacement STL files, the illustrated guide, full R4 hardware list and license information |
| `R4_print_pack.zip` | All 13 STL files for 15 pieces, the assembly STEP, guide, hardware list and license information |
| `IPX896HV_2DOF_R4.zip` | Complete project, including source, firmware, optional fit gauges, documentation, validation and retained baselines |

Run `sha256sum -c DELIVERY_SHA256SUMS.txt` in the project root or `sha256sum -c SHA256SUMS.txt` in `output/r4/` to check the corresponding files. The print packs contain only the parts for their stated build. The separate [fit gauges](../output/fit_checks/) are available in the full project.

## Earlier inspection

The [R3 installation review](reviews/R3_assembly_inspection.pdf) documents the original blockages. Its proposed hardware and installation sequence are historical. Use the [R4 guide](r4_assembly.md) and [R4 BOM](../output/r4/BOM_R4.csv) for the redesigned pockets, straight gear insertion and shorter screws.
