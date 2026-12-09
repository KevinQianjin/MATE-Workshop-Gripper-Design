# MATE Workshop Gripper Design

A 3D-printable gripper with **opening/closing and horizontal yaw**. The current design is **R3**, which corrects jaw contact at the upper screw-hole areas and provides a side-loading opening-servo mount.

[Current R3 models](output/r3/README.md) · [Assembly instructions](docs/r3_assembly.md) · [Illustrated guide](output/r3/R3_assembly_guide.pdf) · [Arduino control](firmware/README.md)

![R3 two-axis gripper](output/r3/preview/assembly_open.png)

## Start here

| What you need | File or guide |
|---|---|
| Inspect the corrected mechanism | [R3 complete assembly STEP](output/r3/IPX896HV_2DOF_R3_assembly.step) |
| Print the parts | [13 part types, 15 pieces](output/r3/README.md#main-printed-parts) |
| Install the opening motor | [Side-cover assembly sequence](docs/r3_assembly.md#opening-module-assembly) |
| Upgrade existing R2 prints | [Replacement list](output/r3/README.md#upgrading-an-existing-r2-print) |
| Prepare fasteners | [Baseline BOM](BOM.csv) and [R3 hardware changes](output/r3/BOM_R3.csv) |
| Control the servos | [Uno R4 WiFi sketch](firmware/README.md): D9 yaw, D10 open/close |
| Rebuild, check or package R3 | [R3 build guide](docs/r3_build.md) |

## R3 corrections

- A removable, located side cover allows the servo, metal horn and drive to enter the carrier from the side.
- Captive motor-mount nuts allow screw access from beside the motor body.
- Revised jaw tips meet before the upper pivot bosses; the pivot positions and link lengths are retained.
- A closing stop backs up the calibrated servo limit. M05/M06 through-bores now clear the specified M3 hardware.

The [inspection report](docs/reviews/R2_mechanical_review.pdf) documents the original faults. New checks include installation paths, actual-size fastener envelopes and closing contact under both gear backlash limits. Results are in [R3 validation](output/r3/validation/r3_checks.json).

**Physical fit and load capacity remain unverified.** Both servos are provisionally GDW IPX896HV. Measure the actual motor, horn and fasteners, trial-fit the prints, and calibrate unloaded travel before use. CAD checks do not establish printed strength or a payload rating.

## Repository layout

```text
output/r3/              Current R3 assembly, printable parts, guide and checks
output/                 Retained R2 baseline models and gear checks
docs/                   R3 instructions and earlier design documentation
firmware/               Uno R4 WiFi controller, wiring and calibration
scripts/                R2 baseline and R3 repair build/check workflows
reference/              R1 comparison data
upstream/               Pinned original GitHub files and license
parameters_r3.json      R3 support joint, gripping faces and stop settings
parameters.json         Shared servo dimensions and R2 linkage/gear settings
```

Generated ZIPs are stored in the ignored `dist/` directory. Local scratch files are stored in the ignored `work/` directory. Use [R3 build instructions](docs/r3_build.md) for the current delivery; [R2 documentation](docs/assembly.md) is retained as baseline reference.

## Source and license

Based on [vshreyas121-code/6-dof-robotic-arm](https://github.com/vshreyas121-code/6-dof-robotic-arm), pinned to `258d1893ba1b8b49e87baa79da462680fd53681b`. The upstream MIT license and source hashes are retained.

See [LICENSE](LICENSE), [NOTICE.txt](NOTICE.txt), [source manifest](source_manifest.json), and [changelog](CHANGELOG.md).
