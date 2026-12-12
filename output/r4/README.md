# R4 printable gripper

[Assembly STEP](IPX896HV_2DOF_R4_assembly.step) · [Print files](stl/) · [Individual STEP files](step/) · [Hardware](BOM_R4.csv) · [Six-page guide](R4_assembly_guide.pdf) · [Checks](validation/r4_checks.json)

**Upgrading R3 requires four new pieces.** Replace M01 and N02 together. Replace M03 and swap the original U06 wall for M09. Keep the remaining nine part types and change the three fixed gear screws to M3 × 16.

![Assembled R4 gripper](preview/assembly_open.png)

## Print inventory

A complete set uses 13 STL files and 15 printed pieces. Print each file once except for the two marked PRINT_2. All dimensions are in millimetres. Objects prefixed REF_ in the assembly represent purchased hardware.

| Part | Quantity | R3 upgrade |
|---|---:|---|
| [M01 palm](stl/M01_palm_IPX896HV.stl) | 1 | Reprint with open gear access, real through-holes and captive nuts |
| [N02 bridge](stl/N02_gripper_to_waist_bridge.stl) | 1 | Reprint with the matching pattern and flat waist seating face |
| [M03 yaw base](stl/M03_base_IPX896HV.stl) | 1 | Reprint with a clear entry and nut slots |
| [M09 cable wall](stl/M09_cable_wall.stl) | 1 | Replace U06 with the bolted wall |
| [M02 driving gear](stl/M02_drive_gear_horn_adapter.stl) | 1 | Reuse |
| [M04 waist](stl/M04_original_waist_horn_interface.stl) | 1 | Reuse |
| [M05 right gear](stl/M05_right_gear_involute.stl) | 1 | Reuse |
| [M06 idler](stl/M06_small_gear_involute_PRINT_2.stl) | 2 | Reuse |
| [M07 left jaw](stl/M07_left_jaw_clearance.stl) | 1 | Reuse |
| [M08 right jaw](stl/M08_right_jaw_clearance.stl) | 1 | Reuse |
| [N01 yaw coupler](stl/N01_yaw_horn_coupler.stl) | 1 | Reuse |
| [N03 side cover](stl/N03_palm_side_cover.stl) | 1 | Reuse |
| [U03 passive link](stl/U03_linkage_PRINT_2.stl) | 2 | Reuse |

## Assembly details

- **M01 and N02** share four 2.9 mm holes on a 24 × 6.8 mm pattern above both idlers. Fit the four M2.5 × 14 screws before the jaws and long links.
- **M05 and M06** drop in from above after M02. Load their three locknuts before the motor, then use M3 × 16 screws and one 0.5 mm top washer per gear. Reserve M3 × 20 for the fixed passive links.
- **M09** uses two M3 × 16 screws with washers and nuts captured in M03. Each 12 mm arch opens at the bottom so a connector can stay outside.

[Follow the illustrated assembly order](../../docs/r4_assembly.md). The [complete R4 hardware list](BOM_R4.csv) supersedes earlier lists. The individual STEP models use their installed coordinates. The STL files use initial bed orientations for slicing.

The nominal opening-servo assembly and side cover cleared their insertion checks. The real GDW servo variant, horn, lead, print tolerances and loads still need a bench test. See [build and validation details](../../docs/r4_build.md).
