# Building a new TRIPOLI-4® input deck — strict procedure

Follow this file **from top to bottom, in order**. Do not skip a step. Do not reorder blocks. Do not write anything that is not in a template below or in the user guide (`docs/`, paths relative to the `tripoli4` skill folder).

The file has 5 parts:

- **Part A**: 6 rules that apply to every line of the deck.
- **Part B**: the 10 steps to write the deck, one block per step, each with a template.
- **Part C**: the final audit, done before you give the deck to the user.
- **Part D**: a complete example deck.
- **Part E**: errors already seen, with the message the code prints and the fix.

---

## Part A — The 6 rules

### Rule 1 — Line 1 is `LANG ENGLISH`

```
LANG ENGLISH
```

- It must be the **first line of the file**. Nothing before it, not even a comment (ch. 1.3, `docs/01-generalities.md`, PDF p. 22).
- Without it, the code reads keywords in "old" mode (French/English mix).
- Use only English keywords: `TITLE`, `ENDGEOM`, `SOURCES_LIST`, `END_SCORE`. Never `TITRE`, `FINGEOM`, `LISTE_SOURCES`, `FIN_SCORE`. To translate an old deck, use `docs/48-translation-keywords.md` (columns: English | French | Default (old)).
- Keywords are UPPERCASE. Spaces, indentation and empty lines are free (ch. 4, PDF p. 32).

### Rule 2 — Comments: `//` only, and only just before a keyword or a name

- Use only `//`. Do not use `COMMENT … COMMENT` or `/* … */` (ch. 6.1, `docs/06-using-comments-and-inserting-files.md`, PDF p. 45–46).
- A comment line may only be placed **just before a keyword** (or a composition / grid / response name).
- A comment line must **never** be placed between a keyword and the numbers it is waiting for.

```
// Concrete slab                 <- RIGHT: the comment is just before the keyword VOLU
VOLU 2 COMBI 5 0 0 30 SMASH 1 1 ENDV

VOLU 2 // concrete slab          <- WRONG: VOLU still waits for its data
COMBI 5 0 0 30 SMASH 1 1 ENDV

POINT_WISE 300 AIR 2
// nitrogen and oxygen           <- WRONG: the parser waits for 2 isotope/concentration pairs
N14 1.900E-5 O16 9.7457E-6
```

Safe rule: put comments **only between two complete items** (between two `VOLU … ENDV`, between two compositions, between two blocks).

### Rule 3 — `TITLE` is the line right after `GEOMETRY`

```
GEOMETRY
TITLE <one line describing the case, max 256 characters>
// comments are allowed only from here
```

- `TITLE` is mandatory. No comment between `GEOMETRY` and `TITLE` (ch. 7.2, PDF p. 50; ch. 6.1.4; App. B step B, PDF p. 525).

### Rule 4 — Every list starts with its COUNT

TRIPOLI-4 never reads a bare list. It reads **a count, then exactly that many elements**. A missing or wrong count is the most frequent error. The code then complains about a word far from the real mistake ("next word is …").

**How to write any list, every time:**

1. Write the elements first.
2. Count them.
3. Write the count **before** the elements.
4. Check: the count equals the number of elements.

What counts as "one element":

| List | One element is | Example | Count |
|---|---|---|---|
| Volumes (GEOMCOMP, COLOR, SMASH, VOLUME LIST…) | 1 volume number | `AIR 3 1 4 7` | 3 |
| Isotopes in a composition | 1 pair `isotope concentration` | `N14 1.9E-5 O16 9.7E-6` | 2 |
| Grid bounds | 1 bound value | `20. 1. 1.E-11` | 3 (= 2 groups + 1) |
| `FRONTIER` | 1 **pair** of volumes | `1 2 4 -1` | 2 |
| `POINT LIST` | 1 triplet `x y z` | `0 0 0 10 0 0` | 2 |
| Block level (`COMPOSITION`, `SOURCES_LIST`, `RESPONSES`, `GRID_LIST`, `SCORE`, `BOUNDARY_CONDITION`, `COLOR`) | 1 complete entry | 4 materials | 4 |

**All places where a count is required** (v12 guide):

