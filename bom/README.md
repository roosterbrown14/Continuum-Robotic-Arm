# Bills of materials

Canadian retail **estimates** (late 2026), not quotes. Product links are omitted: no listing was verified for this repository. Purchased and manufactured (printed) parts are listed separately.

| Arm | Segments | Purchased (CAD) | Filament (CAD) | Total (CAD) |
|---|---|---|---|---|
| short | 4 | 251 | 15 | 266 |
| medium | 8 | 255 | 17 | 272 |
| long | 12 | 259 | 19 | 278 |

## Short arm (4 segments)

Purchased about **$251**, filament about **$15** (PLA 581 g, PETG 12 g, TPU 2 g). Total about **$266 CAD**.

### Purchased

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| E01 | Arduino Uno R3 (compatible) | ATmega328P board | 68.6 x 53.4 | - | 1 | 18.00 | 18.00 | electronics retailer |  | Genuine Arduino ~$38 |
| E02 | CNC Shield V3 | 3-axis stepper shield for Uno (step/dir + endstop headers) | - | - | 1 | 8.00 | 8.00 | electronics retailer |  |  |
| E03 | TMC2209 stepper driver module | StepStick format, set to 1/16, Vref for ~0.9 A RMS | 15 x 20 | - | 3 | 9.00 | 27.00 | electronics retailer |  | A4988 works (louder, $3) |
| M01 | NEMA 17 stepper, 40 mm | 17HS4401 class: 1.8 deg, ~0.40 N m holding, 1.5-1.7 A, 5 mm D-shaft | 42 x 42 x 40 | - | 3 | 16.00 | 48.00 | electronics retailer |  | Check the shaft has a D flat |
| M02 | Servo, MG996R class | metal gear, ~1 N m stall at 6 V | 40.5 x 20 x 38 | - | 1 | 12.00 | 12.00 | electronics retailer |  |  |
| E04 | 12 V 5 A power adapter | regulated, 5.5 x 2.1 mm barrel | - | - | 1 | 22.00 | 22.00 | electronics retailer |  | Current budget in electronics/README.md |
| E05 | Buck converter 5 A (XL4015) | set to 6.0 V for the servo | 51 x 26 | - | 1 | 6.00 | 6.00 | electronics retailer |  | Adjust before connecting the servo |
| E06 | E-stop, 22 mm latching mushroom, NC | 2-pole: NC #1 breaks 12 V to the drivers, NC #2 to the Uno sense input | 22 mm hole | - | 1 | 9.00 | 9.00 | electronics retailer |  | Must be latching (twist to release) |
| E07 | Rocker switch KCD1 | 12 V 6 A main power | 19 x 13 cut-out | - | 1 | 1.50 | 1.50 | electronics retailer |  |  |
| E08 | Panel DC jack 5.5 x 2.1 |  | 11 mm hole | - | 1 | 2.00 | 2.00 | electronics retailer |  |  |
| E09 | Thumb joystick module (KY-023 type) | 2-axis analog + push | 34 x 26 | - | 1 | 3.00 | 3.00 | electronics retailer |  |  |
| E10 | 10 k linear potentiometer + knob | gripper control | 7 mm bush | - | 1 | 2.00 | 2.00 | electronics retailer |  |  |
| E11 | 12 mm momentary push button | CAL / home | 12 mm hole | - | 1 | 1.00 | 1.00 | electronics retailer |  |  |
| E12 | Miniature microswitch with lever | tension switch on each tensioner | 12.8 x 5.8 x 6.5 | - | 3 | 1.00 | 3.00 | electronics retailer |  |  |
| E13 | Wire and connectors | 22 AWG hook-up kit, 18 AWG power, Dupont, 6-core 2 m joystick cable | - | - | 1 | 22.00 | 22.00 | electronics retailer |  |  |
| H01 | 623ZZ bearing | 3 x 10 x 4 idlers | 10 x 4 | steel | 3 | 1.00 | 3.00 | bearing supplier |  |  |
| H02 | Compression spring, joint | 6 mm OD, ~0.85 mm wire, 21 mm free, ~2 N/mm (MEASURE the rate) | 6 x 21 | spring steel | 21 | 0.35 | 7.35 | spring assortment / custom |  | 15 for 4 segments + spares |
| H03 | Compression spring, tensioner | 8 mm OD, 20 mm free, ~1 N/mm | 8 x 20 | spring steel | 3 | 0.50 | 1.50 | assortment |  |  |
| H04 | Braided UHMWPE line 50 lb | 0.4-0.5 mm tendons and gripper cable (100 m spool) | 0.5 dia | UHMWPE | 1 | 15.00 | 15.00 | fishing store |  | ~3.4 m used |
| H05 | PTFE tube 4 / 2 mm | Bowden sheath for the gripper cable; optional tendon guides | 4 OD | PTFE | 1 | 6.00 | 6.00 | 3D-printer supplier |  | 1 m |
| H06 | Crimp sleeves 1.0 mm | tendon terminations and travel-limit stop beads | - | copper | 1 | 5.00 | 5.00 | fishing store |  | pack |
| H07 | Steel dowel pin 3 x 16 | finger joints | 3 x 16 | steel | 6 | 0.60 | 3.60 | hardware |  |  |
| H08 | M3 hardware kit | socket screws 6-20 mm, nuts, M3 x 4 grub screws, washers | - | steel | 1 | 15.00 | 15.00 | hardware |  |  |
| H09 | Elastic cord 1 mm / small rubber bands | finger return | - | rubber | 1 | 3.00 | 3.00 | craft store |  |  |
| H10 | Ballast: steel washers / plate | ~0.5 kg in the base pocket (optional, recommended for the long arm) | 25 x 25 stack | steel | 1 | 5.00 | 5.00 | hardware |  |  |
| H11 | Rubber feet | self-adhesive | 12 dia | rubber | 4 | 0.50 | 2.00 | hardware |  |  |

