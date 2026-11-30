# S-36 Area follow-ups — acceptance

The manual 3D pass for [step 36](../pillars/P-7-engaging/slices/S-36-area-followups/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first.

## Step 36 — Area follow-ups

> Roadmap step 36, the area layer's follow-ups to step 35. An outdoor dungeon's way in is now a
> **cliff opening** that stands tall for its width (no opening under 0.48 of its width, any race):
> a giant's scarp face is 209 u high and a dragon's 201 u, with the hill behind rising to it. A
> Tunnel that runs past the bar (380 u) tries the plan's next layout (task 1). The face stands no
> farther out than the hill's reach (task 1). An unpinned generate whose area strands ground draws
> a fresh seed (task 3). A ruin wall's fallen block lies against the wall's low end (task 4).

### How to run a case

1. Open the lead's page: <http://localhost:5180/> on this machine, or
   <http://192.168.0.16:5180/> from another device on the network. No orange "doesn't match"
   banner should show at the top.
2. Click the case's link. Until [step 41](../pillars/P-1-web-app/slices/S-41-web-followups/tasks.md)
   task 7 lands, the link opens the page without filling anything: set the Controls by hand
   instead (**Controls** mode; the values are under each case; leave everything else as it is)
   and click **Generate**.
3. Wait for the zone (2 to 45 s), then hide the Controls with the **›** button just right of
   **Controls**, so they don't cover the view. The view starts at the **south edge, facing
   north**, so an **east** way in is on your right and a **west** one on your left.
4. Click **Map** (top bar): the green arrow labelled "Cliff opening" is the way in (the map has
   north up). Close it and fly there.
5. Click the view to look around (Esc lets go). **W A S D** move, **E** or **Space** rises,
   **Q** sinks, hold **Shift** to go slowly, **R** goes back to the start. The **Room IDs** toggle
   (on by default) labels the rooms, so you can find room_0 inside.

Answer each check with yes or no, plus anything that looks wrong. Every case below was rebuilt on
master `c20e6aa` and passed the gate on its first build.

### AF.1 — A giant's cliff opening (case a)

[**Open case a**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=30&seed=7&generate=1):
Zone type **Outdoor dungeon**, Race **Giant**, Rooms **30**, Seed **7**. Takes about 40 s.

The way in is on your **left** (west): a cliff opening **300 u wide and 185 u tall** in a face
about 209 u high. A Tunnel runs about 250 u down into the hill to room_0.

- [ ] **[MUST]** Does the opening read as a tall, giant-sized cave mouth in a cliff, not a
      letterbox slot?
- [ ] **[MUST]** Is the rock over the opening solid, with no seam of sky?
- [ ] **[MUST]** Fly up and look at the hill: does it rise from the top of the face as a sloping
      back, rather than a wall standing alone? Does a 209 u cliff look right for a giant's hill?
- [ ] **[MUST]** Fly in through the Tunnel to room_0 and back out: nothing blocks the way and
      nothing would need a jump.

### AF.2 — A dragon's cliff opening (case b)

[**Open case b**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=dragon&room_count=12&seed=3&generate=1):
Zone type **Outdoor dungeon**, Race **Dragon**, Rooms **12**, Seed **3**. About 12 s.

The way in is on your **left** (west): **237 u wide, 177 u tall**. Its Tunnel is the longest
here, about 290 u, down to room_0.

- [ ] **[MUST]** Does it read as the same kind of cliff opening as case a, at a dragon's scale?
- [ ] **[MUST]** Fly the Tunnel in and out: does it read as a passage into the hill, not a
      corridor to nowhere, with nothing needing a jump?

### AF.3 — A human one beside them (case c)

[**Open case c**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&seed=1&generate=1):
Zone type **Outdoor dungeon**, Seed **1**, nothing else changed (5 rooms, human). About 2 s.

The way in is on your **right** (east): a small cliff opening, **74 u wide, 85 u tall**, its
Tunnel climbing about 120 u up to room_0.

- [ ] **[MUST]** Side by side with cases a and b: do all three read as the same kind of cliff
      opening, each at its race's size?

### AF.4 — The map's arrow (cases a to c)

- [ ] **[MUST]** For each case, click **Map** (the **Way in** layer is on): the arrow points
      through the entrance on the same side as the 3D view (W, W, E), and hovering it reads
      "Cliff opening, *N* u wide, *N* u tall" with the sizes above.

### Cases d and e moved to step 37

Step 36's cases d (giant 12, seed 1) and e (dragon 12, seed 1) built Mouths. Step 37 turned both
into cliff openings, so walk them as [step 37's cases a and c](S-37-entrance-followups.md).

### Known, not this step

- **Case a has a quality warning** (a room with 6 corridors where the band allows 5). It comes from
  its room graph, which was the same before this step.
- **Nothing here has been looked at in the 3D viewer or the map yet.**

<details>
<summary>Measures (for reference)</summary>

From each build's `.spec.json`, area and map. Each case is one Controls request with only the
fields shown, every other control at its default (fortress, graph, moderate, Decor none). The
opening's height over its width is h/w; stock's p10 is 0.48. "Before" is `6707ae7`, the slice's
opening commit.

| Case | Request body | Opening, w × h (h/w) | Tunnel, run | Room 0 floor | Before |
|---|---|---|---|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 7}` | 300 × 185 u (0.62), W | 40 × 55 u, 253 u | −126 u | 300 × 86 u (0.29) |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 12}, "seed": 3}` | 237 × 177 u (0.75), W | 40 × 52.5 u, 287 u | −109 u | 237 × 68 u (0.29) |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon"}, "seed": 1}` | 74 × 85 u (1.14), E | 18 × 15 u, 118 u | 47 u | the same |

Hills: a radius 3279 u, b and the old e 1920 u, c 250 u. Rooms: a 30 (floors −402 to −112 u),
b 12 (−375 to −95 u), c 5 (−66 to 47 u). Rebuilt on `c20e6aa`: a 38.9 s, b 12.2 s, c 2.3 s, the
same openings.

</details>