| Block / keyword | Syntax | The count is | Guide |
|---|---|---|---|
| `SMASH` / `VMINUS` / `INTE` / `UNION` | `SMASH nb vol(1)…vol(n)` | number of volumes | ch. 7.8, PDF p. 72–80 |
| `COLOR` | `COLOR nb(colors)`, then per line `<COLOR> nb vol(1)…vol(n)` | number of colours, then number of volumes | ch. 7.12.1, PDF p. 102 |
| `CHECK_GEOM` | `LIST nb(points)` | number of points | ch. 7.13.2, PDF p. 105 |
| `SCAN_GEOM_1D` / `SCAN_GEOMCOMP` | `PATH nb(paths)` | number of paths | ch. 7.13.3–4, PDF p. 106–107 |
| `CHECK_TRACKING` | `… nb(paths)` | number of paths | ch. 7.13.5, PDF p. 107 |
| `VOLSURF` | `SURFACE nb …` / `VOLUME nb …` | number of surfaces / volumes | ch. 8, PDF p. 119 |
| `BOUNDARY_CONDITION` | `nb(conditions)`, one line each | number of conditions | ch. 9.2, PDF p. 124 |
| `COMPOSITION` | `COMPOSITION nb(compositions)` | number of materials | ch. 10, PDF p. 127 |
| `POINT_WISE` material | `POINT_WISE T NAME nb(isotopes)` + pairs | number of isotope pairs | ch. 10.1, PDF p. 129–130 |
| `GEOMCOMP` line | `NAME nb vol(1)…vol(n)` | number of volumes | ch. 11, PDF p. 137–138 |
| `SOURCES_LIST` | `SOURCES_LIST nb(sources)` | number of sources | ch. 12, PDF p. 139 |
| Factorized source domain | `VOLUME nb …` / `COMPOSITION nb …` | number of volumes / compositions | ch. 12.2.2, PDF p. 142 |
| `RESPONSES` | `RESPONSES nb(responses)` | number of responses | ch. 13, PDF p. 192 |
| `INTERACTION` | `INTERACTION nb code(1)…code(n)` | number of reaction codes | ch. 13.2, PDF p. 197 |
| `NUCLEI` | `NUCLEI nb …` | number of nuclei | ch. 13.3, PDF p. 199 |
| `GRID_LIST` | `GRID_LIST nb(grids)` | number of grids | ch. 14, PDF p. 212–213 |
| One grid | `NAME nb(bounds) b(1)…b(n)` | number of **bounds** = groups + 1 | ch. 14, PDF p. 213 |
| `SCORE` | `SCORE nb(scores)` | number of scores | ch. 15, PDF p. 215 |
| Score element | `VOLUME LIST/SUM nb …`, `FRONTIER LIST/SUM nb …`, `CELL LIST/SUM nb …`, `POINT LIST nb …` | volumes / **pairs** / cells / points | ch. 15.7, PDF p. 218–225 |
| Score filter | `FILTER VOLU LIST nb …`, `FILTER_BY_COMPOSITION nb …` | volumes / compositions | ch. 15.6–15.7, PDF p. 218 |
| `PARTICLE` (SIMULATION) | `PARTICLE nb TYPE(1)…` | number of particle types | ch. 22.2, PDF p. 293 |
| `HOMOGENIZE` | `NBMAT nb`, then `VOLUME LIST nb …` | compositions / volumes | ch. 21, PDF p. 274 |
| `STORAGE` | `nb(items)`, then `VOLU LIST nb …` / `FRONTIER LIST nb …` | files / volumes / pairs | ch. 27, PDF p. 350 |
| `PERTURBATION_LIST` | `nb(perturb)`, then `nb(compo)`, `VOLUME LIST nb …`, `SCORE LIST nb …` | perturbations / compositions / volumes / scores | ch. 28, PDF p. 352–353 |

Even a list of one element has a count: `VOLUME SUM 1 1` (1 volume: volume 1), `SMASH 1 3` (1 volume: volume 3), `INTERACTION 1 104`.

### Rule 5 — Each block holds only its own keywords

A deck is a sequence of **separate blocks**. Each block opens with its keyword and closes with its own `END…` keyword. **Nothing of one block may appear inside another block.**

- Compositions, isotopes, temperatures → only in `COMPOSITION`.
- Volume ↔ material links → only in `GEOMCOMP`. **Never** write a material name inside `GEOMETRY`.
- Sources, responses, grids, scores, simulation settings → only in their own block, **never inside `GEOMETRY`**.
- `GEOMETRY` contains only the keywords listed in Step 2.
- Close a block before opening the next one. Blocks are never nested.

### Rule 6 — Copy keywords from the guide, never invent one

Before writing a block, open its chapter in `docs/` (given in each step) and copy the syntax. If a keyword is not in the guide, do not use it and tell the user.

---

## Part B — The 10 steps

Write the blocks **in this exact order**. A block may only use names and numbers defined in a block above it (ch. 4.7, Fig. 4.4, PDF p. 39–42). The full syntax of every block, step by step, is in `docs/47-data-entry-sequence.md` (App. B, PDF p. 525–551).

| Step | Block | Opens with | Closes with | Mandatory? | Chapter |
|---|---|---|---|---|---|
| 0 | (data from the user) | — | — | yes | — |
| 1 | Header | `LANG ENGLISH` | — | yes | 1.3 |
| 2 | Geometry | `GEOMETRY` | `ENDGEOM` | yes | 7 |
| 3 | Boundary conditions | `BOUNDARY_CONDITION` | `END_BOUNDARY_CONDITION` | no (default = leakage) | 9 |
| 4 | Materials | `COMPOSITION` | `END_COMPOSITION` | yes | 10 |
| 5 | Volume ↔ material | `GEOMCOMP` | `END_GEOMCOMP` | yes | 11 |
| 6 | Sources | `SOURCES_LIST` | `END_SOURCES_LIST` | yes | 12 |
| 7 | Responses | `RESPONSES` | `END_RESPONSES` | if tallies | 13 |
| 8 | Grids | `GRID_LIST` | `END_GRID_LIST` | if tallies | 14 |
| 9 | Scores | `SCORE` | `END_SCORE` | if tallies | 15 |
| 10 | Simulation | `SIMULATION` | `END_SIMULATION` | yes, **always last** | 22 |