### Manufactured (printed)

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P01 | segment | arm: socket down on the build plate (cup opening down), ball up | 61.0 x 55.0 x 29.1 | PLA | 4 | 0.27 | 1.09 | printed in-house |  | 10.9 g each; 0.16 mm layers, 4 walls, 40 % infill, supports: none |
| P02 | socket_clip | arm: flat | 22.0 x 21.2 x 3.0 | PETG (springier than PLA) | 5 | 0.01 | 0.06 | printed in-house |  | 0.4 g each; 0.16 mm layers, 3 walls, 100 % infill, supports: none |
| P03 | spring_seat | arm: stub up | 7.6 x 7.6 x 5.5 | PLA | 30 | 0.00 | 0.07 | printed in-house |  | 0.1 g each; 0.12 mm layers, 3 walls, 100 % infill, supports: none |
| P04 | tendon_guide | arm: upright | 6.0 x 4.3 x 4.3 | PETG or use 4/2 mm PTFE tube cut to 6 mm | 12 | 0.00 | 0.03 | printed in-house |  | 0.1 g each; 0.12 mm layers, 3 walls, 100 % infill, supports: none |
| P05 | base_adapter | arm: flange down | 88.0 x 87.8 x 30.6 | PLA | 1 | 0.88 | 0.88 | printed in-house |  | 35.2 g each; 0.16 mm layers, 4 walls, 50 % infill, supports: none |
| P06 | wrist_adapter_tapered | arm: large (gripper) end down | 65.0 x 62.0 x 39.5 | PLA | 1 | 0.65 | 0.65 | printed in-house |  | 26.0 g each; 0.2 mm layers, 4 walls, 40 % infill, supports: tree, inside the socket only |
| P07 | calibration_jig_half_4seg | arm: flat face down | 80.0 x 76.0 x 37.9 | PLA | 2 | 0.38 | 0.77 | printed in-house |  | 15.3 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P08 | gripper_palm | gripper: bottom flange down | 58.5 x 52.9 x 34.0 | PLA | 1 | 0.34 | 0.34 | printed in-house |  | 13.4 g each; 0.2 mm layers, 4 walls, 40 % infill, supports: none |
| P09 | gripper_yoke | gripper: flat | 25.9 x 23.1 x 7.0 | PLA | 1 | 0.05 | 0.05 | printed in-house |  | 1.9 g each; 0.2 mm layers, 3 walls, 100 % infill, supports: none |
| P10 | finger_proximal | gripper: on its side (pin holes vertical) | 46.0 x 12.9 x 12.0 | PLA | 3 | 0.08 | 0.23 | printed in-house |  | 3.1 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P11 | finger_distal | gripper: on its side | 38.0 x 12.9 x 5.6 | PLA | 3 | 0.03 | 0.10 | printed in-house |  | 1.3 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P12 | finger_pad_proximal_TPU | gripper: flat | 21.0 x 11.0 x 5.0 | TPU 95A, or silicone cast | 3 | 0.02 | 0.07 | printed in-house |  | 0.6 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P13 | finger_pad_distal_TPU | gripper: flat | 13.0 x 6.6 x 5.0 | TPU 95A, or silicone cast | 3 | 0.01 | 0.02 | printed in-house |  | 0.2 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P14 | motor_spool | drive: flange down | 30.0 x 29.9 x 28.0 | PLA | 3 | 0.17 | 0.52 | printed in-house |  | 6.9 g each; 0.16 mm layers, 3 walls, 100 % infill, supports: none |
| P15 | motor_mount_nema17 | drive: base flat | 48.0 x 46.0 x 36.0 | PLA / PETG | 3 | 0.33 | 0.97 | printed in-house |  | 13.0 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P16 | tensioner_body | drive: base flat | 52.0 x 40.0 x 24.0 | PLA / PETG | 3 | 0.21 | 0.64 | printed in-house |  | 8.5 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P17 | tensioner_slider | drive: flat | 16.0 x 16.0 x 15.0 | PETG | 3 | 0.09 | 0.26 | printed in-house |  | 3.1 g each; 0.2 mm layers, 3 walls, 100 % infill, supports: none |
| P18 | servo_mount | drive: base flat | 60.0 x 40.0 x 29.0 | PLA | 1 | 0.35 | 0.35 | printed in-house |  | 13.9 g each; 0.2 mm layers, 3 walls, 40 % infill, supports: none |
| P19 | servo_spool | drive: flange down | 28.0 x 27.9 x 11.6 | PLA | 1 | 0.14 | 0.14 | printed in-house |  | 5.4 g each; 0.2 mm layers, 3 walls, 100 % infill, supports: none |
| P20 | base_tray | base: floor down | 240.0 x 240.0 x 85.0 | PLA | 1 | 3.46 | 3.46 | printed in-house |  | 138.5 g each; 0.28 mm layers, 3 walls, 15 % infill, supports: none |
| P21 | base_top_plate | base: flat | 240.0 x 240.0 x 4.0 | PLA | 1 | 2.78 | 2.78 | printed in-house |  | 111.3 g each; 0.2 mm layers, 3 walls, 25 % infill, supports: none |
| P22 | maintenance_panel | base: flat | 160.0 x 70.0 x 3.0 | PLA | 2 | 0.34 | 0.68 | printed in-house |  | 13.6 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P23 | cable_duct_60 | base: open side up | 60.0 x 14.0 x 10.0 | PLA | 1 | 0.03 | 0.03 | printed in-house |  | 1.4 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P24 | cable_duct_40 | base: open side up | 40.0 x 14.0 x 10.0 | PLA | 1 | 0.02 | 0.02 | printed in-house |  | 0.9 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P25 | joystick_enclosure | joystick: top face down | 110.0 x 70.0 x 35.0 | PLA | 1 | 0.52 | 0.52 | printed in-house |  | 20.8 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P26 | joystick_base_plate | joystick: flat | 110.0 x 70.0 x 2.4 | PLA | 1 | 0.23 | 0.23 | printed in-house |  | 9.1 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |

