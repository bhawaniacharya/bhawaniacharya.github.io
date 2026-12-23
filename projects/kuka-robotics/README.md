# Robotics Project: KUKA Industrial Robot and Colour-Based Ball Sorting

**Author:** Bhawani Prasad Acharya
**Course:** Robotics, Ravensburg-Weingarten University of Applied Sciences (RWU)
**Date:** April - July 2025

## Project overview

A KUKA industrial robot sorts coloured balls into matching pallets. The project was built in four tasks:

1. **Task 1: Teaching the tool and the base.** The tool was taught with the 4-point method (accuracy 2.36 mm) and the base by moving along the edges of the workpiece. The robot then followed the outline of the base, using PTP for travel to and from home, LIN for the path itself and CIRC for the rounded section. After the base was moved, it was re-taught and the same program was reused.
2. **Task 2: Drawing in KUKA.Sim.** Simple movements were taught in simulation, and the gripper was used as a drawing tool to draw a rectangle and the "House of Santa Claus" (eight connected lines). Digital inputs, red to start, green for the rectangle, blue for the house, with loops and conditional logic selected the shape.
3. **Task 3: Ball sorting in simulation (KUKA.Sim).** A sorting program was created from the `rwuBallTeach` framework: pick a ball from the feeder, check its colour at the sensor, place it on the matching pallet, and repeat until all balls are sorted. The program checks pallet space and ball presence first, and halts on an unknown colour. Testing showed PTP was not precise enough for placement, so the final approach was changed to LIN, and a placement verification loop was added.
4. **Task 4: Ball sorting on the real robot.** The Task 3 program (`.src` / `.dat`) was loaded onto the real KUKA robot controller via USB, with digital inputs IN 9 (red), IN 10 (green), IN 11 (blue) and IN 12 (ball available). In the test run, 18 balls were sorted and 17 of them were placed correctly (94.4%). One yellow ball was identified as a pink ball and was placed on the wrong pallet, most likely because of sensor calibration and lighting in the cell.

## Tools

- KUKA industrial robot in an enclosed work cell, with gripper, ball feeder, colour sensor and red, green and blue pallets
- KUKA.Sim 4.0 for simulation, 3D visualisation and testing
- KRL (KUKA Robot Language): PTP, LIN and CIRC movements, `WAIT FOR`, `IF / ELSEIF`, `WHILE`, `rwuGripperClose()` / `rwuGripperOpen()`, `rwuPalette`

## Files in this folder

| Path | What it is |
|---|---|
| `index.html` | Project page for the portfolio site |
| `docs/Robotics_Project_Bhawani_Prasad_Acharya.pdf` | Full project report (14 pages, starts at page 1) |
| `images/cover-hero.jpg` | Real robot presenting a ball to the colour sensor |
| `images/task1-*.jpg`, `images/task1-workpiece-points.png` | Task 1: tool teaching, workpiece points, accuracy and program |
| `images/task2-*.jpg` | Task 2: simulation cell and KRL code |
| `images/task3-simulation.jpg`, `images/fig-code-a.jpg`, `images/fig-code-b.jpg` | Task 3: sorting simulation and code |
| `images/task4-real-robot.jpg`, `images/task4-sorting-result.jpg` | Task 4: real robot and sorting result |

## How to view

- Read the full report: [`docs/Robotics_Project_Bhawani_Prasad_Acharya.pdf`](docs/Robotics_Project_Bhawani_Prasad_Acharya.pdf)
- Portfolio page: `https://bhawaniacharya.github.io/projects/kuka-robotics/`

## What I learned

- Choose the movement for the job: PTP for travel, LIN for a precise, repeatable approach and placement.
- Verify, do not assume: check pallet space, ball presence and placement, and halt on an unknown colour.
- A program that is correct in simulation still depends on the sensor: colour thresholds, calibration and stable lighting must be checked in the real cell.