Optional blocks (only if the user asks), placed after the blocks they use and before `SIMULATION`: `VOLSURF` (ch. 8, right after `ENDGEOM`), `VARIANCE_REDUCTION` (ch. 17–20), `PERTURBATION_LIST` (ch. 28–30), `HOMOGENIZE` (ch. 21), `CALCULATION` (ch. 23), `STORAGE` (ch. 27), `OUTPUT` (ch. 31), depletion / activation (ch. 40–41).

Separate the blocks with a comment banner:

```
// ------------------------------------------------------------
// <BLOCK NAME>: <what it does>
// ------------------------------------------------------------
```

### Step 0 — Collect the data and make the volume table

Ask the user for what is missing:

1. Calculation type: criticality, fixed-source shielding, or fixed source in a multiplying medium.
2. Particles: NEUTRON, PHOTON, ELECTRON/POSITRON.
3. Geometry: shapes, dimensions, positions.
4. Materials: name, temperature, isotopes and concentrations.
5. Sources: position, energy, angle.
6. Results wanted, and where.
7. Cross-section format for the command line (`-s NJOY`, `-s TABPROB`, …).

Units (ch. 4.1, PDF p. 32): length **cm**, time **s**, temperature **K** (integer), energy **MeV**, concentrations in **10²⁴ atoms/cm³**, angles in **degrees** in the geometry and **radians** in sources.

Then **write this volume table before writing any deck line**. Every later block is built from it:

| Volume number | Shape (TYPE or surfaces) | Centre / position | Overrides (SMASH) | Fictive? | Material |
|---|---|---|---|---|---|
| 1 | BOX 300 300 300 | 0 0 150 | — | no | AIR |
| 2 | BOX 300 300 60 | 0 0 30 | 1 | no | CONCRETE |
| … | | | | | |

- Every non-fictive volume has exactly one material.
- A fictive volume has no material.

### Step 1 — Header

Copy this and fill in the `<…>`:

```
LANG ENGLISH
// ============================================================
// Case    : <short case name>
// Purpose : <criticality / shielding / ...>
// Run     : tripoli4 -d <this_file> -s NJOY -c <path_file> -o <output>
// ============================================================
```

### Step 2 — `GEOMETRY … ENDGEOM`

Read: `docs/07-geometry-definitions.md` (ch. 7) and the examples in `docs/46-example-of-geometry.md` (App. A).

**Allowed inside GEOMETRY, and in this order:**

```
GEOMETRY
TITLE <title>                      (1) mandatory, first line
// comments                        (2) allowed from here on
TYPE … / SURF …                    (3) ALL the shapes and surfaces
VOLU … ENDV                        (4) ALL the volumes
COLOR …                            (5) optional
GRAPH …                            (6) optional, 2D views
POSITION x y z                     (7) optional
ENDGEOM                            (8) mandatory, last line
```

**Forbidden inside GEOMETRY:** material names, isotopes, temperatures, `GEOMCOMP`, sources, responses, grids, scores, simulation keywords.

**Choose one style and keep it for the whole deck:**

- **Combinatorial** (recommended): `TYPE` shapes + `VOLU n COMBI`. The code checks for overlaps automatically.
- **Surface-based**: `SURF` surfaces + `VOLU n EQUA PLUS … MINUS …`. No overlap check.
- The guide allows mixing them. Do it only if the user asks.

#### 2a. Shapes (`TYPE`) — combinatorial style

```
TYPE <num> SPHERE <radius>
TYPE <num> BOX <side_x> <side_y> <side_z>        full side lengths
TYPE <num> CYLZ <radius> <half_height>           also CYLX, CYLY
```

- `CYLX/CYLY/CYLZ` take the **radius**, then the **half-height** (ch. 7.4, PDF p. 54–55).
- `BOX` takes **full** side lengths.
- Every `TYPE` must be written before any `VOLU` that uses it.

#### 2b. Surfaces (`SURF`) — surface-based style

```
SURF <num> PLANEZ <z0>                     also PLANEX, PLANEY
SURF <num> CYLZ <x0> <y0> <radius>          also CYLX, CYLY
SURF <num> SPHERE <x0> <y0> <z0> <radius>
```

- A point is on the PLUS side of a sphere or cylinder when it is **outside**.
- A point is on the PLUS side of `PLANEZ z0` when z > z0.

#### 2c. Volumes (`VOLU`) — always this anatomy, in this order

```
VOLU <num>
  <definition>                 COMBI <type> <cx> <cy> <cz>
                               or EQUA PLUS <nb> <surfs…> MINUS <nb> <surfs…>
  <operators>                  optional: SMASH <nb> <vols…> / VMINUS / INTE / UNION
  FICTIVE                      optional
  ENDV                         mandatory
```

