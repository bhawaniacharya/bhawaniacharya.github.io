# Robotics Project: KUKA robot and colour-based ball sorting

**Bhawani Prasad Acharya**
B.Eng. E-Mobility and Green Energy, Ravensburg-Weingarten University of Applied Sciences (RWU)
April - July 2025

Portfolio: https://bhawaniacharya.github.io/projects/kuka-robotics/
LinkedIn: https://www.linkedin.com/in/bhawani-prasad-acharya/

## What I built

I programmed a KUKA industrial robot to sort coloured balls into matching pallets. The work was split into four tasks, and each one needed something from the task before it.

1. **Task 1: Teaching the tool and the base.** I taught the tool with the 4-point method and got 2.36 mm accuracy. Then I taught the workpiece base along its edges and programmed a path around it: PTP to travel to and from home, LIN along the straight edges, CIRC for the round section. When the base was moved, I re-taught it and the same program worked again.
2. **Task 2: Drawing in KUKA.Sim.** I used the gripper as a drawing tool and drew a rectangle and the House of Santa Claus, which is eight connected lines without lifting the pen. The buttons selected the figure: red to start, green for the rectangle, blue for the house.
3. **Task 3: Ball sorting in KUKA.Sim.** I built the sorting program from the `rwuBallTeach` framework we were given. My program checks the pallet space and whether a ball is in the feeder, picks the ball, holds it in front of the colour sensor, and places it on the matching pallet. My first version used PTP for the placing movement and the placement was not accurate. The professor and the laboratory assistant helped me see the problem. I changed the approach and placing movements to LIN.
4. **Task 4: Ball sorting on the real robot.** I adjusted the inputs for the real cell, IN 9, IN 10 and IN 11 for the colour signals and IN 12 for ball available, and the supervisor loaded my .src and .dat files onto the controller. In the test run we sorted 18 balls and 17 went to the correct pallet, so 94.4%. One yellow ball was identified as pink and went to the wrong pallet. I cannot prove the exact cause. My best explanation is the sensor reading, because a colour sensor measures reflected light and the light and ball position in the cell can shift the result.

## What was provided, and what was mine

Provided: the robot cell, the `rwuBallTeach` framework with its predefined points, and helper functions such as `rwuGripperClose()` and `rwuPalette`.

Mine: the tool and base teaching, the drawing programs, the sorting cycle and its checks, the choice of motion type for each movement, the testing in simulation, and preparing the program for the real robot. Where I had help, I say so in the report.

## Tools I used

- KUKA industrial robot in an enclosed cell, with gripper, ball feeder, colour sensor and pallets
- KUKA.Sim for simulation and testing
- KRL, the KUKA Robot Language: PTP, LIN and CIRC movements, `WAIT FOR`, `IF / ELSEIF`, `WHILE` loops and digital inputs

## Files

| Path | What it is |
|---|---|
| `index.html` | My project page for the portfolio site |
| `docs/Robotics_Project_Bhawani_Prasad_Acharya.pdf` | Full report, 14 pages |
| `images/` | Photos from the four tasks: teaching, simulation, code and the real robot |

The full KRL .src and .dat files are not included here. The report shows the structure of my programs and says so openly, instead of presenting screenshots as readable code.

## What I learned

- PTP is for travelling. LIN is for the parts where the path itself matters.
- Check before you move. My program checks pallet space and ball presence at the start of every cycle.
- Simulation proves the logic. It does not prove the sensor. I would now read a colour more than once and only accept a consistent result.
