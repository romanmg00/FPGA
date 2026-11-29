# CS-256 Tron: study guide for the demo

How the final game works, block by block, with the questions the TAs and the professor are likely to ask. The source of truth is the final build, `game_top_final_29nov.bit` (the image in the board's flash since 29 November 2026). The sections go from the most important parts of the game to the supporting details. [Quick Q&A.md](Quick%20Q%26A.md) has the same material as short questions and answers, and [README.md](README.md) has the numbers on one page.

Figures are in [figures/](figures/). Each has a white-background copy for printed reports (`*_light.png`).

## Contents

1. [The game in one page](#1-the-game-in-one-page)
2. [The major blocks and the two clocks](#2-the-major-blocks-and-the-two-clocks)
3. [VGA output](#3-vga-output)
4. [Drawing the picture](#4-drawing-the-picture)
5. [Bikes: sprites, rotation and sliding](#5-bikes-sprites-rotation-and-sliding)
6. [The game's state machines](#6-the-games-state-machines)
7. [Points, Lives and the Points Goal](#7-points-lives-and-the-points-goal)
8. [The Arena memory and the Trails](#8-the-arena-memory-and-the-trails)
9. [Rewards and the LFSR](#9-rewards-and-the-lfsr)
10. [The HUD](#10-the-hud)
11. [The 7-segment Scoreboard](#11-the-7-segment-scoreboard)
12. [Inputs: buttons, switches, reset and P2's web page](#12-inputs-buttons-switches-reset-and-p2s-web-page)
13. [Clocks and IP](#13-clocks-and-ip)
14. [Testing](#14-testing)
15. [Vivado project summary](#15-vivado-project-summary)
16. [From a press to the screen](#16-from-a-press-to-the-screen)
17. [Linking the blocks: 2FF and the link modules](#17-linking-the-blocks-2ff-and-the-link-modules)
18. [Timing and pipelining: the 11.982 ns budget](#18-timing-and-pipelining-the-11982-ns-budget)
19. [Who did what](#19-who-did-what)

---

## 1. The game in one page

Two Players each steer a Bike on a grid of 16 × 16 px Cells. A Bike moves one Cell per Step, and a Step happens every 8 ticks of the 60 Hz game clock: 133 ms, or 7.5 Cells per second. Every Cell a Bike has been on stays as its Trail until the Round ends. The playable Arena is 78 × 44 Cells inside a 16 px white wall.

A Bike that drives into a wall, any Trail or the other Bike Crashes. The crashed Player loses one Life, and if only one Bike crashed, the other Player gets 3 Points (the Survival Bonus). A Crash stops both Bikes in that Step. The crashed Bike then blinks for 2 seconds, and the next Round waits for Start.

Three Rewards sit on the Arena: two worth +1 (yellow gems) and one worth +3 (a green star). A Bike that drives onto one takes its Points, and a new one appears on an empty Cell.

A Match starts with 3 Lives and 0 Points each. It ends when a Player reaches the Points Goal (10, 20, 30 or 40, picked with SW15 and SW14 before the Match) or a Player loses the last Life. If both reach the Goal in the same Step, or both lose their last Life in the same Step, the one with more Points wins; equal Points is a Draw.

| Control | What it does |
|---|---|
| BTNU, BTNR, BTND, BTNL | Turn P1 |
| W, A, S, D on P2's web page | Turn P2 |
| BTNC, or Space or Enter on the page | Start a Round, or a new Match after one ends |
| SW0 | Pause: the game stops, the video keeps running |
| SW15, SW14 | Points Goal for the next Match |
| CPU_RESET | Reset the game |

The picture is 1280 × 800 at 60 frames per second: a synthwave background (sky bands, a striped sun, a pulsing violet grid), the Trails, the Rewards and the two Bike sprites. The 64 px band at the top is the HUD (each Player's Points and Lives, and a play or crown icon). The eight 7-segment digits show the Points and the Lives, 3 seconds each.

How it meets the demo marks:

| Demo criterion | Where in the game |
|---|---|
| User control of a moving object, respecting boundaries (2.5) | Bikes steered by buttons and the web page; walls end the Round |
| A map or multiple objects and interactions (2.5) | The Arena memory with Trails, Crashes between Bikes and Trails, Rewards |
| Extra features: other board inputs and outputs (2) | 7-segment Scoreboard, switches for Pause and the Goal, USB-UART web controller |
| Sprites from a memory block (2) | Bike and Reward sprites from Block Memory Generator ROMs |
| Creative design (1) | Synthwave look, Bikes that slide between Cells, HUD, blinking Crash |

Who: the rules were agreed by both on 20 October 2026. Two later changes came from board playtests: 8 ticks per Step (Roman, 16 November) and both Bikes stopping in a Crash (Alan, 16 November).

---

## 2. The major blocks and the two clocks

![The major blocks](figures/overview.png)

The design is a handful of large blocks, each running one part of the game:

- **Inputs**: the board's buttons and switches, the reset button, and P2's web page over the USB cable.
- **Game logic**, on the slow game clock (`clk_juego`, about 60 Hz): the Match and Round state machines, the movement and Crash checks, the Points and Lives, and the slide of each Bike between Cells.
- **Arena memory**, on the fast pixel clock (`clk_pix`, 83.46 MHz): one 4-bit code per Cell (empty, wall, Trail, head, Reward), with the controller that writes it and places the Rewards.
- **Video output**, on `clk_pix`: the VGA counters and sync, the drawing of each pixel, the sprite memories and the HUD.
- **Scoreboard driver**, on `clk_pix`: scans the eight 7-segment digits.

The two clocks exist because the two halves have different jobs. The video must produce one pixel every clock cycle, so it runs at the pixel clock. The game only has to change once per frame, and running it at 60 Hz makes its timing simple: a Step is 8 ticks, the Crash pause is 120 ticks, a Scoreboard view is 180 ticks. The course handout suggests exactly this split (a fast pixel clock for drawing and a slow clock for the game logic).

Where data passes from one clock to the other, it goes through a **link block** (the yellow tags in the figure). Section 17 explains how they work. Everything else in a block shares one clock and needs no special care.

Likely questions:

- *Why does the Arena memory run on the fast clock, if it holds game state?* Because the drawing reads it at every pixel to colour the Trails and Rewards, and the fast clock can clear all 8192 Cells in 0.1 ms. The game logic asks it for what it needs (the Cells around each head) and gets the answer 4 ticks later.
- *Could everything run on one clock?* Yes, with a 60 Hz enable on the pixel clock. The handout and the TAs asked for a separate slow game clock, and a separate clock keeps every game counter in plain ticks.
- *What is `game_top`?* The top-level module: it holds the clocks, the reset, the input synchronizers, and connects every block. It contains no game logic of its own.

Who: Roman wrote the first `game_top`, the clock Wizard and the video path; Alan the reset and synchronizers, the counter game clock, and the integration of the Arena, Match, Scoreboard, UART and HUD. Both connected their blocks in `game_top`.

---

## 3. VGA output

![One VGA frame](figures/vga_frame.png)

A VGA monitor draws the picture one pixel at a time, left to right and top to bottom. Besides the 1280 × 800 visible pixels, each line and each frame has time where nothing is drawn (the porches) and a sync pulse that tells the monitor to start a new line or frame. The design produces exactly one pixel per clock cycle, so the timing is two counters:

- `hcnt` counts 0 to 1679 along a line (1680 cycles per line).
- `vcnt` counts 0 to 827, adding one each time `hcnt` wraps (828 lines per frame).
- `hsync` is low while `hcnt` is 0 to 135; `vsync` is high while `vcnt` is 0 to 2. These polarities are the ones this video mode uses.
- The visible window is `hcnt` 336 to 1615 and `vcnt` 27 to 826. The current pixel is `curr_x = hcnt − 336` and `curr_y = vcnt − 27`, so the top-left visible pixel is (0, 0) and the last is (1279, 799).
- `vga_out` forces the colour to 0 outside the visible window, whatever the drawing logic asks for. Monitors use the black level during blanking as their reference.
- `vga_out` registers its outputs: the colour and both sync signals leave through flip-flops, one cycle after they are computed. Because sync and colour are delayed by the same cycle, they stay aligned.

The numbers: 1680 × 828 = 1,391,040 clock cycles per frame. At 83,455,882 Hz that is 59.996 frames per second, a line rate of 49.7 kHz and 11.98 ns per pixel.

The colour on the board is 12 bits (4 red, 4 green, 4 blue), turned into analog voltages by resistor networks on the Nexys A7.

Likely questions:

- *Why 1280 × 800?* It is the course's video mode, with its 83.46 MHz pixel clock.
- *How do you get `curr_x` and `curr_y`?* Subtract the start of the visible window from the counters. They are only meaningful inside the window; outside it the colour is forced to 0 anyway.
- *Why are `hsync` and `vsync` registered?* So the pins change cleanly at the clock edge, and so the long path that decides a pixel's colour ends in a flip-flop instead of at a pin (section 18).
- *What would happen with the wrong sync polarity?* The monitor would not lock to the mode, or would show the picture shifted.
- *How did you test it?* `vga_out_tb` checks the sync pulse widths, the line and frame lengths and that the colour is 0 outside the visible area; `game_top_tb` checks the pins of the whole design.

Who: Roman (counters and `vga_out`, then a stable image on the board with the Clocking Wizard).

---

## 4. Drawing the picture

![Drawing layers](figures/draw_layers.png)

`drawcon` decides the colour of each pixel from `curr_x` and `curr_y`. It is one priority chain: the first layer that claims the pixel gives its colour.

1. **Border and walls**, white. The 10 px border runs around the whole screen. The 16 px walls are the Arena's edge Cells (left and right columns, and the rows above and below the playable area).
2. **HUD band**, the top 64 rows. Its colour comes from `hud_layer` (section 10).
3. **Bike 1**, then **Bike 2**: their sprites (section 5).
4. **Rewards**: a 16 × 16 image filling the Reward's Cell.
5. **Trails**: cyan for P1, orange for P2, with light diagonal stripes.
6. **Grid lines** every 32 px, violet, and a dimmer **glow** on the pixels next to each line.
7. **Sun**, under the grid.
8. **Sky**, the rest.

The background:

- **Sky.** Six horizontal bands of 128 px. Each band's colour is a dark blue-violet that gets a little brighter towards the bottom.
- **Sun.** A circle of radius 160 px centred at (640, 432). Its rows are stored in a 321-entry table, `sun_rows.mem`; each entry holds whether the row is lit, the half width of the sun on that row, and its colour. The colour goes from yellow at the top to magenta at the bottom, and eight unlit rows cut stripes into the lower half, thicker towards the bottom. The table is read once per line, so for each pixel the logic only checks whether `curr_x` is between the row's left and right edge. The sun does not move or blink.
- **Grid pulse.** A 5-bit counter counts frames. Its top two bits pick one of four violet shades (dark, medium, bright, medium), so each shade lasts 8 frames and the whole cycle 32 frames: about 0.53 s, almost two pulses a second.
- **Trail stripes.** A pixel of a Trail is light when (x + y − 2 × frame) mod 64 is less than 6. That makes 6 px diagonal stripes every 64 px that slide 2 px every frame.

Rewards and Trails come from the **Arena memory**: `drawcon` asks for the code of the Cell under the pixel and colours it by code (2 = P1 Trail, 4 = P2 Trail, 8 to 10 = Rewards). The memory, like the sprite ROMs, answers 2 clock cycles later. So `drawcon` asks for the pixel 2 to the right of the current one (`curr_x + 2`), and the answer arrives exactly when that pixel is drawn.

Sprite colours use two keys: `000` is transparent (the layer below shows through), and `0F0` (pure green) is replaced by the Player's colour, cyan `0DF` for P1 or orange `F80` for P2. The +1 gem is tinted yellow and the +3 star neon green.

Likely questions:

- *How do you decide a pixel's colour?* A chain of `if`/`else if` in one combinational block, from the top layer down. Each layer is a comparison of `curr_x`/`curr_y` with a region, or a lookup in a memory.
- *Why read the memories 2 pixels ahead?* The Block RAMs have a 2-cycle read latency. Reading the pixel 2 to the right means the data comes back in the cycle that pixel is drawn, so nothing is shifted.
- *How is the sun made?* From a table with one entry per row (lit or not, half width, colour), generated offline. Each pixel compares its x with the row's two edges.
- *Why are the grid lines drawn over the sun but under the Trails?* That is the order of the priority chain: it makes the sun look like it is behind the grid, and keeps the Trails readable.
- *How does the grid pulse?* A frame counter's top bits choose one of four colours; no extra clock or timer.
- *What is drawn where two things overlap?* Whatever is higher in the list. A Bike covers its own Trail, a Trail covers the grid.

Who: Roman wrote `drawcon` and the synthwave background (grid, glow, sky, sun). Alan added the Trails from the Arena memory, the transparent sprite colour, the sliding Trail stripes, and the per-line sun and sky registers. The Reward drawing was written by Alan in Roman's block and merged by Roman, who changed the +3 star to neon green after seeing it on the board. The 10 px border is Roman's.

---

## 5. Bikes: sprites, rotation and sliding

![One sprite, four Headings](figures/sprite_rotation.png)

**Sprite memory.** Each Bike is a 32 × 32 picture with 12-bit colour, stored in a ROM (`bike_rom`) generated with Vivado's Block Memory Generator from `bike_synth.coe`: 1024 words of 12 bits, read latency 2. There is one ROM per Bike, so both can be read in the same cycle.

**Where it is drawn.** A Bike occupies one 16 × 16 Cell, but its sprite is 32 × 32. The sprite box starts 8 px up and to the left of the Cell, so the Bike is centred on its Cell. Crashes are decided on the Cell, not on the sprite's pixels.

**Rotation.** The ROM only holds the Bike pointing up. The address is the row (5 bits) and column (5 bits) of the pixel inside the box. For the other Headings, `drawcon` swaps and inverts those two 5-bit numbers, where inverting a 5-bit number x gives 31 − x:

| Heading | Address |
|---|---|
| Up | {row, column} |
| Right | {31 − column, row} |
| Down | {31 − row, 31 − column} |
| Left | {column, 31 − row} |

This is wiring and inverters, with no extra memory and no arithmetic.

**Sliding.** The game moves a Bike one whole Cell (16 px) per Step. Drawn like that, it looked choppy on the board. `bike_glide` draws each Bike sliding from its previous Cell to the new one over the 8 ticks of a Step, 2 px per tick. The game itself is unchanged: Turns and Crashes are still decided on Cells. What the Player sees lags the game by one Step, and a jump of more than one Cell (back to the start of a Round) is drawn at once.

**A whole frame with one position.** The game clock and the video are not in step, so the Bike positions could change while the screen is half drawn (tearing). `pos_link` carries the positions and Headings to the pixel clock and switches them only at row 800, the first row after the visible area. Every frame is drawn with one set of positions.

**Blink after a Crash.** During the 2 s Crash pause, the crashed Bike is hidden every other 16 frames, together with its Player's digits in the HUD. Pause (SW0) freezes the blink.

Likely questions:

- *How do you rotate the sprite?* By swapping and inverting the row and column address bits, so one ROM serves all four Headings.
- *Why is the sprite 32 px if the Cell is 16 px?* A bigger sprite is easier to see; it is centred on the Cell, and only the Cell counts for Crashes.
- *How do you make a pixel transparent?* Colour `000` in the sprite data is not drawn; the layer below shows.
- *Why two ROMs and not one?* Both Bikes can be on the same line, and one single-port ROM can give only one pixel per cycle.
- *How does the sliding work?* After t ticks of a Step, the drawn square has moved 16t/8 = 2t px towards the new Cell. It is computed on the 60 Hz clock and registered, so it adds nothing to the pixel path.
- *What is tearing and how did you avoid it?* Part of a frame showing old positions and part new ones. `pos_link` only updates the positions during vertical blanking.

Who: Roman made the sprites, the `bike_rom` IP and the rotation, moved the sprite reads 2 pixels ahead, wrote `pos_link` and added the Crash blink. Alan wrote `bike_glide` and tied the blink to the HUD's. Alan proposed the sliding with 6 ticks per Step; Roman chose 8 ticks after playing it on the board (16 November), and both agreed.

---

## 6. The game's state machines

Two state machines run the game, both on the game clock.

### The Match: `match_fsm`

![The Match FSM](figures/fsm_match.png)

An animated version is [fsm_match.mp4](figures/fsm_match.mp4).

| State | Meaning | Leaves when |
|---|---|---|
| `s_idle` | After reset: waiting for the first Start | Start is pressed: go to `s_new` |
| `s_new` | One tick: new Match (Points 0, Lives 3, Bikes to their starts) | Always, next tick: `s_go` |
| `s_go` | One tick, so the Round machine sees Start released | Always: `s_start` |
| `s_start` | Waits until the Arena is prepared (walls, heads, Rewards) | The Arena answers: release the Round, go to `s_play` |
| `s_play` | The Round is running | A Crash: `s_crash`. Points Goal reached without a Crash: `s_match` |
| `s_crash` | The 2 s Crash pause | Pause over and the Match goes on: `s_ready`. Match over: `s_match` |
| `s_ready` | Waiting for Start for the next Round | Start: `s_start` |
| `s_match` | Match over, final result shown | Start: `s_new` |

Start is a rising edge of BTNC or a Space/Enter from P2's page. SW0 (Pause) holds the state, and the one-tick actions wait while paused.

### One Round: `round_fsm`

![The Round FSM](figures/fsm_round.png)

An animated version is [fsm_round.mp4](figures/fsm_round.mp4).

`round_fsm` has four states: `s_release` (wait until Start is released, so holding the button cannot start the next Round), `s_wait` (Bikes held at their starts), `s_run` (the Bikes move), and `s_crash` (the Crash pause). Its outputs are `load` (keep the Bikes at their starting Cells) and `run` (the Bikes may move). Its Start is the one-tick release from `match_fsm`, not the button itself, and a new Match resets it back to `s_release`.

### Steps, Turns and Crashes

- **Steps.** `step_counter` gives a one-tick pulse every 8 ticks while the Round runs. A second `step_counter` with 120 ticks times the 2 s Crash pause.
- **Turns.** `bike_move` keeps each Bike's Cell, Heading and **Pending Turn**. A button press is accepted only if it is 90° from the current Heading (a reversal would drive into the Bike's own Trail, so it is ignored). The latest valid press replaces the Pending Turn, and at the next Step the Bike turns and moves. Because a press is checked against the current Heading and not the Pending Turn, two quick presses (up, then left, while going right) cannot add up to a reversal. If several buttons are held at once, the order is Up, Right, Down, Left.
- **Crashes.** At each Step, `position_logic` looks at the Cell each Bike is about to enter. A Bike Crashes if that Cell is outside the walls, if both Bikes enter the same Cell, if it enters the Cell the other Bike is on (a swap), or if the Arena memory says that Cell is a wall, a Trail or a head. Both target Cells are checked before either Bike moves, so the order of the Bikes never matters. If either Bike crashes, neither moves in that Step.
- **Pause.** SW0 stops the Step counters, the Turns and the Match state; the video, the Scoreboard scan and the HUD keep running.
- **Reset.** CPU_RESET returns everything to `s_idle`, with the Bikes at their starts.

Likely questions:

- *Why two state machines?* The Round machine (move, Crash, wait) was written first and works on its own; the Match machine sits above it and decides when a Round may start and when the Match is over.
- *Moore or Mealy?* `round_fsm` is Moore: `load` and `run` come from the state alone. `match_fsm` is mostly Moore, but its one-tick outputs also check Pause, and the Round release also checks that the Arena has answered, so strictly those outputs are Mealy-style.
- *Why the one-tick states `s_new` and `s_go`?* `s_new` resets the Points, Lives and Bikes for one tick; `s_go` makes Start low for a tick so the Round machine leaves `s_release`.
- *Why does `s_start` wait?* A new Round must not start until the Arena has been cleared and the Rewards placed; that takes about 4 ticks.
- *How do you stop a 180° turn?* A Turn is valid only if its direction changes axis (up/down versus left/right), checked against the current Heading.
- *What if both Bikes crash in the same Step?* Both lose a Life and neither gets the Survival Bonus.
- *Why do both Bikes stop when one crashes?* With the sliding drawing, the survivor moving one more Cell looked like the hit Bike was pushed. Stopping both matches what the Players expect.

Who: Roman wrote `round_fsm`, `step_counter`, `bike_move` and `position_logic` (one Bike, then two with Crashes). Alan added the Crashes into Trails, both Bikes stopping on a Crash, the Rewards being taken, and the Goal ending a Round. Alan wrote `match_fsm`.

---

## 7. Points, Lives and the Points Goal

`score_unit` keeps each Player's Points and Lives and the Match result. It is a set of registers updated on any Step with a Crash or a Reward:

- A Crash costs the crashed Player one Life.
- If exactly one Bike crashed, the other Player gets +3 (the Survival Bonus).
- A Reward taken adds +1 (gem) or +3 (star).
- After the update, the result is decided: first anyone at or over the Goal; if both, more Points wins and equal Points is a Draw. Otherwise a Player with no Lives left loses; if both are out in the same Step, more Points wins.

The Points Goal comes from SW15 and SW14 (00 = 10, 01 = 20, 10 = 30, 11 = 40). It follows the switches only while waiting for a new Match, so it is fixed from the moment Start is pressed until the Match ends. Points are 6 bits: the most a Player can have is 39 + 3 + 3 = 45, at a Goal of 40.

Likely questions:

- *Is the score a state machine?* No, registers with an update rule; the Match state machine reads its `match_over` output.
- *When can you change the Goal?* Only before a Match. Moving the switches during a Match has no effect until the next one.
- *What does the winner see?* A crown in the winner's colour in the HUD (white for a Draw), and the final Points and Lives on the Scoreboard.

Who: Alan (`score_unit`, with the Match and Scoreboard work).

---

## 8. The Arena memory and the Trails

![One Arena request](figures/arena_request.png)

A Trail can cover thousands of Cells, too many for registers. The Arena is a memory with one 4-bit code per Cell:

| Code | Meaning |
|---|---|
| 0 | Empty |
| 1 | Wall (also every Cell outside the playable area) |
| 2, 3 | P1 Trail, P1 head |
| 4, 5 | P2 Trail, P2 head |
| 8, 9, 10 | Reward slots 0, 1, 2 (+1, +1, +3) |

The screen is 80 × 50 Cells (1280 / 16 by 800 / 16). The memory is addressed by `{cy, cx}`: 6 bits of row and 7 bits of column, a 128 × 64 grid of 8192 Cells, of which the screen uses 80 × 50. Using a power of two for the width means the address is just the two coordinates side by side, with no multiplication. 8192 × 4 bits is 32 Kbit, one Block RAM.

The memory has two ports:

- **Port A** belongs to `arena_ctrl`, the only block that writes the Arena. It also reads it.
- **Port B** belongs to `drawcon`, which only reads, to draw the Trails and Rewards.

`arena_ctrl` runs on the fast clock and serves one request at a time:

- **Prepare** (a new Round): clear all 8192 Cells (empty inside the playable area, wall everywhere else), write both heads, place the three Rewards.
- **Step**: turn both old heads into Trail, write the new heads, and place a new Reward for each one taken.
- Both then read the four Cells around each head (8 codes) and send them back.

The game side, `arena_link`, sends the heads after every Step and when a Round is prepared. The codes come back 4 game ticks after the Step, long before the next Step 8 ticks later. `position_logic` uses the code of the Cell in front of each Bike: anything other than empty or a Reward is a Crash.

Likely questions:

- *Why a memory and not registers?* 3,432 playable Cells with 4 bits each; a Block RAM holds them all and the drawing can read it at every pixel.
- *Why only one writer?* Two blocks writing the same memory at once could corrupt it; with one writer, every change goes through one ordered sequence.
- *How does the game know there is a Trail in front of the Bike?* After each Step, the Arena sends back the codes of the four Cells around each head; the code in the direction of travel decides the next Step.
- *How long does a request take?* A Step about 20 fast cycles (0.25 µs), a Prepare about 8,200 cycles (0.1 ms), and the worst case with three hard Reward searches 0.7 ms. All are much shorter than one 16.7 ms tick.
- *Why are the wall Cells in the memory if the walls are already drawn?* So the Crash check is the same for all obstacles: a wall reads as code 1, just like a Trail reads as 2 or 4.

Who: Alan (`arena_map`, `arena_ctrl`, `arena_link`, the Trails and the Crashes into them).

---

## 9. Rewards and the LFSR

![The LFSR](figures/lfsr.png)

Rewards are placed pseudo-randomly with a **linear feedback shift register** (LFSR): a 32-bit register that shifts left by one, where the new bit 0 is the XOR of bits 31, 21, 1 and 0. Those taps are the polynomial x³² + x²² + x² + x + 1, which is maximal length: the register goes through all 2³² − 1 non-zero values before repeating.

- **One draw** is 32 shifts, done in a single clock cycle (32 copies of the XOR network in a row).
- **The candidate Cell** is the low 13 bits of the register, read as `{cy, cx}`, exactly an Arena address.
- `arena_ctrl` reads that Cell. If it is empty (code 0), the Reward goes there. If not (a wall, a Trail, a Bike, another Reward, or outside the screen, which reads as wall), it draws again. After 64 failed draws it scans the memory from the last candidate for the first empty Cell. If there is none, that Reward stays absent until the next Round.
- Because the candidate is checked and written inside the same request, nothing can change the Arena in between.
- **Seed.** The register starts at `0x1D2C3B4A`. On the board it also steps on every idle clock cycle, 83 million times a second, so where the Rewards go depends on the exact moment Start is pressed. For tests, a fixed-seed mode restarts it at the seed at each new Match, so a simulation always gets the same Cells (the figure shows them).

A Bike that drives onto a Reward takes it: `position_logic` sees code 8, 9 or 10 in front of the Bike, `score_unit` adds the Points, and `arena_link` tells the Arena which slots were taken so it places new ones.

Likely questions:

- *Why an LFSR?* It is a few flip-flops and XOR gates, gives a long non-repeating sequence, and is easy to reproduce in a test.
- *Is it really random?* No, it is deterministic. On the board the player's timing makes it unpredictable, because the register runs at 83 MHz while waiting for Start.
- *Why those taps?* They make a maximal-length sequence for 32 bits.
- *How do you make sure a Reward never lands on a Trail or a wall?* The candidate Cell is read first and only an empty Cell is accepted.
- *Why place it inside the Arena request?* So the codes sent back to the game already include the new Reward, and nothing writes the memory between the check and the write.

Who: Alan (the placement in `arena_ctrl`, the scoring and the Points Goal). The Rewards being drawn and taken were written by Alan in Roman's `drawcon` and `position_logic`, and Roman reviewed and merged them.

---

## 10. The HUD

The top 64 rows are the HUD, drawn by `hud_layer`:

- **Points**: two seven-segment digits per Player, each 16 × 32 px, built from rectangles (one per segment). The same `sevenseg` decoder as the board's display says which segments are lit. P1 is on the left in cyan, P2 on the right in orange.
- **Lives**: three diamonds per Player, hollow once a Life is lost.
- **Centre icon**: a "play" triangle that blinks while the game waits for Start, and after the Match a crown in the winner's colour (white for a Draw).
- The icons are 16 × 16 bitmaps in a small table (`hud_icons.mem`, 64 words of 16 bits: 4 icons × 16 rows).
- The values are copied once per frame (at row 800), so a frame never mixes two scores.
- The colour of each pixel is worked out one pixel early and registered, and anything that depends only on the line is registered once per line. This keeps the HUD out of the long timing path.

Likely questions:

- *Why segment rectangles and not a font ROM?* Ten digits are seven comparisons each; a ROM would add a memory read to the pixel path for no gain.
- *Where do the HUD's numbers come from?* The same copy of the Points and Lives that feeds the 7-segment Scoreboard, so both always agree.

Who: Alan wrote `hud_layer`; the HUD was Roman's block in the plan, and he accepted this design on 27 November. Roman added the crashed Bike's blink, and Alan made it follow the HUD's blink signal so the Bike and its digits blink together.

---

## 11. The 7-segment Scoreboard

The eight digits show, 3 seconds each:

- **Points**: `P2 nn  P1 nn` (P2 on the left four digits, P1 on the right four).
- **Lives**: `L2 0n  L1 0n`.
- **Goal** (only while waiting for a new Match): `GOAL  n0`. Moving SW15 or SW14 then jumps straight to this view.

How it works:

- `seg7_view` (game clock) chooses the view every 180 ticks.
- `seg7_link` carries the Points, Lives and view to the pixel clock.
- `seg7_driver` turns them into eight digit codes, and `multidigit` lights **one digit at a time**: all eight digits share the same seven segment wires, and each has its own anode. A 17-bit counter on the pixel clock moves to the next digit every 2¹⁷ cycles (1.57 ms), so all eight are refreshed every 12.6 ms (about 80 times a second). The eye sees all eight lit.
- `sevenseg` decodes a 4-bit value into segments: 0 to 9, plus P, L, G and A for the labels. Segments and anodes are active low (0 lights them).

Likely questions:

- *How do eight digits work with seven segment pins?* Time multiplexing: one digit at a time, fast enough that persistence of vision shows them all.
- *Why scan on the pixel clock and not a slow clock?* The counter's overflow is used as an enable on the pixel clock, so no new clock is created.
- *Why does the Goal view only appear between Matches?* The Goal can only change then; during a Match the Points and Lives matter more.

Who: Alan, from his homework 1 (`multidigit`, `sevenseg`), with the P, L, G, A letters and the views added. The Goal view came from Alan's board check on 12 November, and Roman accepted it on 14 November.

---

## 12. Inputs: buttons, switches, reset and P2's web page

**Buttons and switches.** Each one is an asynchronous signal: it can change at any moment, unrelated to the clock. Each goes through `sync_2ff`, two flip-flops in a row on the clock that uses it (section 17). The buttons and SW0, SW14, SW15 are synchronized to the game clock. Sampling at 60 Hz (every 16.7 ms) also acts as a debouncer, because a button's bounce lasts a few milliseconds. Start reacts to a rising edge, so holding BTNC starts only one thing. BTNC's synchronizer is not reset, so a Start held through a reset does not count as a new press.

**CPU_RESET.** The red reset button is active low. It is inverted once and brought into each clock domain by its own `board_reset_sync`, which also holds the reset for the first cycles after the FPGA is configured.

**P2's web page.** `p2_controller.html` runs in Chrome or Edge. It uses the browser's Web Serial API to open the board's USB serial port (the same micro-USB cable used for programming) at 115200 baud, 8 data bits, no parity, 1 stop bit. It sends one byte per key press: `w`, `a`, `s`, `d`, a space, or a carriage return for Enter, and nothing for a held key's auto-repeat. On the FPGA:

1. `sync_2ff` brings the serial line into the pixel clock.
2. `uart_rx` waits for the falling edge of the start bit, waits half a bit, checks the start bit is still low, then reads the 8 data bits in the middle of each one. A bit lasts 724 pixel clocks (83,455,882 / 115,200 = 724.4). If the stop bit is not high, the byte is dropped.
3. `uart_decode` turns the byte into a command: one of four Turns, or Start. Any other byte is ignored.
4. `uart_link` passes the command to the game clock, where it lasts 2 ticks.

### Why a web page and not a keyboard plugged into the board?

The choice was made early because the board is always connected to a laptop anyway (for programming and power), and that cable already carries a serial port. It was not forced by anything; a keyboard on the board would also work.

How a direct keyboard would work: the Nexys A7 has a USB host port (J5). A small microcontroller on the board (a PIC24) talks USB to the keyboard and passes it to the FPGA as the old PS/2 keyboard protocol, on two wires (clock and data). The FPGA design would need a PS/2 receiver (11-bit frames: start bit, 8 data bits, odd parity, stop bit, clocked by the keyboard at about 10 to 17 kHz) and a scan-code decoder: a key sends a code when pressed and `F0` followed by the code when released, and the arrow keys add an `E0` prefix.

| | Keyboard on the board | Web page over USB-UART (what we built) |
|---|---|---|
| Hardware | A USB keyboard; no laptop needed during play | A laptop with Chrome or Edge, connected by the programming cable |
| Players | One keyboard for both: the port takes a single device | P2 has the laptop's keyboard; P1 has the board's buttons |
| FPGA logic | PS/2 receiver, parity, scan codes with make, break and extended prefixes | UART receiver and a 10-entry byte decoder |
| Limits | Only simple (boot-protocol) keyboards; cheap keyboards can miss some keys pressed together | The browser tab must have focus; Web Serial only exists in Chromium browsers such as Chrome and Edge |
| Delay | About 1 ms | USB plus 87 µs per byte, about 1 ms |

Either way, a key reaches the game logic in 2 to 3 ticks, the same as a board button.

Likely questions:

- *Why two flip-flops?* The first flip-flop can go metastable when the input changes right at the clock edge; the second gives it a full clock period to settle.
- *Do you debounce the buttons?* Sampling at 60 Hz is slower than the bounce, and Start uses edge detection, so no extra debouncer is needed.
- *How does the UART receiver find the bits?* It detects the start bit's falling edge, then samples each bit in its middle by counting 724 pixel clocks per bit.
- *What happens if a byte is corrupted?* A wrong stop bit drops the byte; an unknown byte is ignored.
- *Could P2 use a keyboard on the board instead?* Yes, see the table above.

Who: Alan (`sync_2ff`, `board_reset_sync`, the UART receiver, decoder and link, and the web page). Roman wrote the first button handling in the moving-block step.

---

## 13. Clocks and IP

![Two clocks from one crystal](figures/clock_tree.png)

**The pixel clock** comes from Vivado's **Clocking Wizard** IP (`clk_wiz_0`), which uses one MMCM (mixed-mode clock manager) in the FPGA. From the board's 100 MHz oscillator it multiplies by 28.375 and divides by 4 (an internal 709.375 MHz), then divides by 8.5 to give 83.455882 MHz. The course asks for 83.46 MHz; the MMCM gets as close as its dividers allow, 0.005% off, which the monitor does not notice.

**The game clock** is a 20-bit counter on the pixel clock. It flips a register every 695,466 cycles, so the register is a square wave of 83,455,882 / (2 × 695,466) = 59.99997 Hz. That register drives a **BUFG**, a global clock buffer, so the game clock reaches every flip-flop through the FPGA's clock network with low skew. Vivado is told it is a clock derived from the pixel clock (divided by 1,390,932), so the timing analysis covers it.

Why a counter and not a second Clocking Wizard: the Clocking Wizard's lowest output is about 4.7 MHz, so it could not make 60 Hz directly and a counter would be needed anyway. The TAs agreed on 5 November that one Wizard and a counter is enough.

**Memory IP**: the sprite ROMs come from Vivado's **Block Memory Generator**, as single-port ROMs loaded from `.coe` files (one 12-bit colour per line, row by row):

| IP | Size | Instances | Content |
|---|---|---|---|
| `bike_rom` | 1024 × 12 bits | 2, one per Bike | The Bike pointing up |
| `reward_rom` | 512 × 12 bits | 2, one per image | Words 0 to 255 the +1 gem, 256 to 511 the +3 star |

Both have the output register on, so a read takes 2 cycles; that is why the drawing reads 2 pixels ahead.

Other memories are written in SystemVerilog and inferred by Vivado: the Arena (a Block RAM), the sun's row table and the HUD icons (small enough to become logic, loaded with `$readmemh`).

The build script creates the Wizard and the ROMs from Vivado's IP Catalog with Tcl, so the build works on any Vivado version from the same settings.

Likely questions:

- *Why is the clock 83.455882 MHz and not exactly 83.46?* The MMCM's multiply and divide values come in steps of 1/8; this is the closest it can make.
- *What is a BUFG and why use it?* A global clock buffer. A clock made by logic must go through one so it reaches every flip-flop at nearly the same time.
- *What is a `.coe` file?* A text file with the memory's initial contents, one value per line; the ROM is loaded with it when the FPGA is configured.
- *What latency does the ROM have and how do you handle it?* 2 cycles; the address is for the pixel 2 to the right.
- *Why not generate the 60 Hz with a clock enable?* That would also work. The handout asks for a slower clock for the game logic, and the TAs approved the counter.

Who: Roman generated the Clocking Wizard (first stable image on the board) and the `bike_rom` and `reward_rom` IP. Alan replaced the second Wizard with the counter game clock after the TA meeting, and made the build script create the IP from Tcl.

---

## 14. Testing

- **Module testbenches.** Almost every module has a self-checking testbench that compares its outputs with what it should do and stops with an error if they differ (for example `uart_rx_tb` sends every byte value with ±2 % and ±3 % baud error, glitches and framing errors; `hud_layer_tb` checks every pixel of the HUD band for all Points and Lives).
- **Whole-design scenarios.** `game_top_tb` runs the full design from its pins and checks the VGA colours, the sync signals and the 7-segment outputs in 12 scenarios: idle, Steps, Turns, a head-on Crash, a wall Crash, short and long resets, a complete Match, Pause, Rewards, P2's UART keys, and a U-turn sent over UART.
- **The build script** runs all 37 simulations in Vivado's simulator, then synthesis and implementation, and writes the bitstream only if timing is met and the clock-crossing checks are clean.
- **A Python model** of the game was used to compare the Reward placement: with the fixed seed, the first Prepares place the Rewards on the same Cells as the model.
- **Board checks.** Every bitstream kept in the repository has a dated checklist of what was seen on the board. The final one was checked on 29 November, loaded from the flash.
- For speed, simulations use simple stand-ins for the Clocking Wizard and the ROMs; the real IP is only in the synthesized design.

Likely questions:

- *How did you test without the board?* Simulation first: each block alone, then the whole design from its pins, with the expected picture computed by the testbench.
- *How do you know the timing is right?* Vivado's routed timing report: every path meets its clock with margin (section 15).

Who: each wrote the testbenches for their own blocks. Alan wrote `game_top_tb` and the build script.

---

## 15. Vivado project summary

Device: Artix-7 `xc7a100tcsg324-1` (Nexys A7-100T). Routed design, Vivado 2025.2.

| Resource | Used | Available | Use |
|---|---:|---:|---:|
| LUTs | 1,458 | 63,400 | 2.3 % |
| Flip-flops | 903 | 126,800 | 0.7 % |
| Block RAM tiles | 3 | 135 | 2.2 % |
| of which RAMB36 | 1 | | the Arena |
| of which RAMB18 | 4 | | 2 Bike ROMs, 2 Reward ROMs |
| DSP slices | 0 | 240 | 0 % |
| I/O pins | 41 | 210 | 19.5 % |
| Global clock buffers (BUFG) | 3 | 32 | pixel clock, game clock, MMCM feedback |
| MMCM | 1 | 6 | the Clocking Wizard |

- The largest blocks: `position_logic` (417 LUTs, most of it the two `bike_move`), the VGA counters with the comparisons that use them (257), `arena_ctrl` (213), `drawcon` (158) and `pos_link` (135).
- 41 pins and not 54: Vivado removes switches that drive nothing (SW1 to SW13).
- **Timing** (setup): worst slack **+2.761 ns**, no failing paths. Hold: worst slack +0.093 ns. The worst path is from the horizontal counter to the HUD colour register: 9.135 ns of the 11.982 ns period (section 18).
- **Power**: 0.218 W in total, 0.120 W dynamic (0.101 W of it the MMCM) and 0.098 W static; junction temperature about 26 °C. This is Vivado's estimate without switching data.
- **Clock crossings** (`report_cdc`): no critical crossings; every crossing is covered by a constraint.
- **DRC**: 0 violations.

Likely questions:

- *Why so little of the FPGA?* The game is simple logic; the only big storage is the Arena, which fits in one Block RAM.
- *Why no DSP slices?* There is no multiplication: positions are Cells times 16 (a shift), and the address is the coordinates side by side.
- *What is slack?* How much earlier than needed the data arrives at a flip-flop. Positive slack means the design works at that clock.

---

## 16. From a press to the screen

![From a press to the screen](figures/input_to_screen.png)

What happens when P1 presses BTNR while going up:

1. The button reaches the game clock through two flip-flops: 1 to 2 ticks.
2. `bike_move` stores it as the Pending Turn on the next tick.
3. It waits for the next Step, 0 to 7 more ticks. This is most of the delay.
4. At the Step the Heading changes and the Bike moves to the Cell on its right. `bike_glide` starts sliding the drawn Bike, and `arena_link` sends the new heads to the Arena.
5. `pos_link` copies the new Heading and position to the pixel clock, and they are used from the next frame (at most one frame, 16.7 ms).
6. During that frame, each pixel's colour reaches the VGA pins one clock (12 ns) after `drawcon` chooses it.

In total about 50 to 200 ms, set mostly by the Step rate. For P2 the key travels through the browser, USB and the serial line (87 µs for one byte), then `uart_link` brings it to the game clock in 2 to 3 ticks, and the rest is the same.

Likely question:

- *How long from a press to the screen, and what limits it?* About 50 to 200 ms; the limit is the 8-tick Step, by design. The hardware path itself takes 2 to 3 ticks.

---

## 17. Linking the blocks: 2FF and the link modules

![A link block](figures/link_block.png)

Signals that cross between the game clock and the pixel clock (or come from the outside world) need care: a flip-flop that samples a signal just as it changes can go **metastable**, its output undecided for a short time.

**One bit: two flip-flops (`sync_2ff`).** For a button, a switch or the serial line, two flip-flops in a row. The first may go metastable; the second samples it one clock later, after it has settled. The flip-flops are marked `ASYNC_REG` so Vivado places them next to each other.

**Several bits: a toggle and a copy (the link modules).** Two flip-flops per bit is not enough for a number: the bits could be caught in different cycles, giving a value that is half old and half new. Instead:

1. The sending side writes the data into a register and keeps it still.
2. It flips one **toggle** bit.
3. The toggle crosses through `sync_2ff`.
4. The receiving side sees the toggle change and copies the data, which has been stable for many cycles by then.

A toggle is used instead of a one-cycle pulse because a pulse on the 83 MHz clock (12 ns) is far too short for the 60 Hz side to see; a toggle stays changed until the next message.

The four link modules:

| Link | From → to | Carries |
|---|---|---|
| `pos_link` | game → pixel | Bike positions and Headings, switched at row 800 so a frame uses one set |
| `seg7_link` | game → pixel | Points, Lives, view, Goal and the HUD flags (26 bits) |
| `arena_link` and `arena_ctrl` | both ways | Heads and Rewards taken to the Arena; 8 neighbour codes back, with a second toggle |
| `uart_link` | pixel → game | P2's command, with an answer toggle so a second command waits |

The timing constraints tell Vivado these paths are crossings: the data and toggle paths must arrive within one pixel period (11.982 ns), and the external inputs are only timed up to their first flip-flop.

Likely questions:

- *What is metastability?* When a flip-flop's input changes too close to the clock edge, its output can stay between 0 and 1 for a while. A second flip-flop gives it time to settle.
- *Why not put two flip-flops on every bit of a bus?* The bits could settle on different cycles and give a wrong mixed value. One toggle decides when the whole bus is copied.
- *How do you know you covered every crossing?* Vivado's clock-crossing report shows no unsafe crossing, and the build script checks the constraints cover every bit.

Who: Alan wrote `sync_2ff`, `board_reset_sync`, `seg7_link`, `arena_link` and `uart_link`; Roman wrote `pos_link`.

---

## 18. Timing and pipelining: the 11.982 ns budget

**Where 11.982 ns comes from.** The pixel clock is 83,455,882 Hz, so one cycle is 1 / 83,455,882 = 11.982 ns. A signal leaving a flip-flop on one clock edge must pass through all its logic and wiring and arrive at the next flip-flop before the next edge, less a little for clock jitter and setup time. That is the budget for every path on the pixel clock, and the same number bounds every crossing in section 17.

**The 11.7 ns figure.** It comes from Alan's early prototype of the full game (29 October), where the colour went from the drawing logic straight to the VGA pins with no register. That path (counter → comparisons → layer choice → output pin) took 11.67 to 11.78 ns of the 11.98 ns, leaving about 0.3 ns; with Vivado's default settings it once failed by 0.36 ns. The output pin buffer alone took about 3.5 ns. Any change to the drawing could have broken the timing.

**How the final design keeps it short (pipelining).** Pipelining means putting a register in the middle of a long path, so each part has a whole clock cycle:

- `vga_out` registers the colour and the sync signals, so the pins are driven straight from flip-flops.
- The memories (Arena, Bike and Reward ROMs) have output registers and are read 2 pixels ahead.
- Things that only change once per line (the sky colour, the glow colour, the sun's edges and colour for that row) are computed one cycle early and registered; each pixel only compares `curr_x` with them.
- The Trail stripe and the HUD colour are worked out for the next pixel and registered.
- The Bike slide's arithmetic runs on the 60 Hz clock and is registered. When it was in the pixel path, the slack dropped to +0.062 ns.
- The sprite rotation is only wiring, and the HUD digits are drawn from comparisons instead of a font memory.

**Result.** The worst path in the final design is 9.135 ns (2.48 ns of logic, 6.66 ns of routing, 8 logic levels), from the horizontal counter to the HUD colour register. After clock skew, jitter and setup, the data must arrive by 11.000 ns and arrives at 8.239 ns: **2.761 ns of slack**.

Likely questions:

- *What is the critical path?* The horizontal counter to the HUD colour register, 9.1 ns of 12 ns.
- *What did you pipeline?* The VGA outputs, the memory reads, the per-line background values, the stripes and the HUD colour.
- *What is the cost of pipelining?* Latency: each register delays the data a cycle, so the drawing reads ahead to compensate. In a video stream that costs nothing visible.
- *What would happen if timing failed?* The colour bits might not settle in their pixel, giving fringes at the edges of sprites and Cells, or a wrong pixel.

---

## 19. Who did what

The team agreed the rules on 20 October 2026 and split the work: Roman the video, sprites and movement; Alan the Match, scoring, Arena, Rewards, inputs, Scoreboard and integration. Later changes were agreed between the two after board playtests.

| Block | Roman | Alan |
|---|---|---|
| VGA counters and `vga_out` | Wrote them | |
| Clocking Wizard | Generated it | Replaced the second Wizard with the counter game clock |
| `drawcon` and the background | Wrote it: grid, glow, sky, sun, border, sprite reads 2 px ahead | Trails from the Arena, transparency, Trail stripes, per-line registers, Reward drawing |
| Bike sprites, `bike_rom`, `reward_rom` | Made the art and the IP | |
| `bike_glide` (sliding) | Chose 8 ticks per Step | Wrote it |
| `pos_link` | Wrote it | Reset fix |
| `position_logic`, `round_fsm`, `step_counter`, `bike_move` | Wrote them | Crashes into Trails, both Bikes stop on a Crash, Rewards taken, Goal ends the Round |
| `match_fsm`, `score_unit` | | Wrote them |
| Arena (`arena_map`, `arena_ctrl`, `arena_link`) and the LFSR | | Wrote them |
| HUD (`hud_layer`) | Accepted the design; added the crashed Bike's blink | Wrote it; the Bike blinks with its digits |
| Scoreboard (`seg7_*`, `multidigit`, `sevenseg`) | Accepted the Goal view | Wrote them, from homework 1 |
| Inputs, reset, UART and the web page | First button handling | Wrote them |
| Constraints, build script, `game_top_tb` | Pin constraints from Digilent's file | Timing constraints, build script, top-level testbench |