- Operators, then `FICTIVE`, then `ENDV`, all **before** `ENDV` (ch. 7.3.6, PDF p. 52). Anything after `ENDV` belongs to the next item.
- Each operator has a count (Rule 4): `SMASH 2 1 3` = this volume overrides 2 volumes, volumes 1 and 3.
- An operator may only name **volumes already defined above**.
- Volume numbers must not start with `0`.
- One volume per line is easiest to check: `VOLU 4 COMBI 3 -15.1 0 249.02 SMASH 1 3 ENDV`.

**Overlap rules** (ch. 7.8.1, PDF p. 72–74):

- If two **real** (non-fictive) volumes overlap, `SMASH` is **mandatory**. The later, inner volume overrides the outer one: define the outer volume first, then the inner volume with `SMASH 1 <outer>`. There is no automatic priority by volume number.
- A real volume automatically overrides a fictive one. No `SMASH` is needed for that.
- A fictive volume may itself carry `SMASH` to cut part of a real volume. Its overlapping part then becomes empty or goes back to the next volume underneath, so use it only when you understand it (guide example, PDF p. 74).
- Transitivity: if C overrides B and B overrides A, and C is fully inside B, `SMASH 1 <B>` is enough for C.
- Build from the outside in: outer box first, then each inner part, each overriding the one that directly contains it.

#### 2d. 2D view (recommended, to check the geometry)

```
GRAPH
<Px> <Py> <Pz>                     origin of the cut (lower-left corner)
<Ux> <Uy> <Uz> <Vx> <Vy> <Vz>      the two directions of the cut
<LU> <LV>                          size of the window
0                                  0 = no PostScript file
```

`COLOR` is optional. When used, it is count-then-list twice: `COLOR <nb_colors>`, then per colour `<COLOR> <nb_vols> <vols…>`.

#### 2e. Step check

- [ ] `TITLE` is the line right after `GEOMETRY`.
- [ ] All `TYPE`/`SURF` come before the `VOLU` lines that use them.
- [ ] Each `VOLU` ends with `ENDV`, and its operators are before `ENDV`.
- [ ] Each operator has its count, and names only volumes defined above.
- [ ] Each pair of overlapping real volumes is resolved by a `SMASH`.
- [ ] No material name appears anywhere in the block.
- [ ] The block ends with `ENDGEOM`.

### Step 3 — `BOUNDARY_CONDITION` (only if not leakage)

Read: `docs/09-boundary-conditions.md` (ch. 9). Skip this step if every outer face is leakage (the default).

```
BOUNDARY_CONDITION
<nb_conditions>
<vol> REFLECTION <face>
<vol> ALBEDO <beta> <face>
END_BOUNDARY_CONDITION
```

- `<nb_conditions>` = the number of condition lines that follow.
- A condition acts on particles leaving volume `<vol>` through face `<face>`.

### Step 4 — `COMPOSITION … END_COMPOSITION`

Read: `docs/10-defining-compositions.md` (ch. 10), and `docs/03-defining-path-and-dictionary-files.md` (ch. 3) for isotope names.

```
COMPOSITION <nb_materials>
POINT_WISE <T_integer_K> <MATERIAL_NAME> <nb_isotopes>
<ISO1> <conc1> <ISO2> <conc2> …
POINT_WISE <T_integer_K> <MATERIAL_NAME> <nb_isotopes>
…
END_COMPOSITION
```

- `<nb_materials>` = number of `POINT_WISE` entries.
- `<nb_isotopes>` = number of `isotope concentration` **pairs** of that material.
- The count may be on the same line as the name or on the next line. Both are valid.
- Temperature is an **integer** in kelvin: `300`, not `300.`.
- Names are UPPERCASE, with no spaces: `FUEL_UO2`, `WATER`. They are reused in `GEOMCOMP`, `RESPONSES` and sources.
- Do not mix pointwise and multigroup compositions.

**Isotope names — check each one:**

1. **Natural elements take `-NAT`** (ch. 10.1, PDF p. 130). Carbon is `C-NAT`, never `C` or `C12`. Also `FE-NAT`, `SI-NAT`, `CA-NAT`… (`-NAT-SPLIT` forces the split into isotopes.)
2. **Bound hydrogen uses its thermal-scattering name** (ch. 3, PDF p. 29–30), so the S(α,β) law is used:

   | Material | Use | Instead of |
   |---|---|---|
   | ZrH₂ (e.g. TRIGA fuel) | `H1_ZRH` | `H1` |
   | Light water | `H1_H2O` (or `H_H2O`) | `H1` |
   | Polyethylene / CH₂ | `H1_CH2` (or `H_CH2`) | `H1` |
   | Heavy water | `D_D2O` | `H2` |
   | Graphite | `C_G` (or `C_GRAPHITE`) | `C-NAT` |

   - Only the bound atom changes. In ZrH₂, the Zr isotopes stay the same.
   - Free `H1` in water runs without error but gives **wrong** results.
   - The exact spelling (`H_H2O` or `H1_H2O`) is the one in the dictionary file: check it there.
