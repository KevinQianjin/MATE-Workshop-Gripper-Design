# MATE Workshop Gripper Design

A 3D-printable gripper with two degrees of freedom. One servo opens and closes the jaws. The other provides horizontal yaw. The current mechanical revision is **R4**.

[Print R4](output/r4/README.md) · [Assembly STEP](output/r4/IPX896HV_2DOF_R4_assembly.step) · [Illustrated PDF](output/r4/R4_assembly_guide.pdf) · [Assembly order](docs/r4_assembly.md) · [Hardware list](output/r4/BOM_R4.csv) · [Arduino control](firmware/README.md)

![R4 two-axis gripper](output/r4/preview/assembly_open.png)

## Getting started

| Task | Use |
|---|---|
| Build from scratch | [13 STL files](output/r4/stl/) for 15 pieces. Print M06 and U03 twice. |
| Upgrade an R3 print | [Replace M01, N02, M03 and U06](output/r4/README.md#print-inventory). The new wall is M09. |
| Choose fasteners | [Complete R4 BOM](output/r4/BOM_R4.csv). The three fixed gears now use M3 × 16 screws. |
| Check the motor and horn | [Servo and horn fit gauges](output/fit_checks/) and [measurements](docs/r4_assembly.md#before-you-print) |
| Run the Arduino Uno R4 WiFi | [Wiring, commands and calibration](firmware/README.md) for D9 yaw and D10 opening |
| Inspect the design | [Assembly validation](output/r4/validation/r4_checks.json) and [build instructions](docs/r4_build.md) |

## R4 mechanical repairs

The [R3 inspection](docs/reviews/R3_assembly_inspection.pdf) found blocked mounting holes, screw and gear interference, and an inaccessible cable route. R4 puts all four palm screws above the gears and gives them solid seats. The gears now drop into place from above. Captive locking nuts and shorter screws clear the drive flange. The yaw base has a clear servo entrance and a removable bolted wall with two cable exits.

The [R4 assembly guide](docs/r4_assembly.md) gives the order for loading nuts, fitting the motor and gears, attaching the palm and installing the jaws. The 146-solid STEP includes the modeled screws, washers, nuts and spacers. Check the actual servo, horn and cable before printing the full set. The CAD checks do not establish physical fit, strength or payload.

## Project files

- [R4](output/r4/) contains the current models, hardware list, illustrations and checks. The older [R3](output/r3/) and [R2](output/) files are retained as build inputs and design history.
- [Documentation](docs/README.md), [scripts](scripts/), [R4 dimensions](parameters_r4.json) and [firmware](firmware/) support assembly and reproduction.
- [Upstream](upstream/) preserves the MIT-licensed source from [vshreyas121-code/6-dof-robotic-arm](https://github.com/vshreyas121-code/6-dof-robotic-arm), pinned at 258d1893ba1b8b49e87baa79da462680fd53681b.

[License](LICENSE) · [Notice](NOTICE.txt) · [Source manifest](source_manifest.json) · [Changelog](CHANGELOG.md)