## Medium arm (8 segments)

Purchased about **$255**, filament about **$17** (PLA 657 g, PETG 15 g, TPU 2 g). Total about **$272 CAD**.

### Purchased

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| E01 | Arduino Uno R3 (compatible) | ATmega328P board | 68.6 x 53.4 | - | 1 | 18.00 | 18.00 | electronics retailer |  | Genuine Arduino ~$38 |
| E02 | CNC Shield V3 | 3-axis stepper shield for Uno (step/dir + endstop headers) | - | - | 1 | 8.00 | 8.00 | electronics retailer |  |  |
| E03 | TMC2209 stepper driver module | StepStick format, set to 1/16, Vref for ~0.9 A RMS | 15 x 20 | - | 3 | 9.00 | 27.00 | electronics retailer |  | A4988 works (louder, $3) |
| M01 | NEMA 17 stepper, 40 mm | 17HS4401 class: 1.8 deg, ~0.40 N m holding, 1.5-1.7 A, 5 mm D-shaft | 42 x 42 x 40 | - | 3 | 16.00 | 48.00 | electronics retailer |  | Check the shaft has a D flat |
| M02 | Servo, MG996R class | metal gear, ~1 N m stall at 6 V | 40.5 x 20 x 38 | - | 1 | 12.00 | 12.00 | electronics retailer |  |  |
| E04 | 12 V 5 A power adapter | regulated, 5.5 x 2.1 mm barrel | - | - | 1 | 22.00 | 22.00 | electronics retailer |  | Current budget in electronics/README.md |
| E05 | Buck converter 5 A (XL4015) | set to 6.0 V for the servo | 51 x 26 | - | 1 | 6.00 | 6.00 | electronics retailer |  | Adjust before connecting the servo |
| E06 | E-stop, 22 mm latching mushroom, NC | 2-pole: NC #1 breaks 12 V to the drivers, NC #2 to the Uno sense input | 22 mm hole | - | 1 | 9.00 | 9.00 | electronics retailer |  | Must be latching (twist to release) |
| E07 | Rocker switch KCD1 | 12 V 6 A main power | 19 x 13 cut-out | - | 1 | 1.50 | 1.50 | electronics retailer |  |  |
| E08 | Panel DC jack 5.5 x 2.1 |  | 11 mm hole | - | 1 | 2.00 | 2.00 | electronics retailer |  |  |
| E09 | Thumb joystick module (KY-023 type) | 2-axis analog + push | 34 x 26 | - | 1 | 3.00 | 3.00 | electronics retailer |  |  |
| E10 | 10 k linear potentiometer + knob | gripper control | 7 mm bush | - | 1 | 2.00 | 2.00 | electronics retailer |  |  |
| E11 | 12 mm momentary push button | CAL / home | 12 mm hole | - | 1 | 1.00 | 1.00 | electronics retailer |  |  |
| E12 | Miniature microswitch with lever | tension switch on each tensioner | 12.8 x 5.8 x 6.5 | - | 3 | 1.00 | 3.00 | electronics retailer |  |  |
| E13 | Wire and connectors | 22 AWG hook-up kit, 18 AWG power, Dupont, 6-core 2 m joystick cable | - | - | 1 | 22.00 | 22.00 | electronics retailer |  |  |
| H01 | 623ZZ bearing | 3 x 10 x 4 idlers | 10 x 4 | steel | 3 | 1.00 | 3.00 | bearing supplier |  |  |
| H02 | Compression spring, joint | 6 mm OD, ~0.85 mm wire, 21 mm free, ~2 N/mm (MEASURE the rate) | 6 x 21 | spring steel | 33 | 0.35 | 11.55 | spring assortment / custom |  | 27 for 8 segments + spares |
| H03 | Compression spring, tensioner | 8 mm OD, 20 mm free, ~1 N/mm | 8 x 20 | spring steel | 3 | 0.50 | 1.50 | assortment |  |  |
| H04 | Braided UHMWPE line 50 lb | 0.4-0.5 mm tendons and gripper cable (100 m spool) | 0.5 dia | UHMWPE | 1 | 15.00 | 15.00 | fishing store |  | ~3.6 m used |
| H05 | PTFE tube 4 / 2 mm | Bowden sheath for the gripper cable; optional tendon guides | 4 OD | PTFE | 1 | 6.00 | 6.00 | 3D-printer supplier |  | 1 m |
| H06 | Crimp sleeves 1.0 mm | tendon terminations and travel-limit stop beads | - | copper | 1 | 5.00 | 5.00 | fishing store |  | pack |
| H07 | Steel dowel pin 3 x 16 | finger joints | 3 x 16 | steel | 6 | 0.60 | 3.60 | hardware |  |  |
| H08 | M3 hardware kit | socket screws 6-20 mm, nuts, M3 x 4 grub screws, washers | - | steel | 1 | 15.00 | 15.00 | hardware |  |  |
| H09 | Elastic cord 1 mm / small rubber bands | finger return | - | rubber | 1 | 3.00 | 3.00 | craft store |  |  |
| H10 | Ballast: steel washers / plate | ~0.5 kg in the base pocket (optional, recommended for the long arm) | 25 x 25 stack | steel | 1 | 5.00 | 5.00 | hardware |  |  |
| H11 | Rubber feet | self-adhesive | 12 dia | rubber | 4 | 0.50 | 2.00 | hardware |  |  |

