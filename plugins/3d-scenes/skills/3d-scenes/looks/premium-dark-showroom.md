# Look — Premium dark showroom (الكراج الفخم)

**Status:** Validated (2026-12-29, Blender 5.2, Cycles): matched to a reference picture by numbers, then applied to a second scene with another hero. User approved the result as the quality bar for new scenes.
**Code:** `scripts/premium_dark_look.py` (every number below is its default). **Textures:** Poly Haven, CC0: `hangar_concrete_floor`, `oak_veneer_01` (diff, rough, nor_gl).

## The idea in one line
A black room, one warm wall, a dark floor that softly mirrors the hero, and light whose edges melt. The hero is drawn by its reflections, not by brightness.

## What each surface does
| Surface | Rough or smooth | What it reflects | Values |
|---|---|---|---|
| Floor | Rough concrete under a smooth clear coat | The hero and the warm wall, blurred. **Never the lamps** | grey .165 · base roughness .42–.60 · Coat 1, IOR 2.0, Coat Roughness .07–.135 · clouds ±21 % at 1 m and at 20 cm · Normal .12 |
| Warm wall | Satin | Nothing readable | Boards 20 cm, gap 3.4 cm sunk 4.5 cm and black, edge bevel 4 mm, tone ±13 % per board, grain pulled 45 % toward one colour, saturation .86 |
| Black wall | Matte | Nothing | grey .0085, clouds ±20 %: 8–10 of 255 in the picture, never 0 |
| Paint | Smooth, a little blurred | The soft lines | base .004 · Roughness .42 · Coat 1, Coat Roughness .075 |
| Glass | Black | One soft line | base .004 · Roughness .085 |
| Lamps on the hero | Chrome bowl + clear glass | Highlights | bowl metallic 1, roughness .16; only the lamp itself emits (3.2) |

## Light: four jobs, four groups
| Group | What | Rule |
|---|---|---|
| Soft lines ×3 | Each = five area lights inside one another (10, 17, 25, 35, 48 cm wide), 27/25/14 W on a 4.6 m hero, along it, at the ceiling | **Light linking: hero only.** One hard tube looks cheap and shows as a white bar in the floor |
| Room soft box | 7 × 4 m, 300 W, behind and above the hero, plus a weak one (62 W) over its front | Hidden from reflections (Cycles: `visible_glossy` off; EEVEE: Specular 0). Brighter behind than in front, so the floor falls dark toward the camera |
| Wall washers | Warm spots (1, .88, .73) every 1.75 m, 31 W at the far end down to 7 W near the eye | 98° cone, blend 1 |
| Small track lamps | 5–6 dots at the top of the black wall | Hidden from reflections; Bloom .35 so that they are not stuck-on dots |

World almost black (.001). AgX – Medium High Contrast, exposure 0.

## Taking it to a new scene (other hero, other place)
1. Keep: floor recipe, soft lines, the four groups, one warm surface against black, AgX look.
2. Change freely: the hero, the room's shape, the warm material (walnut, brass, terracotta), the camera.
3. `light_hero` scales the lines to the hero's size. Then slide them until the line falls on the glass or along the best edge: where it reflects is what matters, not where it stands.
4. A small or matte hero needs more watts than a glossy car: raise `watts` until the edge line reaches 180–220 of 255.
5. Check: compare with `scripts/compare_regions.py` against an approved frame of this look.

## What made it look ordinary at first
Guessed lens (33 mm, the hero glued to the wall) · 7 cm slats · matte floor · floor mirroring the tubes as white bars · one hard tube per line · the window glass material on the headlights · white dots without glow. Each one is a default or a guess; the measured version fixed them one by one.

## Limits
- Hero black when the set is shown as a **collection instance** in EEVEE: set **Light Threshold** to 0.00001 and the shadow pool to 1 GB before blaming light linking (it is lost only for lights inside the instance). Still black → render the set's own scene.
- Checked in Cycles. EEVEE: raytracing on, and look at one real frame before promising the same floor.
