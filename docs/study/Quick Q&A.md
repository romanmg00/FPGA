# CS-256 Tron: quick Q&A

Short answers to the questions the TAs and the professor are most likely to ask, in the order of the [study guide](Study%20Guide.md). Try to answer before you open each one.

## The game and its blocks

<details><summary>What does the game do, in two sentences?</summary>

Two Players steer Bikes on a grid; each Bike leaves a permanent Trail, and driving into a wall, a Trail or the other Bike costs a Life. Players collect Rewards for Points, and the Match ends at the Points Goal or when a Player runs out of Lives.
</details>

<details><summary>What are the major blocks?</summary>

Inputs (buttons, switches, reset, P2's web page), the game logic on a 60 Hz clock, the Arena memory, the video output and the Scoreboard driver on the 83.46 MHz pixel clock. Link blocks carry data between the two clocks.
</details>

<details><summary>Why two clocks?</summary>

The video needs one pixel per cycle at 83.46 MHz; the game only changes once per frame, and on a 60 Hz clock every game time is a simple count of ticks. The handout suggests this split.
</details>

<details><summary>How fast do the Bikes move?</summary>

One 16 px Cell every 8 game ticks: 133 ms per Step, 7.5 Cells per second. They are drawn sliding 2 px per tick between Cells.
</details>

## VGA

<details><summary>How are the sync signals made?</summary>

Two counters: `hcnt` 0 to 1679 per line and `vcnt` 0 to 827 per frame. `hsync` is low for `hcnt` 0 to 135, `vsync` is high for `vcnt` 0 to 2.
</details>

<details><summary>Where is the visible area, and how do you get the pixel coordinates?</summary>

`hcnt` 336 to 1615 and `vcnt` 27 to 826. `curr_x = hcnt − 336` and `curr_y = vcnt − 27`, so the first visible pixel is (0, 0).
</details>

<details><summary>Why 83.46 MHz?</summary>

1680 × 828 cycles per frame × 60 frames per second ≈ 83.46 million cycles per second: one cycle per pixel, blanking included.
</details>

<details><summary>What colour is sent outside the visible area?</summary>

Black (0). `vga_out` forces it, because the monitor uses the blanking level as its black reference.
</details>

## Drawing

<details><summary>How is each pixel's colour chosen?</summary>

A priority chain: border and walls, HUD, Bike 1, Bike 2, Rewards, Trails, grid, sun, sky. The first layer that covers the pixel gives the colour.
</details>

<details><summary>How is the sun drawn?</summary>

From a 321-row table: for each row, whether it is lit, its half width and its colour. Each pixel checks whether its x is between the row's two edges. It does not move.
</details>

<details><summary>How does the grid pulse?</summary>

A frame counter's top two bits choose one of four violet shades; each lasts 8 frames, a full pulse 32 frames (about 0.53 s).
</details>

<details><summary>Why read the memories 2 pixels ahead?</summary>

The Block RAMs answer 2 cycles after the address. Asking for the pixel 2 to the right makes the answer arrive in the cycle that pixel is drawn.
</details>

<details><summary>How do the sprites have transparent parts and Player colours?</summary>

Colour `000` is not drawn, so the layer below shows. Colour `0F0` is replaced by the Player's colour, cyan or orange.
</details>

## Bikes

<details><summary>Where are the sprites stored?</summary>

In `bike_rom`, a Block Memory Generator ROM of 1024 × 12 bits (32 × 32 pixels, 12-bit colour), loaded from a `.coe` file. One per Bike.
</details>

<details><summary>How do you rotate the Bike?</summary>

The ROM holds it pointing up. Swapping and inverting the 5-bit row and column address bits gives Right, Down and Left with no extra memory.
</details>

<details><summary>Why does the picture not tear?</summary>

`pos_link` only updates the Bike positions at row 800, after the visible area, so each frame is drawn with one set of positions.
</details>

<details><summary>Is the sliding part of the game rules?</summary>

No, only the drawing. Turns and Crashes are decided on whole Cells; the drawing lags the game by one Step.
</details>

## State machines

<details><summary>What does the Match FSM do?</summary>

Eight states: `s_idle` waits for the first Start; `s_new` resets the Points, Lives and Bikes for one tick; `s_go` releases Start for one tick so the Round machine can leave `s_release`; `s_start` waits for the Arena; `s_play` runs the Round; `s_crash` is the 2 s Crash pause; `s_ready` waits for the next Round; `s_match` shows the result. Start, a Crash, the end of the Crash pause and the Goal move it between them.
</details>

<details><summary>What does the Round FSM do?</summary>

Four states: wait for Start to be released, wait for Start, run, Crash. Its outputs hold the Bikes at their starts or let them move.
</details>

<details><summary>Moore or Mealy?</summary>

`round_fsm` is Moore. `match_fsm` is mostly Moore; its one-tick outputs also check Pause and whether the Arena has answered.
</details>

<details><summary>How do you prevent a 180° turn?</summary>

A Turn is accepted only if it changes axis compared with the current Heading. Checking the current Heading, and not the last request, stops two quick presses adding up to a reversal.
</details>

<details><summary>How are Crashes detected?</summary>

At each Step, for each Bike's next Cell: outside the walls, both Bikes entering the same Cell, swapping Cells, or the Arena memory saying wall, Trail or head. Both are checked before either moves.
</details>

<details><summary>What does Pause do?</summary>

SW0 freezes the game state, the Step counters and the Turns. The video, the HUD and the Scoreboard scan keep running.
</details>

## Points, Lives and the Goal

<details><summary>How are Points earned?</summary>

+1 or +3 for a Reward, +3 when only the other Bike crashed (the Survival Bonus).
</details>

<details><summary>When can the Goal be changed?</summary>

Only while waiting for a new Match; it is fixed when Start is pressed. SW15 and SW14 pick 10, 20, 30 or 40.
</details>

<details><summary>What if both Players reach the Goal in the same Step?</summary>

More Points wins; equal Points is a Draw. The same rule applies if both lose their last Life in the same Step.
</details>

## Arena memory

<details><summary>What is stored in the Arena memory?</summary>

One 4-bit code per Cell: empty, wall, each Player's Trail and head, and the three Reward slots. 8192 Cells, one Block RAM.
</details>

<details><summary>Why 8192 Cells if the screen is 80 × 50?</summary>

The address is the row (6 bits) and the column (7 bits) side by side, a 128 × 64 grid. That avoids a multiplication.
</details>

<details><summary>How does the game know a Trail is in front of a Bike?</summary>

After each Step, the Arena sends back the codes of the four Cells around each head; the one in the direction of travel is checked at the next Step.
</details>

<details><summary>Why only one block writes the Arena?</summary>

So every change happens in one ordered sequence and nothing is overwritten by accident. The drawing only reads it, through the memory's second port.
</details>

## Rewards and the LFSR

<details><summary>How are Rewards placed?</summary>

A 32-bit LFSR gives a candidate Cell (its low 13 bits); if that Cell is empty the Reward goes there, otherwise it draws again, up to 64 times, then scans for the first empty Cell.
</details>

<details><summary>What is an LFSR?</summary>

A shift register whose new bit is the XOR of a few of its bits (here 31, 21, 1 and 0). With these taps it goes through all 2³² − 1 non-zero values before repeating.
</details>

<details><summary>Is it random?</summary>

Pseudo-random. On the board it runs at 83 MHz while waiting, so the Rewards depend on exactly when Start is pressed. Tests use a fixed seed.
</details>

## HUD and Scoreboard

<details><summary>How are the HUD digits drawn?</summary>

As seven-segment digits made of rectangles, using the same decoder as the board's display; the Lives and icons come from a 64-word bitmap table.
</details>

<details><summary>How do eight 7-segment digits share seven segment pins?</summary>

One digit is lit at a time, each for 1.57 ms, all eight every 12.6 ms. The eye sees them all lit.
</details>

<details><summary>What does the Scoreboard show?</summary>

Points (`P2 nn P1 nn`) and Lives (`L2 0n L1 0n`), 3 seconds each, and `GOAL  n0` while waiting for a new Match.
</details>

## Inputs

<details><summary>Why two flip-flops on each button?</summary>

The first can go metastable if the button changes at the clock edge; the second samples it a cycle later, once it has settled.
</details>

<details><summary>Do you debounce the buttons?</summary>

The 60 Hz sampling is slower than the bounce, and Start reacts to an edge, so no separate debouncer is needed.
</details>

<details><summary>How does P2 play?</summary>

A web page in Chrome or Edge sends one byte per key over the board's USB serial port at 115200 baud. The FPGA receives it with a UART receiver, decodes it into a Turn or Start and passes it to the game clock.
</details>

<details><summary>How does the UART receiver read a byte?</summary>

It waits for the start bit's falling edge, then reads each of the 8 bits in its middle by counting 724 pixel clocks per bit; a byte with a bad stop bit is dropped.
</details>

<details><summary>Why a web page instead of a keyboard on the board?</summary>

The laptop is already connected for programming, and that cable carries a serial port. A keyboard on the board's USB port would also work, through a PS/2 receiver and a scan-code decoder, but the port takes only one keyboard for both Players.
</details>

## Clocks and IP

<details><summary>How is the pixel clock made?</summary>

Vivado's Clocking Wizard IP (one MMCM): 100 MHz × 28.375 ÷ 4 ÷ 8.5 = 83.456 MHz, the closest it can get to 83.46.
</details>

<details><summary>How is the 60 Hz clock made?</summary>

A counter on the pixel clock flips a register every 695,466 cycles (59.99997 Hz), and that register drives a global clock buffer (BUFG).
</details>

<details><summary>What IP does the design use?</summary>

The Clocking Wizard, and the Block Memory Generator for the Bike and Reward ROMs. The Arena, the sun table and the HUD icons are memories written in SystemVerilog.
</details>

## Testing and Vivado

<details><summary>How did you test it?</summary>

Self-checking testbenches for each module, 12 whole-design scenarios that check the VGA and display pins, a build script that runs all 37 and only writes the bitstream if timing passes, then a board check of each bitstream.
</details>

<details><summary>How much of the FPGA does it use?</summary>

1,458 LUTs (2.3 %), 903 flip-flops (0.7 %), 3 Block RAM tiles (2.2 %), 1 MMCM, 3 BUFGs, 41 pins, no DSPs.
</details>

<details><summary>Does it meet timing?</summary>

Yes: worst setup slack +2.761 ns at 83.46 MHz, worst hold slack +0.093 ns, no failing paths.
</details>

<details><summary>How much power does it use?</summary>

About 0.22 W by Vivado's estimate: 0.12 W dynamic (most of it the MMCM) and 0.10 W static.
</details>

## Links, timing and latency

<details><summary>How do multi-bit values cross between the clocks?</summary>

The sender holds the data still and flips a toggle; the toggle crosses through two flip-flops; when the receiver sees it change, it copies the data.
</details>

<details><summary>Why a toggle and not a pulse?</summary>

A one-cycle pulse at 83 MHz lasts 12 ns, far too short for the 60 Hz side to see. A toggle stays changed.
</details>

<details><summary>Where does 11.982 ns come from?</summary>

One pixel clock period: 1 / 83,455,882 Hz. Every path on the pixel clock must fit in it.
</details>

<details><summary>What was the 11.7 ns figure?</summary>

The drawing-to-pin path of an early prototype with no output register: 11.67 to 11.78 ns of 11.98, only about 0.3 ns spare. The final design registers the outputs.
</details>

<details><summary>What did you pipeline?</summary>

The VGA outputs, the memory reads (2 pixels ahead), the per-line background values, the Trail stripes and the HUD colour. The worst path is now 9.1 ns, with 2.76 ns spare.
</details>

<details><summary>How long from a button press to the screen?</summary>

About 50 to 200 ms, mostly waiting for the next Step; the hardware path itself is 2 to 3 game ticks plus at most one frame.
</details>