### Manufactured (printed)

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P01 | segment | arm: socket down on the build plate (cup opening down), ball up | 61.0 x 55.0 x 29.1 | PLA | 8 | 0.27 | 2.18 | printed in-house |  | 10.9 g each; 0.16 mm layers, 4 walls, 40 % infill, supports: none |
| P02 | socket_clip | arm: flat | 22.0 x 21.2 x 3.0 | PETG (springier than PLA) | 9 | 0.01 | 0.10 | printed in-house |  | 0.4 g each; 0.16 mm layers, 3 walls, 100 % infill, supports: none |
| P03 | spring_seat | arm: stub up | 7.6 x 7.6 x 5.5 | PLA | 54 | 0.00 | 0.14 | printed in-house |  | 0.1 g each; 0.12 mm layers, 3 walls, 100 % infill, supports: none |
| P04 | tendon_guide | arm: upright | 6.0 x 4.3 x 4.3 | PETG or use 4/2 mm PTFE tube cut to 6 mm | 24 | 0.00 | 0.07 | printed in-house |  | 0.1 g each; 0.12 mm layers, 3 walls, 100 % infill, supports: none |
| P05 | base_adapter | arm: flange down | 88.0 x 87.8 x 30.6 | PLA | 1 | 0.88 | 0.88 | printed in-house |  | 35.2 g each; 0.16 mm layers, 4 walls, 50 % infill, supports: none |
| P06 | wrist_adapter_tapered | arm: large (gripper) end down | 65.0 x 62.0 x 39.5 | PLA | 1 | 0.65 | 0.65 | printed in-house |  | 26.0 g each; 0.2 mm layers, 4 walls, 40 % infill, supports: tree, inside the socket only |
| P07 | calibration_jig_half_4seg | arm: flat face down | 80.0 x 76.0 x 37.9 | PLA | 4 | 0.38 | 1.53 | printed in-house |  | 15.3 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P08 | gripper_palm | gripper: bottom flange down | 58.5 x 52.9 x 34.0 | PLA | 1 | 0.34 | 0.34 | printed in-house |  | 13.4 g each; 0.2 mm layers, 4 walls, 40 % infill, supports: none |
| P09 | gripper_yoke | gripper: flat | 25.9 x 23.1 x 7.0 | PLA | 1 | 0.05 | 0.05 | printed in-house |  | 1.9 g each; 0.2 mm layers, 3 walls, 100 % infill, supports: none |
| P10 | finger_proximal | gripper: on its side (pin holes vertical) | 46.0 x 12.9 x 12.0 | PLA | 3 | 0.08 | 0.23 | printed in-house |  | 3.1 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P11 | finger_distal | gripper: on its side | 38.0 x 12.9 x 5.6 | PLA | 3 | 0.03 | 0.10 | printed in-house |  | 1.3 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P12 | finger_pad_proximal_TPU | gripper: flat | 21.0 x 11.0 x 5.0 | TPU 95A, or silicone cast | 3 | 0.02 | 0.07 | printed in-house |  | 0.6 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P13 | finger_pad_distal_TPU | gripper: flat | 13.0 x 6.6 x 5.0 | TPU 95A, or silicone cast | 3 | 0.01 | 0.02 | printed in-house |  | 0.2 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P14 | motor_spool | drive: flange down | 30.0 x 29.9 x 28.0 | PLA | 3 | 0.17 | 0.52 | printed in-house |  | 6.9 g each; 0.16 mm layers, 3 walls, 100 % infill, supports: none |
| P15 | motor_mount_nema17 | drive: base flat | 48.0 x 46.0 x 36.0 | PLA / PETG | 3 | 0.33 | 0.97 | printed in-house |  | 13.0 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P16 | tensioner_body | drive: base flat | 52.0 x 40.0 x 24.0 | PLA / PETG | 3 | 0.21 | 0.64 | printed in-house |  | 8.5 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P17 | tensioner_slider | drive: flat | 16.0 x 16.0 x 15.0 | PETG | 3 | 0.09 | 0.26 | printed in-house |  | 3.1 g each; 0.2 mm layers, 3 walls, 100 % infill, supports: none |
| P18 | servo_mount | drive: base flat | 60.0 x 40.0 x 29.0 | PLA | 1 | 0.35 | 0.35 | printed in-house |  | 13.9 g each; 0.2 mm layers, 3 walls, 40 % infill, supports: none |
| P19 | servo_spool | drive: flange down | 28.0 x 27.9 x 11.6 | PLA | 1 | 0.14 | 0.14 | printed in-house |  | 5.4 g each; 0.2 mm layers, 3 walls, 100 % infill, supports: none |
| P20 | base_tray | base: floor down | 240.0 x 240.0 x 85.0 | PLA | 1 | 3.46 | 3.46 | printed in-house |  | 138.5 g each; 0.28 mm layers, 3 walls, 15 % infill, supports: none |
| P21 | base_top_plate | base: flat | 240.0 x 240.0 x 4.0 | PLA | 1 | 2.78 | 2.78 | printed in-house |  | 111.3 g each; 0.2 mm layers, 3 walls, 25 % infill, supports: none |
| P22 | maintenance_panel | base: flat | 160.0 x 70.0 x 3.0 | PLA | 2 | 0.34 | 0.68 | printed in-house |  | 13.6 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P23 | cable_duct_60 | base: open side up | 60.0 x 14.0 x 10.0 | PLA | 1 | 0.03 | 0.03 | printed in-house |  | 1.4 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P24 | cable_duct_40 | base: open side up | 40.0 x 14.0 x 10.0 | PLA | 1 | 0.02 | 0.02 | printed in-house |  | 0.9 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P25 | joystick_enclosure | joystick: top face down | 110.0 x 70.0 x 35.0 | PLA | 1 | 0.52 | 0.52 | printed in-house |  | 20.8 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P26 | joystick_base_plate | joystick: flat | 110.0 x 70.0 x 2.4 | PLA | 1 | 0.23 | 0.23 | printed in-house |  | 9.1 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |

