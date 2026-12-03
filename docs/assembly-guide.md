# Assembly guide (numbered)

Print and test-fit one segment first ([printing-and-tolerances.md](printing-and-tolerances.md)). Part files are in
`cad/stl/`. Quantities for each configuration are in `bom/`. The modular build sequence is animated in
`animations/modular_assembly.gif`; exploded views are in `renders/*_exploded.png`.

![Exploded medium arm](../renders/medium_exploded.png)

## A. Base and drives

1. Fit the rubber feet to the `base_tray`. Put the ballast (optional) in the centre pocket.
2. Screw the three `motor_mount_nema17` brackets to the floor at 90 / 210 / 330 deg, 71 mm from the centre (layout:
   `renders/base_internals.png`). Bolt a NEMA 17 to each with 4 x M3 x 8.
3. Push a `motor_spool` onto each D-shaft, hub toward the motor, and tighten the M3 grub screw on the flat.
4. Assemble three tensioners. Put a 623ZZ bearing on an M3 x 20 bolt in the `tensioner_slider`, drop the slider into the
   `tensioner_body`, and add the 8 mm tensioner spring above it with the M3 adjuster screw. Screw a microswitch to the
   body side so the slider closes it at the set tension. Fix each tensioner 31 mm out from the centre on its tendon's
   radial line.
5. Fit the gripper servo into the `servo_mount` (hanging by its ears) at 128 deg, 82 mm out. Screw the `servo_spool` to
   the servo horn.
6. Mount the Uno + CNC shield (front, on standoffs), the buck converter (set to 6.0 V first) and the `cable_duct`s.
   Wire everything per `electronics/` and fit the DC jack and joystick cable gland in the rear wall.
7. Fit the E-stop and rocker switch to the `base_top_plate`. Wire the E-stop: NC pole 1 in the 12 V line to VMOT, NC pole 2
   from A3 to GND.

## B. Arm

8. Bolt the `base_adapter` to the top plate (3 x M3 through the flange, spigot in the centre hole). Feed a 4/2 mm PTFE
   tube (the Bowden sheath) down through its bore.
9. Press 3 `tendon_guide`s into every `segment` (or use 6 mm pieces of PTFE tube). Press 6 `spring_seat`s into each
   segment's pockets (3 top, 3 bottom).
10. Place 3 joint springs on the adapter's seats. Push segment 1's socket onto the adapter's ball until it snaps, then
    slide a `socket_clip` (PETG) around the cup to lock it.
11. Repeat for every segment: springs, snap, clip. Count the segments for your configuration (4 / 8 / 12) and set
    `N_SEGMENTS` in the firmware to match.
12. Fit 3 springs on the last segment and snap the `wrist_adapter` on. Lock it with its clip and the M3 set screw (this
    joint also bends, but the set screw stops it rotating).

## C. Tendons

13. Cut three tendons: arm length + 0.7 m. Crimp a sleeve on one end and seat it in a wrist anchor pocket, then tighten
    the clamp screw.
14. Thread each tendon down through its guides (same corner in every segment), the adapter and the top plate. Take it
    round its tensioner idler and out to its spool. Wrap twice, pass it through the spool cross-hole and knot it.
15. Crimp a stop bead on each tendon 2 mm above the top-plate exit, with the arm straight and the tendon at full pull
    length (mechanical over-travel limit).

## D. Gripper

16. Pin the three `finger_proximal` links into the palm clevises and the `finger_distal` links into the proximals
    (3 x 16 mm steel pins). Slide the TPU pads into the slots (a dot of CA glue).
17. Hook an elastic band from each link's back hook to the palm or proximal link (finger return).
18. Tie the three finger tendons to the `gripper_yoke` corners. Route each up through its palm channel and the inner
    channel of its finger, and anchor it in the distal cross-hole.
19. Run the gripper cable (braided line inside the PTFE sheath) from the yoke centre down the arm bore to the servo
    spool. The sheath ends at the palm stop and at a stop under the top plate.
20. Bolt the palm to the wrist adapter (3 x M3 at r 19 mm).

## E. Joystick box

21. Mount the thumb-joystick module, the potentiometer and the CAL button in the `joystick_enclosure`. Wire them to a
    6-core cable through the gland. Close it with the `joystick_base_plate`.

## F. Commissioning

22. Close the maintenance panels. Calibrate ([calibration.md](calibration.md)): Vref, buck voltage, motor direction,
    gripper end points, pretension switches, then neutral calibration with the jig.
23. Run the bench tests in the [testing guide](testing-guide.md), then small bends before full bends.