3. **Every isotope name must exist in the dictionary file** of the library in use.

**Temperature not in the library:** pointwise data exist only at the processed temperatures (often 294, 600, 900, 1200 K…). If the user asks for an unusual temperature (e.g. 565 K, 1073 K), keep it in `POINT_WISE` and add `TEMPERATURE_INTERPOL LINEAR` (or `SQRT`) in `SIMULATION` (Step 10). The code then interpolates between the two closest library temperatures (ch. 22.1, PDF p. 291–292).

- It cannot be used with analog transport, perturbations, GENDF multigroup, cross-section / nuclei special outputs, `SPEED_UP` or adjoint IFP.
- The other way is to make NJOY data at that temperature (`-j`, ch. 10.4).
- Thermal-scattering data (`H1_H2O`, `H1_ZRH`…) also exist only at tabulated temperatures. Tell the user which temperature is really used.

Step check:

- [ ] `COMPOSITION <n>` equals the number of materials.
- [ ] Each `<nb_isotopes>` equals its number of pairs.
- [ ] Natural elements end in `-NAT`.
- [ ] Bound hydrogen is renamed.
- [ ] Temperatures are integers.

### Step 5 — `GEOMCOMP … END_GEOMCOMP`

Read: `docs/11-defining-volume-composition-associations.md` (ch. 11). Copy the material column of the Step 0 volume table.

```
GEOMCOMP
<MATERIAL_NAME> <nb_volumes> <vol1> <vol2> …
END_GEOMCOMP
```

**The first number after the name is a COUNT, not a volume number:**

| You want | Write | Not |
|---|---|---|
| AIR in volume 1 | `AIR 1 1` | `AIR 1` |
| AIR in volumes 1 and 2 | `AIR 2 1 2` | `AIR 1 2` (= 1 volume: volume 2) |
| AIR in volumes 1, 4, 7 | `AIR 3 1 4 7` | `AIR 1 4 7` |

There is no block-level count. `GEOMCOMP` is directly followed by the lines. Alternative for a single material everywhere: `<NAME> ALL_VOLUMES`.

Step check:

- [ ] Every non-fictive volume appears **exactly once** in the whole block.
- [ ] No fictive volume appears.
- [ ] Every name was defined in `COMPOSITION`.
- [ ] Each count matches its list.

### Step 6 — `SOURCES_LIST … END_SOURCES_LIST`

Read: `docs/12-defining-sources.md` (ch. 12).

```
SOURCES_LIST <nb_sources>
NORM <total_intensity>                 optional, ONLY here: before the first SOURCE
SOURCE <NEUTRON|PHOTON|ELECTRON|POSITRON>
<spatial distribution>                 POINT x y z   or   FACTORIZED … (ch. 12.2)
ANGULAR_DISTRIBUTION <…>               e.g. ISOTROPIC
ENERGETIC_DISTRIBUTION <…>             e.g. SPECTRUM WATT_SPECTRUM / SPECTRUM MONOKINETIC <E>
TIME_DISTRIBUTION <…>                  e.g. DIRAC 0.
END_SOURCE
… (one SOURCE … END_SOURCE per source)
END_SOURCES_LIST
```

- `<nb_sources>` = number of `SOURCE … END_SOURCE` entries.
- `NORM` belongs to the list, not to one source. Put it **between `SOURCES_LIST <n>` and the first `SOURCE`**, never after an `END_SOURCE`.
- All four parts are needed in each source, in this order: spatial, angular, energy, time.
- A factorized source domain is count-then-list: `VOLUME <nb> <vols…>` (ch. 12.2.2, PDF p. 142).
- Closing one source: the ch. 12 syntax writes `END_SOURCE`, while the worked examples and App. C write `END_SOURCES`. Both are accepted. Use `END_SOURCE`.
- Criticality: the source is only a first guess. Put it inside the fissile material.

### Step 7 — `RESPONSES … END_RESPONSES`

Read: `docs/13-defining-response-types.md` (ch. 13). Reaction codes are in Tables 13.1 and 13.2.

```
RESPONSES <nb_responses>
NAME <RESPONSE_NAME>
FLUX NEUTRON
NAME <RESPONSE_NAME>
REACTION NEUTRON
NUCLEUS <ISO> COMPOSITION <MATERIAL_NAME>
INTERACTION <nb_codes> <code1> …
END_RESPONSES
```

- `<nb_responses>` = number of `NAME` lines.
- Always give a `NAME`, and use that name in `SCORE`.
- `INTERACTION 1 104` = 1 code: code 104.

### Step 8 — `GRID_LIST … END_GRID_LIST`

Read: `docs/14-defining-grids.md` (ch. 14).

```
GRID_LIST <nb_grids>
<GRID_NAME> <nb_bounds>
<b1> <b2> … <bn>
<PREDEFINED_GRID_NAME>                 e.g. GAM2, APOLLO_172, TRIPOLI_315: no count, no bounds
END_GRID_LIST
```