## Long arm (12 segments)

Purchased about **$259**, filament about **$19** (PLA 734 g, PETG 18 g, TPU 2 g). Total about **$278 CAD**.

### Purchased

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| E01 | Arduino Uno R3 (compatible) | ATmega328P board | 68.6 x 53.4 | - | 1 | 18.00 | 18.00 | electronics retailer |  | Genuine Arduino ~$38 |
| E02 | CNC Shield V3 | 3-axis stepper shield for Uno (step/dir + endstop headers) | - | - | 1 | 8.00 | 8.00 | electronics retailer |  |  |
| E03 | TMC2209 stepper driver module | StepStick format, set to 1/16, Vref for ~0.9 A RMS | 15 x 20 | - | 3 | 9.00 | 27.00 | electronics retailer |  | A4988 works (louder, $3) |
| M01 | NEMA 17 stepper, 40 mm | 17HS4401 class: 1.8 deg, ~0.40 N m holding, 1.5-1.7 A, 5 mm D-shaft | 42 x 42 x 40 | - | 3 | 16.00 | 48.00 | electronics retailer |  | Check the shaft has a D flat |
| M02 | Servo, MG996R class | metal gear, ~1 N m stall at 6 V | 40.5 x 20 x 38 | - | 1 | 12.00 | 12.00 | electronics retailer |  |  |
| E04 | 12 V 5 A power adapter | regulated, 5.5 x 2.1 mm barrel | - | - | 1 | 22.00 | 22.00 | electronics retailer |  | Current budget in electronics/README.md |
| E05 | Buck converter 5 A (XL4015) | set to 6.0 V for the servo | 51 x 26 | - | 1 | 6.00 | 6.00 | electronics retailer |  | Adjust before connecting the servo |
| E06 | E-stop, 22 mm latching mushroom, NC | 2-pole: NC #1 breaks 12 V to the drivers, NC #2 to the Uno sense input | 22 mm hole | - | 1 | 9.00 | 9.00 | electronics retailer |  | Must be latching (twist to release) |
| E07 | Rocker switch KCD1 | 12 V 6 A main power | 19 x 13 cut-out | - | 1 | 1.50 | 1.50 | electronics retailer |  |  |
| E08 | Panel DC jack 5.5 x 2.1 |  | 11 mm hole | - | 1 | 2.00 | 2.00 | electronics retailer |  |  |
| E09 | Thumb joystick module (KY-023 type) | 2-axis analog + push | 34 x 26 | - | 1 | 3.00 | 3.00 | electronics retailer |  |  |
| E10 | 10 k linear potentiometer + knob | gripper control | 7 mm bush | - | 1 | 2.00 | 2.00 | electronics retailer |  |  |
| E11 | 12 mm momentary push button | CAL / home | 12 mm hole | - | 1 | 1.00 | 1.00 | electronics retailer |  |  |
| E12 | Miniature microswitch with lever | tension switch on each tensioner | 12.8 x 5.8 x 6.5 | - | 3 | 1.00 | 3.00 | electronics retailer |  |  |
| E13 | Wire and connectors | 22 AWG hook-up kit, 18 AWG power, Dupont, 6-core 2 m joystick cable | - | - | 1 | 22.00 | 22.00 | electronics retailer |  |  |
| H01 | 623ZZ bearing | 3 x 10 x 4 idlers | 10 x 4 | steel | 3 | 1.00 | 3.00 | bearing supplier |  |  |
| H02 | Compression spring, joint | 6 mm OD, ~0.85 mm wire, 21 mm free, ~2 N/mm (MEASURE the rate) | 6 x 21 | spring steel | 45 | 0.35 | 15.75 | spring assortment / custom |  | 39 for 12 segments + spares |
| H03 | Compression spring, tensioner | 8 mm OD, 20 mm free, ~1 N/mm | 8 x 20 | spring steel | 3 | 0.50 | 1.50 | assortment |  |  |
| H04 | Braided UHMWPE line 50 lb | 0.4-0.5 mm tendons and gripper cable (100 m spool) | 0.5 dia | UHMWPE | 1 | 15.00 | 15.00 | fishing store |  | ~3.9 m used |
| H05 | PTFE tube 4 / 2 mm | Bowden sheath for the gripper cable; optional tendon guides | 4 OD | PTFE | 1 | 6.00 | 6.00 | 3D-printer supplier |  | 1 m |
| H06 | Crimp sleeves 1.0 mm | tendon terminations and travel-limit stop beads | - | copper | 1 | 5.00 | 5.00 | fishing store |  | pack |
| H07 | Steel dowel pin 3 x 16 | finger joints | 3 x 16 | steel | 6 | 0.60 | 3.60 | hardware |  |  |
| H08 | M3 hardware kit | socket screws 6-20 mm, nuts, M3 x 4 grub screws, washers | - | steel | 1 | 15.00 | 15.00 | hardware |  |  |
| H09 | Elastic cord 1 mm / small rubber bands | finger return | - | rubber | 1 | 3.00 | 3.00 | craft store |  |  |
| H10 | Ballast: steel washers / plate | ~0.5 kg in the base pocket (optional, recommended for the long arm) | 25 x 25 stack | steel | 1 | 5.00 | 5.00 | hardware |  |  |
| H11 | Rubber feet | self-adhesive | 12 dia | rubber | 4 | 0.50 | 2.00 | hardware |  |  |

