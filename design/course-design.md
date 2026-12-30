# Crazy Shot course design

## One park, 18 holes

Use **Hole 01** through **Hole 18** on screen. *Windmill Hollow* is the project's art-direction shorthand. The windmill belongs to Hole 01. Give each subsequent hole its own recognisable landmark and arrange the landscape around its particular rail layout.

Reuse timber, foliage, stone and water tiles throughout the park. What changes from hole to hole is the silhouette of the lane, the landmark and its position. A player should be able to recall “the hole by the bridge” from the picture alone.

## The visual system

| Element | Treatment |
| --- | --- |
| Tee | A cooler green patch with two red markers and a single bright ball. |
| Cup | A dark opening and a clear pin against a pale pear-green apron. |
| Bankable rails | Terracotta timber with a continuous honey-coloured inner edge. Place the collision surface on that edge, including diagonal faces. |
| Surrounds | Put the landmark beyond the rail. Keep the playable turf quiet enough to track the ball and its short aim line at 160 × 144. |
| HUD | Deep teal with cream pixel lettering and a two-digit hole number. Keep par and the current hole’s stroke count visible beside the golfer portrait. On the scorecard, rank completed rounds by total strokes, lowest first. |

## Give the player a clue

Compose each hole so one feature draws the eye towards a useful stretch of rail. On Hole 01 the bright rail beside the millpond can stand out against the dark water. On Hole 02, the abutment of a twin-arch stone aqueduct meets the first angled rail. A waterfall sits outside the opposite rail. Leave the precise contact point and angle for the player to discover.

When reviewing a new layout, look at the native-size screen first. Can the player find the tee, cup and bankable edge at a glance? Then play the putt and check that the rebound matches the visible rail.

The [Hole 01 study](previews/Crazy-Shot-Hole-01.png) shows the approved direction at native size and enlarged. The [playable Hole 01](previews/Hole-01-playable.png) shows the tee as rendered by the ROM. The [playable Hole 02](previews/Hole-02-playable.png) shows the second tee beside the aqueduct. When revising either timber outline, update its two edge traces in `design/build_mill_rails.py` and run the script to regenerate the collision table.


## Closing four · holes 06–09

Boathouse opens up after the zigzag. The long left bank faces a dock that blocks a straight shot. Twin Falls turns the crossing itself into a bank shot: the inside rails of the turf bridge run at 45° between the cascades. Sundial has four live diamond faces under the shadow and a 90° turn at the upper-left rail. Castle gates ends in a shared courtyard above the locked keep. The left passage is 21 pixels wide, the right 25.

<details>
<summary>Native layouts and reproducible shots</summary>

Coordinates are pixels from the top left of the 160 × 144 screen. Angles run clockwise from right. Start each par route at the tee’s default heading. Tap A for every shot except the last, then hold and release A for full power. Each ace is a single full shot.

| Hole | Tee → cup | Par route | Ace | Ace contacts near |
| --- | --- | --- | --- | --- |
| 06 | (74,119) → (75,44) | 216° → 294° | 222° | (32,81) |
| 07 | (65,41) → (93,121) | 96° → 30° → 82° | 88° | (66,83), (90,83) |
| 08 | (38,113) → (116,55) | 0° → 310° | 270° | (38,56) |
| 09 | (89,121) → (79,41) | 306° → 270° → 222° | 126° | (82,129), (42,73), (72,31) |

The bridge and islands can split a row into several spans. [Closing rails](../plugins/putting/engine/src/states/closing_rails.c) tests finite faces in the order below, closing each outline back to its first point. The sight and ball use the same two-pixel inset, including rounded endpoints. Keep the honey stripe against these coordinates when editing the backgrounds.

- **06 rail**: (30,29) (101,29) (118,46) (118,57) (89,57) (70,76) (70,95) (79,104) (118,104) (118,133) (30,133)
- **07 rail**: (15,29) (79,29) (87,39) (68,58) (104,94) (143,94) (143,132) (56,132) (56,108) (88,108) (40,60) (15,60)
- **08 rail**: (18,73) (60,31) (129,31) (144,46) (144,94) (105,133) (32,133) (18,119)
- **08 island**: (59,78) (76,61) (93,78) (76,95)
- **09 rail**: (40,29) (122,29) (122,99) (145,99) (145,132) (15,132) (15,99) (40,99)
- **09 island**: (61,62) (97,62) (97,93) (86,104) (72,104) (61,93)

</details>

## Round and save layout

The nine-hole card totals par 22 and ranks by strokes, not relative to par. SRAM bank 3 reserves two 31-byte slots at `0xA200` for version 4. The newest valid nine-hole slot supplies both records and initials. Only if neither slot is valid does the loader import initials from the newest valid five-hole slot (version 3 at `0xA100`), falling back to the two-hole slots (version 2 at `0xA040`). Version 1 totals at `0xA000` have no initials. Confirming the third letter writes the alternate nine-hole slot and commits its tag last.