- `<nb_grids>` = number of grids, predefined ones included.
- `<nb_bounds>` = number of **values** = number of groups **+ 1**.
- The values must be monotonic (all decreasing or all increasing).
- For neutrons, an energy grid must cover 1e-11 to 20 MeV.
- `IN_LIN n` / `IN_LOG n` create n extra values, and those values count in `<nb_bounds>` (ch. 14, PDF p. 213).
- Simple method: write the values on one line, count the numbers on that line, write that count.

### Step 9 — `SCORE … END_SCORE`

Read: `docs/15-defining-scores.md` (ch. 15.7).

```
SCORE <nb_scores>
NAME <SCORE_NAME>
<RESPONSE_NAME> <TRACK|COLL|SURF|FLUX_PT>
GRID <GRID_NAME>
VOLUME LIST <nb> <vol1> …          or VOLUME SUM <nb> <vols…>
                                   or FRONTIER LIST <nb_pairs> <va1> <vb1> <va2> <vb2> …
                                   or POINT LIST <nb_points> <x1> <y1> <z1> …
END_SCORE
```

- `<nb_scores>` = number of scores (`NAME` lines).
- Estimators: `TRACK` and `COLL` go with `VOLUME`. `SURF` goes with `FRONTIER`. `FLUX_PT` goes with `POINT`.
- `FRONTIER`: each element is **two** volumes (the second is `-1` for the outside). `FRONTIER LIST 2 1 2 4 -1` = 2 surfaces.
- One volume still needs the count: `VOLUME SUM 1 5`.
- The response and the grid must be defined in Steps 7 and 8.

### Step 10 — `SIMULATION … END_SIMULATION` (always the last block)

Read: `docs/22-defining-numerical-simulation-parameters.md` (ch. 22.2, PDF p. 293–295).

Criticality:

```
SIMULATION
BATCH <nb_batches>
SIZE <particles_per_batch>
EDITION <frequency>
PARTICLE 1 NEUTRON
CRITICALITY
DISCARD <inactive_batches>
END_SIMULATION
```

Fixed-source shielding: same, without `CRITICALITY` / `DISCARD` (or with `SHIELDING`).

- `PARTICLE <nb> <types…>`: the count is the number of particle types (`PARTICLE 2 NEUTRON PHOTON`).
- Add `TEMPERATURE_INTERPOL LINEAR` if a temperature is not in the library (Step 4).
- In shielding mode the first batch has 500 extra monitoring particles. `MONITORING 0` turns them off.

---

## Part C — Final audit (do it every time, then report it)

Go through the deck line by line. For each check, fix the deck if it fails.

1. [ ] Line 1 is exactly `LANG ENGLISH`.
2. [ ] No French or "old" keyword is left (check `docs/48-translation-keywords.md`).
3. [ ] All comments use `//` and sit between two complete items, never between a keyword and its data.
4. [ ] `TITLE` is the line right after `GEOMETRY`.
5. [ ] The blocks are in Step order, each opened and closed once, never nested, and `SIMULATION` is last.
6. [ ] `GEOMETRY` contains only `TITLE`, comments, `TYPE`/`SURF`, `VOLU…ENDV`, `COLOR`, `GRAPH`, `POSITION`.
7. [ ] Every `VOLU` ends with `ENDV`, with its operators before `ENDV`. Overlapping real volumes are resolved by `SMASH`.
8. [ ] **Count audit.** For every count in the deck, recount the elements after it. Write the result as a table in your answer:

   | Line | Count written | Elements counted | OK? |
   |---|---|---|---|
   | `COMPOSITION 4` | 4 | 4 materials | ✓ |
   | `POINT_WISE 300 AIR 2` | 2 | N14, O16 | ✓ |
   | `AIR 3 1 4 7` | 3 | 1, 4, 7 | ✓ |
   | `GRID_FLUX 6` | 6 | 20. 5. 1. 0.1 0.01 1.E-11 | ✓ |
   | … | | | |

   Include every block count, isotope count, GEOMCOMP line, operator, grid, source domain, score element and `PARTICLE`.
9. [ ] Every non-fictive volume has exactly one material in `GEOMCOMP`.
10. [ ] Every name used (material, response, grid) is defined in an earlier block.
11. [ ] Natural elements end in `-NAT` (carbon = `C-NAT`) and bound hydrogen is renamed (`H1_ZRH`, `H1_H2O`…).
12. [ ] Temperatures are integers. If one is not in the library, `TEMPERATURE_INTERPOL` is in `SIMULATION`.
13. [ ] `NORM`, if any, is between `SOURCES_LIST <n>` and the first `SOURCE`.
14. [ ] Energy grids cover the simulation energy range.

Then tell the user to run a short test (a few batches) and to read the geometry checks and warnings in the output (ch. 26).

---

## Part D — Complete example deck

A criticality deck built from the guide's chapter 5 example: two tanks of uranyl nitrate solution above a concrete slab (geometry ch. 7 p. 116, compositions ch. 10 p. 135, GEOMCOMP ch. 11 p. 138, sources ch. 12 p. 179, scores ch. 15 p. 233). Statistics are placeholders.

Volume table (Step 0):