### Manufactured (printed)

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P01 | segment | arm: socket down on the build plate (cup opening down), ball up | 61.0 x 55.0 x 29.1 | PLA | 12 | 0.27 | 3.27 | printed in-house |  | 10.9 g each; 0.16 mm layers, 4 walls, 40 % infill, supports: none |
| P02 | socket_clip | arm: flat | 22.0 x 21.2 x 3.0 | PETG (springier than PLA) | 13 | 0.01 | 0.15 | printed in-house |  | 0.4 g each; 0.16 mm layers, 3 walls, 100 % infill, supports: none |
| P03 | spring_seat | arm: stub up | 7.6 x 7.6 x 5.5 | PLA | 78 | 0.00 | 0.20 | printed in-house |  | 0.1 g each; 0.12 mm layers, 3 walls, 100 % infill, supports: none |
| P04 | tendon_guide | arm: upright | 6.0 x 4.3 x 4.3 | PETG or use 4/2 mm PTFE tube cut to 6 mm | 36 | 0.00 | 0.10 | printed in-house |  | 0.1 g each; 0.12 mm layers, 3 walls, 100 % infill, supports: none |
| P05 | base_adapter | arm: flange down | 88.0 x 87.8 x 30.6 | PLA | 1 | 0.88 | 0.88 | printed in-house |  | 35.2 g each; 0.16 mm layers, 4 walls, 50 % infill, supports: none |
| P06 | wrist_adapter_tapered | arm: large (gripper) end down | 65.0 x 62.0 x 39.5 | PLA | 1 | 0.65 | 0.65 | printed in-house |  | 26.0 g each; 0.2 mm layers, 4 walls, 40 % infill, supports: tree, inside the socket only |
| P07 | calibration_jig_half_4seg | arm: flat face down | 80.0 x 76.0 x 37.9 | PLA | 6 | 0.38 | 2.30 | printed in-house |  | 15.3 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P08 | gripper_palm | gripper: bottom flange down | 58.5 x 52.9 x 34.0 | PLA | 1 | 0.34 | 0.34 | printed in-house |  | 13.4 g each; 0.2 mm layers, 4 walls, 40 % infill, supports: none |
| P09 | gripper_yoke | gripper: flat | 25.9 x 23.1 x 7.0 | PLA | 1 | 0.05 | 0.05 | printed in-house |  | 1.9 g each; 0.2 mm layers, 3 walls, 100 % infill, supports: none |
| P10 | finger_proximal | gripper: on its side (pin holes vertical) | 46.0 x 12.9 x 12.0 | PLA | 3 | 0.08 | 0.23 | printed in-house |  | 3.1 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P11 | finger_distal | gripper: on its side | 38.0 x 12.9 x 5.6 | PLA | 3 | 0.03 | 0.10 | printed in-house |  | 1.3 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P12 | finger_pad_proximal_TPU | gripper: flat | 21.0 x 11.0 x 5.0 | TPU 95A, or silicone cast | 3 | 0.02 | 0.07 | printed in-house |  | 0.6 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P13 | finger_pad_distal_TPU | gripper: flat | 13.0 x 6.6 x 5.0 | TPU 95A, or silicone cast | 3 | 0.01 | 0.02 | printed in-house |  | 0.2 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P14 | motor_spool | drive: flange down | 30.0 x 29.9 x 28.0 | PLA | 3 | 0.17 | 0.52 | printed in-house |  | 6.9 g each; 0.16 mm layers, 3 walls, 100 % infill, supports: none |
| P15 | motor_mount_nema17 | drive: base flat | 48.0 x 46.0 x 36.0 | PLA / PETG | 3 | 0.33 | 0.97 | printed in-house |  | 13.0 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P16 | tensioner_body | drive: base flat | 52.0 x 40.0 x 24.0 | PLA / PETG | 3 | 0.21 | 0.64 | printed in-house |  | 8.5 g each; 0.2 mm layers, 4 walls, 50 % infill, supports: none |
| P17 | tensioner_slider | drive: flat | 16.0 x 16.0 x 15.0 | PETG | 3 | 0.09 | 0.26 | printed in-house |  | 3.1 g each; 0.2 mm layers, 3 walls, 100 % infill, supports: none |
| P18 | servo_mount | drive: base flat | 60.0 x 40.0 x 29.0 | PLA | 1 | 0.35 | 0.35 | printed in-house |  | 13.9 g each; 0.2 mm layers, 3 walls, 40 % infill, supports: none |
| P19 | servo_spool | drive: flange down | 28.0 x 27.9 x 11.6 | PLA | 1 | 0.14 | 0.14 | printed in-house |  | 5.4 g each; 0.2 mm layers, 3 walls, 100 % infill, supports: none |
| P20 | base_tray | base: floor down | 240.0 x 240.0 x 85.0 | PLA | 1 | 3.46 | 3.46 | printed in-house |  | 138.5 g each; 0.28 mm layers, 3 walls, 15 % infill, supports: none |
| P21 | base_top_plate | base: flat | 240.0 x 240.0 x 4.0 | PLA | 1 | 2.78 | 2.78 | printed in-house |  | 111.3 g each; 0.2 mm layers, 3 walls, 25 % infill, supports: none |
| P22 | maintenance_panel | base: flat | 160.0 x 70.0 x 3.0 | PLA | 2 | 0.34 | 0.68 | printed in-house |  | 13.6 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P23 | cable_duct_60 | base: open side up | 60.0 x 14.0 x 10.0 | PLA | 1 | 0.03 | 0.03 | printed in-house |  | 1.4 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P24 | cable_duct_40 | base: open side up | 40.0 x 14.0 x 10.0 | PLA | 1 | 0.02 | 0.02 | printed in-house |  | 0.9 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P25 | joystick_enclosure | joystick: top face down | 110.0 x 70.0 x 35.0 | PLA | 1 | 0.52 | 0.52 | printed in-house |  | 20.8 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |
| P26 | joystick_base_plate | joystick: flat | 110.0 x 70.0 x 2.4 | PLA | 1 | 0.23 | 0.23 | printed in-house |  | 9.1 g each; 0.2 mm layers, 3 walls, 20 % infill, supports: none |

## Alternatives

* Drivers: A4988 instead of TMC2209 (cheaper, louder, no StealthChop).
* Motors: 48 mm NEMA 17 (~0.5 N m) adds ~30 % tension headroom (more payload) for ~$4 more each.
* Tendon guides: 6 mm lengths of 4/2 mm PTFE tube instead of printed bushings (lower friction, mu ~0.08).
* Pads: cast silicone (Shore 20-30A) in a printed mould instead of TPU, for more grip on smooth objects.
