# R3 assembly and closing repair

[Project home](../../README.md) · [Assembly instructions](../../docs/r3_assembly.md) · [Build and validation](../../docs/r3_build.md)

**R3 is retained as a baseline. Use the [R4 print inventory](../r4/README.md) and [R4 assembly guide](../../docs/r4_assembly.md) for the corrected mounting and cable access.**

R3 fixes the opening-servo installation path and makes the gripping faces meet before the upper jaw screw-hole areas. It is a CAD-checked prototype requiring physical fit and unloaded testing.

- [Complete assembly STEP](IPX896HV_2DOF_R3_assembly.step), including reference cover, servo-ear and jaw fasteners.
- [Individual STL files](stl/) and [individual STEP files](step/).
- [Illustrated assembly guide](R3_assembly_guide.pdf).
- [Hardware changes and assembly order](../../docs/r3_assembly.md).
- [Validation results](validation/r3_checks.json).

![R3 complete assembly](preview/assembly_open.png)

## What changed

- M01 now has a removable N03 side cover, two locating sleeves, and two M3 tie bolts. The servo, horn, and one-piece drive enter from the side.
- Four captive nut pockets allow the opening-servo screws to enter from the motor-body side.
- M07/M08 replace the original jaws. Their gripping faces extend inward; both original pivot positions and the material around their holes are retained.
- A fixed closing stop backs up the calibrated servo limit. The gripping faces meet before the stop and before the upper jaw bosses.
- M05/M06 have 3.2 mm through-bores for the specified M3 hardware. Their working gear rims and centers are unchanged.

## Main printed parts

There are **13 part types and 15 pieces**. Print `PRINT_2` files twice. `REF_` objects in the assembly are purchased/reference hardware and must not be printed.

| ID | Part | Quantity | R3 treatment |
|---|---|---:|---|
| M01 | Palm and main servo carrier | 1 | Side opening, stop, nut pockets and locating joint |
| N03 | Palm side cover | 1 | New removable cover |
| M07 | Left jaw | 1 | Replaces U01; inward gripping face |
| M08 | Right jaw | 1 | Replaces U02; inward gripping face |
| M02 | Driving gear and horn adapter | 1 | R2 file retained |
| M05 | Right gear link | 1 | Through-bore clearance corrected |
| M06 | Idler gear | 2 | Through-bore clearance corrected |
| U03 | Passive linkage | 2 | R2 file retained |
| M03 | Fixed base | 1 | R2 file retained |
| M04 | Rotating waist | 1 | R2 file retained |
| N01 | Yaw horn coupler | 1 | R2 file retained |
| N02 | Gripper-to-waist bridge | 1 | R2 file retained |
| U06 | Base side wall | 1 | R2 file retained |

The 11 individual STEP files cover modified and adapted parts. U03/U06 retain the upstream STL geometry; their installed solids are present in the complete assembly STEP.

## Upgrading an existing R2 print

Replace M01 and both jaws, and add N03: four required new printed pieces. Use the R3 M05 and M06 files, or accurately finish the existing three gear through-bores to 3.2 mm and check concentricity and free rotation. Do not enlarge their larger locating counterbores.

Add two M3 x 30 screws, two M3 plain nuts, and two M3 washers for the cover. Use four M3 x 16 screws at the jaw joints; the two M3 x 20 screws previously listed for passive-link-to-jaw joints are no longer the R3 selection. The [R3 hardware list](BOM_R3.csv) describes the changes to the baseline BOM.

## Print and fit

Start with a 0.4 mm nozzle, 0.2 mm layers, and 4–6 walls. Use locally solid material around the support joint, stop, shaft interface, and pivot rims. Inspect the support and jaw overhangs in the slicer; the supplied bed orientation is a starting point and may need support.

The cover has 6.0 mm locating sleeves in 6.4 mm recesses. Its mating faces should seat flat. Remove elephant foot and burrs before checking fit. Do not pull an incompatible cover or servo into place using the screws.

The servo reference remains provisional: body 40.5 x 21 mm, opening 41.1 x 21.6 mm, ear pitch 48.5 x 10 mm. Confirm the actual motor, connector, metal horn, and center screw. The side opening solves the modeled installation obstruction; it does not establish compatibility with a different servo variant.
