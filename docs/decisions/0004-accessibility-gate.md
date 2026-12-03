# ADR 0004: automatic accessibility gate for screens

**Date:** 2026-12-03 · **Status:** accepted

## Context
The first mock screens had text over other elements and text that was hard to read. Mikael asked for contrast and
collision control so that elements stay visible and never collide. Checking by eye missed cases. The painted textures
also make the "real" contrast lower than the flat colours suggest.

## Decision
Two layers, both in the kit:
1. **Prevent (kit.js).**
   - Text colours are derived from WCAG contrast. For each theme colour the kit computes the best ink to write on it
     (`--ink-*`) and a readable version of the colour as text on the page (`--text-*`) or on a card (`--stext-*`).
   - The "page" is the measured light/dark extremes of the painted background, not one flat colour, and it follows the
     mood.
   - Lists flow in `stack` (no manual y), and cards with a number badge reserve its space.
2. **Detect (tools/audit_screens.py).** Every screen in every theme is rendered and checked on real pixels:
   - **Contrast:** at least 4.5:1, or 3:1 for large text. Measured only under the glyphs (screenshot with text minus
     without text), at the 10th percentile.
   - **Collisions:** text against text by ink band, and text against painted shapes, strokes and axes, unless the shape
     belongs to the text's own element.
   - **Minimum size:** 30 px in the frame.
   - **Safe zone:** y 360–1420, x 40–960.

   `tools/check_kit.sh` runs it and also renders known-bad screens (`kit/tests/bad_screens.js`) that must fail, one per
   rule, as a test of the test.

## Consequences
- 166 issues on the first run → 0, by fixing the components rather than each screen.
- Each rule needed tuning to stop false positives without hiding real problems:
  - line boxes are taller than the letters;
  - an arrow's bounding box covers a whole diagonal;
  - a highlight swipe sits under its own word on purpose.
- Only end states are checked; transient overlaps during entrances are not.
