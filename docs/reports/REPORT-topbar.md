# The see-through top bar (29 December 2026)

> Replaced on 29 December 2026 by upstream's top bar (every page, Light Tint, Hide on Scroll): REPORT-upstream-dec29.md.

System > Display Settings > **Top Bar** (the + on):

- **Auto-Hide** (default): see-through, and off while Calculate's history is looked through (UP from the input line). SHIFT and ALPHA bring it back.
- **See-Through**: always there, the history runs on under it.
- **Casio**: solid, as before. With the + off it is always this.

This is in Calculate (CAS too, the same screen). The Working page and lists still have the solid bar: they scroll by whole lines or rows, so there is nothing half under the bar to show.

## How

- `calc.c`: `vtop` is the first row the history is drawn on (23 under Casio's bar, 0 else); the bar is drawn after it. `bar_away` is Auto-Hide's state. To change when it hides, change `away` in `draw_screen` and `bar_away` in `keep_visible`.
- `theme.c`: `theme_glass_take()` keeps the frame's first 23 rows, `theme_glass_lay()` lets them through the bar's black. Light is mixed in VRAM (3/8). A theme's bar stays solid in VRAM and `theme_row` mixes, so the page colours and the background picture come through. The share is the most that keeps the bar's text 4.5:1 (`glass_k` in `frame_bars`); a theme with no room (Femboy) gets 1/8.
- 18 KB from the heap, once. No room: the bar stays solid.

Test: `cgos/tests/topbartest.py`. Simulator only, not run on a calculator.
