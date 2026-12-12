# R4 assembly and calibration

[Print files](../output/r4/README.md) · [Hardware list](../output/r4/BOM_R4.csv) · [Illustrated PDF](../output/r4/R4_assembly_guide.pdf) · [Controller](../firmware/README.md)

## Before you print

![R4 gripper](../output/r4/preview/assembly_open.png)

**Choose the right set.** A new build uses the 13 STL files in output/r4/stl. Print M06 and U03 twice each for 15 pieces total. For an R3 upgrade, reprint M01, N02 and M03, and replace U06 with M09. Keep N03, the gears, both jaws and the other R3 parts. Use the R4 hardware list.

**Measure the two servos.** The IPX896HV reference uses a 40.5 x 21 mm case, a 41.1 x 21.6 mm opening, a shaft axis 10.5 mm from the short end and an ear pitch of 48.5 x 10 mm. Verify the ear heights, shaft and cable against your units. The two supplied drawings differ. Try the F01 and F02 gauges in output/fit_checks before committing to the print.

**Check the horns.** Use a compatible 25T metal horn up to 24 mm in diameter with opposed tapped M3 holes at a 9 mm radius. The model uses four low M3 x 6 buttons per horn. Limit heads to 5.7 mm diameter and 1.7 mm height. Nominal side clearance at M02 is only 0.15 mm. Confirm the center screw and tip clearances on the actual horn.

**Prepare the prints.** Start with a 0.4 mm nozzle, 0.2 mm layers and 4-6 walls. Inspect overhangs and support the carrier and pockets where needed. Remove burrs and support material. Test moving bores on the intended smooth shanks and finish accurately if undersized. Confirm the nuts enter and stay seated.

## 1. Fit the yaw servo and cable wall

![M03 and M09](../output/r4/preview/yaw_wall.png)

**Center the bare servos.** Use the controller instructions with both mechanisms detached. Disconnect servo power before fitting horns. Work with M09 off and the yaw horn removed. Drop two 5.5 mm AF plain M3 nuts into the slots on top of M03. AF means across flats.

**Slide the servo into M03.** Seat the ears against the underside of the top plate. Fit four M3 x 16 screws from above with a washer under each head and a washer and plain nut below each ear. Reach the far nuts through the open wall first.

**Route the lead.** Choose the nearer of the two 12 mm wide arches in M09. Lay the cable in the open edge so the connector stays outside. Allow room for the actual strain relief and bend. Push M09 into place and fit two recessed M3 x 16 screws with washers from outside. Stop if the wire is pinched.

**Prepare the yaw rotor.** Secure the horn to N01 with the recessed buttons. Attach M04 with four M3 x 12 screws and washers from inside the open waist, using plain nuts under N01. Lower the rotor onto the spline and tighten the supplied center screw through the waist. Confirm free rotation and secure M03 to the platform.

## 2. Load the opening servo and close N03

![Side loading](../output/r4/preview/motor_access.png)

**Load the three gear locknuts first.** With the motor out, turn M01 over. Slide three 4 mm high M3 locking nuts under the palm and seat them in the hex pockets below M05 and both M06 axes. Put the metal thread toward the gears and the locking collar toward the motor. Hold them in place during handling.

**Load six plain nuts.** Place two plain M3 nuts into the cover slots from above. Slide the four ear nuts under the palm from the open side and lower them into the pockets on M01 and N03. Verify the flats are engaged. Access becomes restricted after the motor and gears are fitted.

**Install M02 outside the frame.** Slide the low buttons radially between the flange and gear, line them up with the horn and tighten with a short hex key. Fit the horn to the centered servo and secure the supplied center screw through M02. Use the slightly open STEP pose for alignment.

**Slide in the package.** Keep the drive arm clear of the stop. Insert the motor, horn and M02 together from the open side. Seat N03 flush on both 6 mm locating sleeves. Add two M3 x 30 screws with washers from outside the cover. Fit four M3 x 12 screws with washers from the motor-body side to secure the ears.

## 3. Fit the gears and check the pivots

![Gear insertion](../output/r4/preview/gear_drop.png)

**Start with M05.** M02 is already on the servo. Match the arm and tooth positions to the assembly STEP. Lower the right-hand M05 gear onto its fixed boss before adding the smaller gears. Installing M05 last can catch an idler tooth.

**Lower M06 vertically.** Fit the idler next to M02 first, then the second idler next to M05. The relieved rear wall gives both gears a straight path. Keep the teeth aligned. A gear should sit fully down without force.

**Use three M3 x 16 screws.** Fit one 0.5 mm washer under each head and tighten into the captive locking nut below. Omit lower washers at these three pockets. The left screw tip clears the M02 flange by about 2.03 mm in CAD. A 20 mm screw here would hit the flange.

**Check free motion.** Confirm the thread passes the locking collar and each pivot still turns with a little endplay. Use M3 x 20 only at the two fixed passive-link pivots. Inspect any binding with power off. Avoid forcing the servo gearbox.

## 4. Attach the palm, links and jaws

![Bridge attachment](../output/r4/preview/bridge_mount.png)

**Mount N02 to M04 first.** Seat N02 on the angled waist face. Insert four M5 x 25 screws into the counterbores with 9 mm OD washers and nuts inside M04. Seat the heads completely before bringing the palm to N02.

**Attach M01.** With the jaws and long links still off, align the four holes above the gears. Insert four M2.5 x 14 screws from the gear side, using 0.5 mm front washers, 0.4 mm rear washers and plain nuts behind N02. Tighten evenly and check free gear movement.

**Add the jaws from below.** Fit M07 and M08 to the gear arms with 0.3 mm spacers. Lower U03 links onto 0.3 mm spacers at the fixed pivots and use 1.9 mm spacers at their jaw ends. Use M3 x 20 at the two fixed pivots and M3 x 16 at all four jaw joints. Fit washers above and below and use locking nuts. Preserve endplay.

**Calibrate unloaded.** D9 controls yaw and D10 controls opening. Start visibly open and approach first finger contact in small steps. Set limits before the motor pushes against rigid contact. The 0.5 degree backup stop, 2 degree nominal contact and 36 degree opening are relative mechanism angles. Calibrate the actual pulse endpoints. Check the cable loop throughout yaw before testing any load.