| Vol | Shape | Centre | SMASH | Material |
|---|---|---|---|---|
| 1 | TYPE 1 BOX 300 300 300 | 0 0 150 | — | AIR |
| 2 | TYPE 5 BOX 300 300 60 | 0 0 30 | 1 | CONCRETE |
| 3 | TYPE 2 CYLZ 14.85 49.90 | -15.1 0 234.75 | 1 | INOX_STEEL |
| 4 | TYPE 3 CYLZ 14.55 35.18 | -15.1 0 249.02 | 3 | AIR |
| 5 | TYPE 4 CYLZ 14.55 14.27 | -15.1 0 199.57 | 3 | SOLUTION_U |
| 6 | TYPE 2 | 15.1 0 234.75 | 1 | INOX_STEEL |
| 7 | TYPE 3 | 15.1 0 249.02 | 6 | AIR |
| 8 | TYPE 4 | 15.1 0 199.57 | 6 | SOLUTION_U |

```
LANG ENGLISH
// ============================================================
// Case    : Two uranyl nitrate tanks (guide ch. 5)
// Purpose : criticality, keff + two tallies
// Run     : tripoli4 -d tanks.t4 -s NJOY -c <path_file> -o tanks.out
// ============================================================

// ------------------------------------------------------------
// GEOMETRY: combinatorial, cm, z = 0 at the bottom of the slab
// ------------------------------------------------------------
GEOMETRY
TITLE Two uranyl nitrate tanks above a concrete slab - combinatorial
// Shapes
TYPE 1 BOX 300 300 300
TYPE 2 CYLZ 14.85 49.90
TYPE 3 CYLZ 14.55 35.18
TYPE 4 CYLZ 14.55 14.27
TYPE 5 BOX 300 300 60
// Outer air box
VOLU 1 COMBI 1 0 0 150 ENDV
// Concrete slab, overrides the air
VOLU 2 COMBI 5 0 0 30 SMASH 1 1 ENDV
// Left tank: steel shell, then air and solution inside the shell
VOLU 3 COMBI 2 -15.1 0 234.75 SMASH 1 1 ENDV
VOLU 4 COMBI 3 -15.1 0 249.02 SMASH 1 3 ENDV
VOLU 5 COMBI 4 -15.1 0 199.57 SMASH 1 3 ENDV
// Right tank
VOLU 6 COMBI 2 15.1 0 234.75 SMASH 1 1 ENDV
VOLU 7 COMBI 3 15.1 0 249.02 SMASH 1 6 ENDV
VOLU 8 COMBI 4 15.1 0 199.57 SMASH 1 6 ENDV
// 2D view in the plane y = 0, no PostScript file
GRAPH
-160. -10. 0.
1 0 0 0 0 1
320. 320.
0
ENDGEOM

// No BOUNDARY_CONDITION block: leakage everywhere (default)

// ------------------------------------------------------------
// COMPOSITION: 4 materials, 1e24 at/cm3, T in K
// ------------------------------------------------------------
COMPOSITION 4
// Stainless steel: 13 isotopes
POINT_WISE 300 INOX_STEEL 13
FE54 3.6805E-3 FE56 5.6188E-2 FE57 1.2943E-3
FE58 1.7176E-4 CR50 7.4596E-4 CR52 1.3832E-2
CR53 1.5397E-3 CR54 3.7545E-4 NI58 5.6052E-3
NI60 2.0697E-3 NI61 8.7556E-5 NI62 2.7564E-4
NI64 6.8909E-5
// Air: 2 isotopes
POINT_WISE 300 AIR 2
N14 1.900E-5 O16 9.7457E-6
// Uranyl nitrate solution: 11 isotopes, hydrogen bound in water
POINT_WISE 300 SOLUTION_U 11
U234 2.5554E-6 U235 2.8247E-4 U236 8.7585E-7
U238 2.7877E-5 FE54 5.6745E-8 FE56 8.6631E-7
FE57 1.9955E-8 FE58 2.6481E-9 N14 1.8650E-3
O16 3.6262E-2 H1_H2O 6.1314E-2
// Concrete: 6 isotopes, Si and Ca natural
POINT_WISE 300 CONCRETE 6
H1 1.3740E-2 O16 4.5908E-2 AL27 1.7380E-3
SI-NAT 1.6608E-2 CA-NAT 1.4989E-3 NA23 2.7780E-3
END_COMPOSITION

// ------------------------------------------------------------
// GEOMCOMP: <name> <COUNT> <volumes>
// ------------------------------------------------------------
GEOMCOMP
INOX_STEEL 2 3 6
SOLUTION_U 2 5 8
CONCRETE 1 2
AIR 3 1 4 7
END_GEOMCOMP

// ------------------------------------------------------------
// SOURCES_LIST: 1 source, first guess in the left solution
// ------------------------------------------------------------
SOURCES_LIST 1
SOURCE NEUTRON
POINT -15.1 0. 199.57
ANGULAR_DISTRIBUTION ISOTROPIC
ENERGETIC_DISTRIBUTION SPECTRUM WATT_SPECTRUM
TIME_DISTRIBUTION DIRAC 0.
END_SOURCE
END_SOURCES_LIST

// ------------------------------------------------------------
// RESPONSES: 2 responses
// ------------------------------------------------------------
RESPONSES 2
NAME FLUX_NEUTRON
FLUX NEUTRON
NAME U238_TOTAL_REACTION_RATE
REACTION NEUTRON
NUCLEUS U238 COMPOSITION SOLUTION_U
INTERACTION 1 104
END_RESPONSES

// ------------------------------------------------------------
// GRID_LIST: 1 grid, 6 bounds = 5 groups
// ------------------------------------------------------------
GRID_LIST 1
GRID_FLUX 6
20. 5. 1. 0.1 0.01 1.E-11
END_GRID_LIST

// ------------------------------------------------------------
// SCORE: 2 scores
// ------------------------------------------------------------
SCORE 2
// Flux in the air above both solutions: 2 volumes, 4 and 7
NAME FLUX_AIR
FLUX_NEUTRON TRACK
GRID GRID_FLUX
VOLUME LIST 2 4 7
// U238 total reaction rate in both solutions: 2 volumes, 5 and 8
NAME U238_RATE_SOLUTION
U238_TOTAL_REACTION_RATE TRACK
GRID GRID_FLUX
VOLUME LIST 2 5 8
END_SCORE

// ------------------------------------------------------------
// SIMULATION: always last
// ------------------------------------------------------------
SIMULATION
BATCH 500
SIZE 2000
EDITION 100
PARTICLE 1 NEUTRON
CRITICALITY
DISCARD 50
END_SIMULATION
```

