# R3 assembly: opening motor access and jaw clearance

**R3 baseline. Use the [R4 assembly guide](r4_assembly.md) for the current hardware and installation order.**

[Project home](../README.md) · [R3 models](../output/r3/README.md) · [Arduino control](../firmware/README.md)

R3 addresses the two reported mechanical faults: the jaws contacting each other's upper screw-hole areas before the fingers meet, and the opening motor/drive assembly having no usable insertion path through the closed R2 carrier.

## Prepare the parts

Use the [R3 print inventory](../output/r3/README.md#main-printed-parts). Do not combine the R2 one-piece palm with the R3 side cover. M07/M08 replace U01/U02; the extended gripping faces are integral to the new jaws and do not require separate printed pads.

Retain the [baseline BOM](../BOM.csv) for the base and linkage, applying the [R3 hardware changes](../output/r3/BOM_R3.csv). The cover uses two M3 x 30 socket-head screws, two 0.5 mm thick M3 washers (up to 7 mm OD), and two plain M3 nuts (5.5 mm across flats, approximately 2.4 mm thick). The four jaw joints use M3 x 16 screws, washers, locking nuts and the specified spacers. Modelled locking-nut height is 4 mm; verify the actual hardware.

Check the actual servo first. The reference opening is 41.1 x 21.6 mm for a 40.5 x 21 mm case. The mounting-ear pitch is provisionally 48.5 x 10 mm. Captive nuts locate the screws at that pitch; the old slots do not provide unrestricted adjustment with these nuts. Measure the case, ears, shaft position, connector, metal horn and center screw before committing to the full print.

## Opening module assembly

1. **Center the bare servo.** With the mechanism detached, command the configured center pulse using the [firmware guide](../firmware/README.md). Remove servo power before fitting the horn.
2. **Prepare the drive outside the carrier.** Fit the matching 25T metal horn to M02, using the specified opposed M3 holes at radius 9 mm and low button heads no larger than 5.7 mm diameter and 1.7 mm height. Fit the horn to the servo and secure it with the correct supplied center screw through M02's tool passage. Confirm screw tips clear the servo case. The R2 horn fit coupon remains applicable.
3. **Load the six plain nuts.** Put two nuts into the main support's cover-bolt slots before installing the idler gears. Put the four servo-ear nuts into their pockets on M01/N03. Slide each ear nut under the palm through the open side, then lower it into its pocket; do not attempt a straight insertion through the palm from above. Check that each nut sits flat and cannot turn.
4. **Load from the side.** With N03 removed, slide the servo–horn–M02 assembly into M01 along the open side. The shaft seats in the half-round support and the servo ears seat against the carrier. The supplied STEP shows a slightly open pose for assembly. Avoid the closing stop while positioning the drive arm.
5. **Close the support.** Slide N03 onto both locating sleeves and the shaft. Its mating face must seat flush against M01 without forcing the motor. Insert the two M3 x 30 cover screws and washers from the outside of N03 into the captive nuts. Tighten evenly without crushing the print.
6. **Fasten the servo ears.** Insert four M3 x 12 screws and washers from the motor-body side into the captive ear nuts. Check engagement and screw-tip clearance against the actual ear thickness. The driver approaches from beside the motor body, not through the palm above it.
7. **Install the gears and linkage.** Fit M05, both M06 gears, both U03 links and M07/M08 jaws using the R3 STEP. Preserve gear phase and all pivot positions. The M05/M06 through-bores are 3.2 mm; remaining nominal 3.05 mm moving bores may require accurate finishing to the actual smooth shank. Do not let threaded portions or tightened nuts clamp rotating joints.
8. **Install spacers and fasteners.** Use approximately 0.3 mm between each gear link and jaw, and 1.9 mm between each passive link and jaw. Put the jaw screw heads above the links and the washers/locking nuts below the jaws as shown in the STEP. Check actual axial play before tightening the locking nuts.
9. **Attach the opening module to the waist.** Follow the base/bridge portion of the [R2 assembly instructions](assembly.md#assembly-order). The N02 attachment and yaw hardware are retained. Keep cable bends and moving wire loops clear of the support and base.

![Side-cover assembly](../output/r3/preview/side_cover_exploded.png)

The removable cover also provides a removal path. Disconnect power, support the motor, remove the opening module from the waist if access requires it, remove the ear and cover screws, and slide off the cover before withdrawing the drive package. Remove idlers first if the cover nuts need to be replaced.

## Closing calibration

The new fingers meet before the upper screw-hole bosses. A fixed stop on M01 blocks additional drive-arm rotation at a nominal relative opening angle of 0.5 degrees. It is a backup travel stop, not the normal powered endpoint and not a verified torque-rated component.

The nominal CAD gripping faces meet at 2 degrees; actual contact changes with gear backlash, printer error, fasteners and any rubber lining. These values are relative mechanism angles, not absolute servo angles or Arduino command values.

1. With power removed, inspect the gears, spacers, screw ends, cover fit, and cables. Confirm unloaded movement through the usable range without forcing the servo gearbox.
2. Begin with a visibly open, unloaded mechanism and small pulse changes. Find the actual first contact of the gripping faces, then set the closed command so the servo does not continue driving into rigid contact.
3. Set the open endpoint from the observed mechanism. Do not exceed the checked 36-degree relative opening range based on the servo's much larger electrical travel.
4. Check both directions repeatedly. The jaw screw-hole rims, nut/washer envelopes and support must remain clear when the fingers approach each other.
5. Recalibrate after changing horns, gear phase, spacers, gripping-face lining or printed parts. Confirm operation with light objects before increasing load.

![Jaw contact correction](../output/r3/preview/jaw_contact_comparison.png)

## What the checks establish

The [R3 validation report](../output/r3/validation/r3_checks.json) records solid/mesh checks, nominal fastener clearances, side insertion and cover closure, nut/driver access, jaw contact under both gear contact limits, the fixed stop, sampled opening, and three yaw poses. Hardware threads are represented by envelopes.

The original R2 gear engagement results remain applicable to the working rims because R3 changes only the M05/M06 central through-bores. The R3 validator checks that the geometry outside those bores is unchanged and records hashes of its R2 inputs.

These are sampled rigid CAD checks. Actual servo fit, print tolerance, cable motion, gripping force, stop strength, durability and payload have not been physically verified.
