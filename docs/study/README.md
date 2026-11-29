# Study folder for the demo

Material for explaining the final game (`game_top_final_29nov.bit`) to the TAs and the professor:

- [Study Guide.md](Study%20Guide.md): each part of the design explained, most important first, with likely questions and who did what.
- [Quick Q&A.md](Quick%20Q%26A.md): the same as short questions with hidden answers, for self-testing.
- [figures/](figures/): diagrams for the guide and the reports, each in a dark version and a white-background `*_light.png` copy, plus two short animations of the state machines.

## The numbers on one page

| What | Value |
|---|---|
| Board, FPGA | Nexys A7-100T, Artix-7 `xc7a100tcsg324-1` |
| Video | 1280 × 800, 60 frames/s, 12-bit colour |
| Pixel clock | 83.46 MHz requested, 83,455,882 Hz achieved (100 × 28.375 ÷ 4 ÷ 8.5); 11.982 ns per pixel |
| Line and frame | 1680 cycles per line, 828 lines, 1,391,040 cycles per frame |
| Sync | `hsync` low for `hcnt` 0 to 135; `vsync` high for `vcnt` 0 to 2 |
| Visible window | `hcnt` 336 to 1615, `vcnt` 27 to 826 |
| Game clock | counter flips every 695,466 pixel cycles: 59.99997 Hz, through a BUFG |
| Step | 8 ticks = 133 ms = 7.5 Cells/s; drawn sliding 2 px per tick |
| Crash pause | 120 ticks = 2 s; the crashed Bike blinks 16 frames on, 16 off |
| Cell | 16 × 16 px; screen 80 × 50 Cells; playable 78 × 44 |
| Sprites | Bike 32 × 32, Reward 16 × 16, 12-bit colour; `000` transparent, `0F0` Player colour |
| Arena memory | 8192 Cells × 4 bits, one RAMB36; address {cy 6 bits, cx 7 bits} |
| Cell codes | 0 empty, 1 wall, 2/3 P1 Trail/head, 4/5 P2 Trail/head, 8/9/10 Rewards |
| Rewards | +1, +1, +3; LFSR taps 31, 21, 1, 0; up to 64 draws, then a scan |
| Match | 3 Lives; Survival Bonus +3; Points Goal 10, 20, 30 or 40 from SW15, SW14 |
| Scoreboard | 3 s per view; one digit every 1.57 ms, all eight every 12.6 ms |
| UART | 115200 baud, 8N1, 724 pixel clocks per bit, 87 µs per byte |
| Resources | 1,458 LUTs (2.3 %), 903 FFs (0.7 %), 3 BRAM tiles (2.2 %), 0 DSP, 41 I/O, 3 BUFG, 1 MMCM |
| Timing | WNS +2.761 ns, WHS +0.093 ns; worst path `hcnt` → HUD colour, 9.135 ns |
| Power | 0.218 W (0.120 dynamic, 0.098 static) |

## A 10-minute walk-through

1. Play a Round on the board while saying what the game does (section 1).
2. The block diagram: the two clocks and what runs on each (section 2).
3. VGA timing and how a pixel's colour is chosen, with the layers figure (sections 3 and 4).
4. Sprites from ROM and the rotation trick (section 5).
5. The Match and Round state machines (section 6).
6. The Arena memory, Trails and Rewards with the LFSR (sections 8 and 9).
7. The extras: HUD, Scoreboard, P2's web page (sections 10 to 12).
8. Testing and the Vivado summary if asked (sections 14 and 15).

## Redrawing the figures

The figures are drawn with Manim Community 0.22.1 from `figures/figures.py` (stills) and `figures/fsm_scenes.py` (the state machines), with the shared look in `figures/tron_style.py`. `figures/frame_model.py` works out the frame in the layers figure from `drawcon`'s rules and the sprite data; it is a model, not a screen capture. From `docs/study/figures/`:

```bash
uv run --project ~/manimations --locked manim render -qh -s figures.py Overview
STUDY_THEME=light uv run --project ~/manimations --locked manim render -qh -s figures.py Overview
```

The scenes are `Overview`, `ArenaRequest`, `VgaFrame`, `ClockTree`, `DrawLayers`, `InputToScreen`, `LinkBlock`, `Lfsr` and `SpriteRotation` in `figures.py`, and `MatchFSM` and `RoundFSM` in `fsm_scenes.py`. Manim writes to its media folder; copy the PNG into `figures/` under the name the guide uses.