Notes:

- Compared with the guide's materials, `H1` in the solution became `H1_H2O` and `SI`, `CA` became `SI-NAT`, `CA-NAT` (Step 4 rules). `H1` in the concrete stays free (no thermal-scattering law for concrete). Check every name in your dictionary file.
- The guide's ch. 5 scores use the short form (`1 TRACK` / `GRID …` / `VOLUME LIST …`). This deck uses the full form of ch. 15.7 (`NAME`, response name, estimator). Keep one form per deck.

---

## Part E — Errors already seen

### E1. Operator written after `ENDV` → "erreur decodage centre du volume"

```
// WRONG: ENDV closes volume 2, so SMASH 1 1 is read as the start of a new item
VOLU 2 COMBI 2 0 0 0 FICTIVE ENDV
SMASH 1 1
ENDV

// RIGHT: definition, operators, FICTIVE, then ENDV — all inside one VOLU
VOLU 2 COMBI 2 0 0 0 SMASH 1 1 ENDV
```

Inside a `VOLU`, the order is always: definition → operators → `FICTIVE` → `ENDV`. Only add `FICTIVE` if the volume must be virtual; a volume that holds a material is never fictive.

### E2. Two real volumes overlap without `SMASH`

The combinatorial overlap test stops the run. There is no automatic priority. The inner volume, defined after the outer one, must carry `SMASH 1 <outer>` (ch. 7.8.1.2, PDF p. 73).

### E3. GEOMCOMP without the count → "you should check coherency with number of volumes declared in composition"

```
AIR 1 2        // WRONG for volumes 1 and 2: read as 1 volume, volume 2
AIR 2 1 2      // RIGHT: 2 volumes, 1 and 2
```

### E4. `NORM` after `END_SOURCE` → "next keyword expected is END_SOURCES_LIST"

```
// WRONG
SOURCES_LIST 1
SOURCE NEUTRON
…
END_SOURCE
NORM 13
END_SOURCES_LIST

// RIGHT
SOURCES_LIST 1
NORM 13
SOURCE NEUTRON
…
END_SOURCE
END_SOURCES_LIST
```

### E5. Grid count = intervals, or a wrong number → "error reading file … next word is <value>"

```
// WRONG: 14 values but count 2
GRID_ENERGY 2
20. 5. 1. 0.1 0.01 1.E-3 1.E-4 1.E-5 1.E-6 1.E-7 1.E-8 1.E-9 1.E-10 1.E-11

// RIGHT: count the values on the line: 14
GRID_ENERGY 14
20. 5. 1. 0.1 0.01 1.E-3 1.E-4 1.E-5 1.E-6 1.E-7 1.E-8 1.E-9 1.E-10 1.E-11
```

The error points at the first value after the declared count. It looks like a value problem, but it is a count problem.

### E6. Score element without its count → "last block keyword read was: SCORE … next word is : //"

```
VOLUME SUM 1          // WRONG: "1" is the count, the volume number is missing
VOLUME SUM 1 1        // RIGHT: 1 volume, volume 1
```

The same applies to `VOLUME LIST`, `FRONTIER` (count in pairs), `CELL` and `POINT LIST`.

### E7. Material or source written inside GEOMETRY

`GEOMETRY` only describes shapes. Material names go in `GEOMCOMP`, and sources go in `SOURCES_LIST`. A keyword from another block inside `GEOMETRY…ENDGEOM` makes the geometry parser fail. Close the geometry with `ENDGEOM` first, then write the other blocks (Rule 5).
