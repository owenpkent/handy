# Gush 2 holder concepts (2026-11-29)

Four rough concepts for a fresh Gush 2 holder, to compare before one is built properly. They are
sketches: not checked, not for printing (B and the pod stand-ins have non-manifold edges). Each
holder comes with a `_pod.stl` stand-in of the Gush 2 (54 x 106 mm, from the spec sheet).

![concepts](gush_concepts.png)

| | Concept | Holder size (mm) | Idea |
|---|---|---|---|
| A | Upright cup | 120 x 120 x 55 | Pod stands closed end down, opening up, in a cup on a wide round foot; finger notch to lift it out. |
| B | Adjustable angle | 82 x 110 x 103 | Half-pipe cradle on an axle between two side plates; a pin in one of five holes sets the tilt (0 to 60°). |
| C | Lap saddle | 149 x 109 x 51 | Block with an 18 mm arch underneath to sit across the lap; pod in a 30° channel on top. |
| D | Ring on a post | 124 x 124 x 94 | Open-top ring (42 mm gap) grips the pod's middle at 30°, on a 20 mm post and a wide foot. |

Rebuild and re-render (from this folder):

```sh
blender -b --python build_concepts.py -- .
python render_concepts.py . gush_concepts.png
```
