---
name: tripoli4-input-deck
description: Step-by-step method to write a NEW TRIPOLI-4® (T4, v12) input deck (data file / jeu de données) from scratch — house rules (LANG ENGLISH, // comments, TITLE first in GEOMETRY), the count-then-list convention, isotope naming (C-NAT, bound hydrogen H1_ZRH / H1_H2O), temperature interpolation and the order to build the blocks GEOMETRY, BOUNDARY_CONDITION, COMPOSITION, GEOMCOMP, SOURCES_LIST, RESPONSES, GRID_LIST, SCORE, SIMULATION. Use when the user asks to create, draft, scaffold or restructure a TRIPOLI-4 input file. Keyword syntax comes from the tripoli4 skill's user guide. Not for TRIPOLI-5 (Python API).
---

# Building a new TRIPOLI-4® input deck

This skill is a **method**. The **syntax** lives in the TRIPOLI-4 v12 user guide, converted in the `tripoli4` skill: `../tripoli4/docs/` (paths below are relative to this file). Read the chapter of each block before you write it, copy keywords from the guide and never invent one. If `../tripoli4/docs/` holds only `.gitkeep`, tell the user to run `./sync.sh tripoli4` at the root of the code_documentation repo.

## House rules (mandatory for every deck we write)

### 1. English keywords: start the file with `LANG ENGLISH`

TRIPOLI-4 reads keywords in `english`, `french` or `old` (a French/English mix, and **the default** if nothing is said). Always write the deck in English and declare it on the **very first line** of the file:

```
LANG ENGLISH
```

- The `LANG` keyword must be at the very beginning of the data file; it replaces / overrides the `-l <language>` command-line option (ch. 1.3, `01-generalities.md`, PDF p. 22).
- Every keyword in the guide is the English one. Never mix in French or "old" keywords (`TITRE`, `FINGEOM`, `LISTE_SOURCES`, `FIN_SCORE`…). When reusing pieces of an older deck, translate them with `../tripoli4/docs/48-translation-keywords.md` (table: English | French | Default (old)).
- Keywords are UPPERCASE; the format is free (indentation and blank lines are allowed) (ch. 4, PDF p. 32).

### 2. Comments with `//` only

TRIPOLI-4 accepts three comment syntaxes (`COMMENT … COMMENT`, `/* … */`, `//`). **We use `//` only** (ch. 6.1.3, `06-using-comments-and-inserting-files.md`, PDF p. 46): everything after `//` to the end of the line is ignored.

Placement rules from ch. 6.1.4, which hold for every comment syntax:

- A comment must **precede a keyword** (or a name: composition, grid, …). It must never sit between a keyword and the number(s) it expects:

  ```
  // Concrete slab            <- correct: the comment precedes the keyword
  VOLU 2 COMBI 5 0 0 30

  VOLU 2 // concrete slab     <- WRONG: VOLU still expects its data
  COMBI 5 0 0 30
  ```

- Inside `GEOMETRY`, comments are only allowed **after the `TITLE` line** (see rule 3).
- `/* */` is kept only to temporarily disable a whole block while debugging; it must not stay in a delivered deck.

### 3. `TITLE` first in the geometry

The `TITLE` line is mandatory and must be the **first line after `GEOMETRY`**, before any comment, `TYPE`, `SURF` or `VOLU` (ch. 7.2, PDF p. 50; App. B step B, PDF p. 525; ch. 6.1.4):

```
GEOMETRY
TITLE Two uranyl nitrate tanks above a concrete slab
// Units: cm. z = 0 is the bottom of the concrete slab.
TYPE 1 BOX 300 300 300
...
ENDGEOM
```

`title` is any character string of at most 256 characters. Make it describe the case; it is printed in the output.

### 4. Count-then-list: a number first, then the elements

**This is the single most frequent source of parse errors when writing decks by hand.** TRIPOLI-4 lists are never "just the elements": almost every list keyword expects **`nb(elements)` on the same line (or immediately after), followed by exactly that many elements**. The parser reads the first integer as a count; if it does not match what follows, the error message points at a word far from the real cause ("error occured before/about line N, next word is …").

**The rule of thumb: when in doubt, ask "is there a number expected here?" — for any list-like construct, the answer is yes.** Write the count, then the elements, and double-check that they match.

Full inventory of the count-then-list constructs (verified against the v12 guide):

| Block / keyword | Syntax | Count means | Guide |
|---|---|---|---|
| `GEOMCOMP` line | `<NAME> nb(vols) vol(1)…vol(n)` | number of volumes in the list | ch. 11, PDF p. 138 |
| `COLOR` line | `<COLOR> nb(vols) vol(1)…vol(n)` | number of volumes in the list (same syntax as GEOMCOMP) | ch. 7.12.1, PDF p. 102 |
| `POINT_WISE` / `DENSITY` composition | `<NAME>` then `nb(isotopes)`, then `isotope conc` pairs | number of isotopes in the material | ch. 10.1, PDF p. 129–130 |
| `SMASH` / `VMINUS` / `INTE` / `UNION` (geometry operators) | `SMASH nb(volu) vol(1)…vol(n)` | number of volumes in the operator list | ch. 7.8, PDF p. 72–80 |
| `CHECK_GEOM` | `LIST nb(points)` | number of points to display | ch. 7.13.2, PDF p. 105 |
| `SCAN_GEOM_1D` / `SCAN_GEOMCOMP` | `PATH nb(paths)` then start/stop coords per path | number of scan paths | ch. 7.13.3–4, PDF p. 106–107 |
| `CHECK_TRACKING` | `SPHERE`/`POINT X Y Z R` then `nb(paths)` | number of tracking paths | ch. 7.13.5, PDF p. 107 |
| `VOLSURF` | `SURFACE nb(surfaces) …` / `VOLUME nb(volumes) …` | number of surfaces / volumes given | ch. 8, PDF p. 119 |
| `BOUNDARY_CONDITION` | `nb(conditions)` then one line per condition | number of boundary conditions | ch. 9.1, PDF p. 124 |
| `SOURCES_LIST` | `nb(sources)` then the sources | number of sources in the list | ch. 12, PDF p. 139 |
| Source spatial distribution (factorized) | `VOLUME nb(vols) …` / `COMPOSITION nb(compos) …` | number of volumes / compositions | ch. 12.2.2, PDF p. 142 |
| `RESPONSES` | `nb(responses)` then the responses | number of responses in the list | ch. 13, PDF p. 192 |
| `INTERACTION` (reaction rate) | `INTERACTION nb(interactions) code(1)…code(n)` | number of NJOY interaction codes | ch. 13.2, PDF p. 197 |
| `NUCLEI` (sum of reaction rates) | `NUCLEI nb(rate) name(1)…name(n)` | number of nuclei summed | ch. 13.3, PDF p. 199 |
| `GRID_LIST` grid | `<NAME> nb(bounds) bound(1)…bound(n)` | **number of bounds** (one more than the number of intervals) | ch. 14, PDF p. 213 |
| SCORE geometric element | `VOLUME LIST/SUM nb(elements) …`, `FRONTIER LIST/SUM nb(pairs) …`, `CELL LIST/SUM nb(cells) …`, `POINT LIST nb(points) …` | number of volumes / frontier pairs / cells / points | ch. 15.7, PDF p. 218–225 |
| SCORE filtering | `FILTER VOLU LIST nb(volu) …`, `FILTER_BY_COMPOSITION nb(compo) …` | number of filter volumes / compositions | ch. 15.6–15.7, PDF p. 218 |
| `HOMOGENIZE` | `NBMAT nb(compo)`; per composition `VOLUME LIST nb(volu) …` | number of compositions / volumes | ch. 21, PDF p. 274 |
| `STORAGE` | `nb(items-stored)`; per file `VOLU LIST nb(volu) …`, `FRONTIER LIST nb(boundaries) …` | number of dump files / filter elements | ch. 27, PDF p. 350 |
| `PERTURBATION_LIST` | `nb(perturb)`; per perturbation `<CONCENTRATION_OR_DENSITY> nb(compo)`, `name VOLUME LIST nb(volu) …`, `SCORE LIST nb(scores) …` | number of perturbations / compositions / volumes / scores | ch. 28, PDF p. 352–353 |

Notes on the table:

- **Grids count bounds, not intervals.** A grid with N energy groups has N+1 bounds: `GRID_FLUX 6` followed by 6 values gives 5 intervals (ch. 14, PDF p. 213). Writing `GRID_FLUX 5` for 6 bounds is the classic off-by-one that makes the parser choke on the last bound ("next word is <value>").
- **`FRONTIER` counts pairs.** Each frontier is *two* volume numbers (`vol1 vol2`, with `-1` for outside). `FRONTIER LIST 4` is followed by 8 integers (4 surfaces), not 4.
- **`VOLUME SUM n v1…vn` and `VOLUME LIST n v1…vn` both take the count.** A single-volume score is `VOLUME SUM 1 1`, not `VOLUME SUM 1`. Same for `FRONTIER`, `CELL`, `POINT`.
- The block-level counts (`COMPOSITION n`, `SOURCES_LIST n`, `RESPONSES n`, `GRID_LIST n`, `SCORE n`) must match the number of entries in the block, and every nested count above must match its list.

## Building the deck, step by step

Write the blocks **in this order**. A block may only refer to things already defined above it (ch. 4.7 and Figure 4.4, `04-general-considerations-data-conventions-units-fram.md`, PDF p. 39–42). The exact step-by-step syntax of every block is in `../tripoli4/docs/47-data-entry-sequence.md` (App. B, PDF p. 525–551).

Mandatory: geometry, compositions, volume-composition associations, sources, simulation. For any tally: grids, responses, scores. Everything else is optional.

Work incrementally: write a step, check it, then go to the next one. Comment each block with a `//` header that says what it does.

### Step 0 — Gather the problem data

Before writing anything, list with the user: the calculation type (criticality, fixed-source shielding, sub-critical with fixed source…), particles (NEUTRON, PHOTON, ELECTRON/POSITRON), the geometry with dimensions, materials (temperature, isotopes, concentrations), sources, quantities wanted and where, and the cross-section format (`-s NJOY`, `TABPROB`, …). Units: **cm, s, K, MeV**, concentrations in 10²⁴ atoms/cm³; angles in degrees for geometry, radians for sources and frames (ch. 4.1, PDF p. 32).

### Step 1 — Header

```
LANG ENGLISH
// ============================================================
// Case    : <short case name>
// Purpose : <criticality / shielding / ...>
// Author  : <name>      Date: <date>
// Run     : tripoli4 -d <this_file> -s NJOY -c <path_file> -o <output>
// ============================================================
```

### Step 2 — `GEOMETRY … ENDGEOM` (ch. 7, `07-geometry-definitions.md`; App. A `46-example-of-geometry.md`)

1. `GEOMETRY`, then **`TITLE`** immediately (rule 3), then `//` comments.
2. Choose the description: combinatorial (`TYPE` + `VOLU … COMBI`, overlap tests are automatic) or surface-based (`SURF` + `VOLU … EQUA PLUS/MINUS`, no overlap test). Both can be mixed.
3. Define all `TYPE` / `SURF` before the `VOLU` that use them.
4. Define the volumes from the outside in. Each `VOLU` ends with `ENDV`. Use the operators in the order of App. B C-3.f: `SMASH`, `VMINUS`, `INTE`, `UNION`, then `FICTIVE`, `VOL_EXCEPT`. Volume numbers must not start with `0`. Every operator takes **`nb(volu)` before its list**: `SMASH 2 1 3`, not `SMASH 1 3`.
   - **`FICTIVE` and `SMASH` are incompatible on the same volume.** A fictive volume has no geometry of its own (no centre, no boundary), so it cannot be the target of a `SMASH` operation. If you need to subtract a shape from a volume, define the shape as a real (non-fictive) volume and use `SMASH 1 <shape_vol>`. A fictive volume is only useful as an *argument* to an operator applied to another volume, or for defining source domains.
   - **Overlapping volumes without operators.** In combinatorial geometry, if two volumes overlap (e.g. a sphere inside a box), TRIPOLI-4® detects the overlap automatically. You do not need `SMASH` or `FICTIVE` to make them coexist — just define both as real volumes and assign each its composition in `GEOMCOMP`. The code resolves which material applies at any point by volume priority (lowest volume number wins in the overlap region). Use `SMASH` only when you want to explicitly *remove* a sub-region from a volume (e.g. hollowing out a tank wall).
5. Add at least one `GRAPH` 2D-cut (and `COLOR`) to check the geometry, and `POSITION x y z` to check points.
6. Close with `ENDGEOM`.
7. Check: run the deck once with only the geometry and look at the 2D views (or T4G, ch. 38). Lengths below 1e-4 cm are meaningless (ch. 7.1).

Optional, after the geometry: `VOLSURF … END_VOLSURF` (ch. 8) to give volumes/areas used to normalize scores — both entries are count-then-list (`SURFACE nb(surfaces) …`, `VOLUME nb(volumes) …`).

### Step 3 — `BOUNDARY_CONDITION … END_BOUNDARY_CONDITION` (ch. 9, optional)

Leakage is the default on the outer boundary, so this block is only needed for `REFLECTION`, `TRANSLATION`, `COSINUS`, `ALBEDO` or `ROTATION`. The block starts with **`nb(conditions)`**, then one line per condition: `num(vol) <TYPE_CONDITION> num(face)`: the condition is oriented and applies to particles leaving that volume through that face. For `ALBEDO`, the albedo value β precedes the face number; for `ROTATION`, the axis data (Xc Yc Zc ux uy uz α) precede the face number.

### Step 4 — `COMPOSITION … END_COMPOSITION` (ch. 10, `10-defining-compositions.md`)

One entry per material: `POINT_WISE <temperature> <NAME>`, **the number of isotopes**, then `isotope concentration` pairs. The count after `COMPOSITION` must equal the number of materials; the isotope count inside each material must equal the number of `isotope conc` pairs that follow. Isotope names must exist in the nuclear-data dictionary (ch. 3). Give materials explicit UPPERCASE names (`FUEL_UO2`, `WATER_300K`) — they are reused in `GEOMCOMP`, `RESPONSES` and `SCORE`.

#### Isotope naming specifics

- **Natural elements take the `-NAT` suffix.** An element given in natural abundance is named after the natural-abundance file with `-NAT` appended (ch. 10.1, PDF p. 130). Carbon is **`C-NAT`**, not `C` or `C12`. The same goes for any other natural element (`FE-NAT`, `SI-NAT`, …). `-NAT-SPLIT` forces the split into isotopes with the abundance file.
- **Bound hydrogen uses its thermal-scattering name.** When H1 is chemically bound in a molecule or crystal, the free-gas `H1` must be replaced by the bound isotope so the thermal scattering law S(α,β) is applied (ch. 3, PDF p. 29–30):

  | Material | Isotope to use instead of the free one |
  |---|---|
  | Zirconium hydride ZrH₂ (e.g. TRIGA fuel) | `H1_ZRH` |
  | Light water | `H1_H2O` (or `H_H2O`) |
  | Polyethylene / CH₂ polymers | `H1_CH2` (or `H_CH2`) |
  | Heavy water | `D_D2O` (deuterium) |
  | Graphite | `C_G` (or `C_GRAPHITE`) for the carbon |

  The exact spelling depends on the dictionary file in use (`H_H2O` vs `H1_H2O`), so check it there. A material with free `H1` instead of the bound name runs without error but gives wrong thermal spectra, keff and reaction rates. Only the bound partner changes: in ZrH₂, write `H1_ZRH`, and keep the zirconium isotopes as they are.
- **Temperatures are integers in kelvin** (`300`, not `300.`; ch. 10.1). Pointwise data only exist at the temperatures processed in the library (often 294, 600, 900, 1200 K…). If the user asks for a temperature that is unusually specific (`565 K`, `1073 K`…) and not in the library, enable the stochastic temperature interpolation in `SIMULATION` (Step 11): `TEMPERATURE_INTERPOL LINEAR` (or `SQRT`). The code then interpolates between the two closest library temperatures (ch. 22.1, PDF p. 291–292). It cannot be combined with analog transport, perturbations, GENDF multigroup transport, the cross-section / nuclei special outputs, `SPEED_UP` or adjoint IFP, and it disables the speed-up (unionized grid). The other option is to generate cross-sections at that temperature with NJOY (`-j`, ch. 10.4). Thermal-scattering data (`H1_H2O`, `H1_ZRH`…) also exist only at tabulated temperatures, so tell the user which temperature is actually used.

### Step 5 — `GEOMCOMP … END_GEOMCOMP` (ch. 11)

`<NAME> nb(volumes) vol(1) … vol(n)` per composition. Every non-fictive, non-lattice volume must get exactly one composition; fictive volumes get none.

**Syntax gotcha:** the first integer after the name is a **count**, not a volume number. `AIR 1 1` means "composition AIR applied to 1 volume: volume 1". It does NOT mean "composition AIR applied to volumes 1 and 1". If you write `POLYETHYLENE 1 2`, that means "1 volume: volume 2", not "volumes 1 and 2". For two volumes it would be `POLYETHYLENE 2 1 2`. A common mistake is to list all volume numbers without the count, which makes the code misread the first volume number as the count.

### Step 6 — `SOURCES_LIST … END_SOURCES_LIST` (ch. 12, `12-defining-sources.md`)

Structure (ch. 12, PDF p. 139):

```
SOURCES_LIST nb(sources)
NORM norm(list)          ← optional, BEFORE any SOURCE
SOURCE <PARTICLE_TYPE>
  ... spatial, angular, energy, time ...
END_SOURCE               ← closes one source
...                      ← repeat for each source
END_SOURCES_LIST         ← closes the whole block
```

- **`NORM` goes before the first `SOURCE`, not after `END_SOURCE`.** Placing it after a source makes the parser expect another `SOURCE` or `END_SOURCES_LIST` and it fails with "next keyword expected is END_SOURCES_LIST". The norm sets the total intensity for the whole list; individual sources then get relative weights.
- **Closing keyword per source:** the guide's ch. 12 syntax block writes `END_SOURCE`, but its worked examples (and the translation table, App. C) use `END_SOURCES`. Both are accepted by the code; use `END_SOURCE` (singular) to match the ch. 12 syntax diagram.
- For a criticality case the source is only the initial guess: spread it over the fissile volumes.
- Factorized spatial distributions are count-then-list too: `VOLUME nb(vols) vol(1)…vol(n)` or `COMPOSITION nb(compos) compo(1)…compo(n)` (ch. 12.2.2, PDF p. 142).

### Step 7 — `RESPONSES … END_RESPONSES` (ch. 13)

What is computed: `FLUX`, `CURRENT`, `REACTION`, `DOSE`, `DEPOSITED_ENERGY`, … The block starts with **`nb(responses)`**. Always give a `NAME` to each response so scores refer to names, not to positions (numbering shifts when a response is added). Reaction codes are in tables 13.1/13.2; the `INTERACTION` keyword is count-then-list: `INTERACTION nb(interactions) code(1)…code(n)` (ch. 13.2, PDF p. 197), and summing rates over nuclei uses `NUCLEI nb(rate) name(1)…name(n)` (ch. 13.3, PDF p. 199).

### Step 8 — `GRID_LIST … END_GRID_LIST` (ch. 14)

Energy (and time/angle) grids by name. Predefined grids (`GAM2`, `APOLLO_172`, `TRIPOLI_315`, …) need no bounds. User grids: **`nb(bounds)` then the bounds**, monotonic; there is one more bound than intervals — a grid with N groups has N+1 bounds (ch. 14, PDF p. 213). `IN_LIN n` / `IN_LOG n` generate interpolated values and count in nb(bounds): the total bound number must include every interpolated value.

### Step 9 — `SCORE … END_SCORE` (ch. 15, `15-defining-scores.md`)

The block starts with **`nb(scores)`**. Per score: optional `NAME`, the response (name or number), the estimator (`TRACK`, `COLL`, `SURF`, `FLUX_PT`), `GRID <grid>` (or `WHOLE_GRID` / `2D_GRID`), then the geometric element. **Every geometric element is count-then-list** (ch. 15.7, PDF p. 218–225):

```
VOLUME LIST nb(vols) vol(1)…vol(n)        or   VOLUME SUM nb(vols) vol(1)…vol(n)
FRONTIER LIST nb(pairs) v1a v1b v2a v2b …  (each frontier = two volume numbers, -1 outside)
CELL LIST nb(cells) …                      (per cell: volume, lattice, depth, cell indices)
POINT LIST nb(points) X Y Z …              (optionally preceded by EXCLUSION radius)
```

A single-volume score is `VOLUME SUM 1 1` (count 1, then volume 1), not `VOLUME SUM 1`. Filtering uses the same pattern: `FILTER VOLU LIST nb(volu) …`, `FILTER_BY_COMPOSITION nb(compo) …` (ch. 15.6, PDF p. 218).

### Step 10 — Optional blocks

Only if needed, each after the blocks it depends on: `VARIANCE_REDUCTION` (ch. 17–20), `PERTURBATION_LIST` (ch. 28–30 — `nb(perturb)`, then per perturbation `nb(compo)`, `VOLUME LIST nb(volu)`, `SCORE LIST nb(scores)`), `HOMOGENIZE` (ch. 21 — `NBMAT nb(compo)`, per composition `VOLUME LIST nb(volu)`), `CALCULATION` volume/density checks (ch. 23), `STORAGE` (ch. 27 — `nb(items-stored)`, per file `VOLU LIST nb(volu)` / `FRONTIER LIST nb(boundaries)`), `OUTPUT` (ch. 31), depletion/activation (ch. 40–41).

### Step 11 — `SIMULATION … END_SIMULATION` (ch. 22, `22-defining-numerical-simulation-parameters.md`)

Last block. Mandatory: `BATCH`, `SIZE`, `PARTICLE n <TYPES>`. Then the mode: `CRITICALITY` (+ `DISCARD n` for inactive batches), `FIXED_SOURCES_CRITICALITY`, or nothing / `SHIELDING` for shielding. Useful options: `EDITION`, `ENERGY_INF/ENERGY_SUP`, `XML_EXPORT`, `KEEP_RESULT`, and `TEMPERATURE_INTERPOL LINEAR` when a material temperature is not in the library (see Step 4). In shielding mode monitoring adds 500 particles in batch 1 (`MONITORING 0` disables it).

### Step 12 — Check before delivering

- [ ] Line 1 is `LANG ENGLISH`; no French/old keyword left (check against `48-translation-keywords.md`).
- [ ] Only `//` comments, each one before a keyword, never between a keyword and its value.
- [ ] `TITLE` is the first line after `GEOMETRY`; no comment between them.
- [ ] Every block is closed by its own `END…` keyword (`ENDV`, `ENDGEOM`, `END_COMPOSITION`, …).
- [ ] **Count-then-list audit (rule 4):** for every list in the deck — GEOMCOMP lines, COLOR lines, isotope counts, SMASH/VMINUS/INTE/UNION, BOUNDARY_CONDITION, SOURCES_LIST, RESPONSES, INTERACTION, NUCLEI, GRID bounds, SCORE VOLUME/FRONTIER/CELL/POINT, FILTER, HOMOGENIZE, STORAGE, PERTURBATION — the number written matches the elements that follow. Grids: nb(bounds) = number of groups + 1. FRONTIER: count is in *pairs*.
- [ ] Natural elements written with `-NAT` (carbon = `C-NAT`); bound hydrogen uses its thermal-scattering name (`H1_ZRH` in ZrH₂, `H1_H2O` in water, …); every isotope name exists in the dictionary.
- [ ] Temperatures are integers; if any is not in the library, `TEMPERATURE_INTERPOL` is in `SIMULATION`.
- [ ] Every volume has one composition; names used in `GEOMCOMP`/`RESPONSES`/`SCORE` are defined above. In GEOMCOMP, the first integer after the name is a **count** (number of volumes), not a volume number: `AIR 1 1` = 1 volume (vol 1), `AIR 2 1 2` = 2 volumes (vols 1 and 2).
- [ ] No `FICTIVE` volume has a `SMASH`/`VMINUS`/`INTE`/`UNION` operator applied to it.
- [ ] In `SOURCES_LIST`, `NORM` (if present) is between the count and the first `SOURCE`, not after any `END_SOURCE`.
- [ ] Energy grids cover the simulation energy domain.
- [ ] Run a short test (few batches) and read the geometry checks and warnings in the output (ch. 26).

## Complete skeleton

A minimal criticality deck following the rules, built from the guide's chapter 5 example (two uranyl nitrate tanks above a concrete slab; geometry ch. 7 PDF p. 116, compositions ch. 10 p. 135, GEOMCOMP ch. 11 p. 138, sources ch. 12 p. 179, scores ch. 15 p. 233). Simulation values are placeholders.

```
LANG ENGLISH
// ============================================================
// Case    : Two uranyl nitrate tanks (guide ch. 5)
// Purpose : criticality, keff + a few tallies
// Run     : tripoli4 -d tanks.t4 -s NJOY -c <path_file> -o tanks.out
// ============================================================

// ------------------------------------------------------------
// GEOMETRY (combinatorial), units cm, z = 0 at slab bottom
// ------------------------------------------------------------
GEOMETRY
TITLE Two uranyl nitrate tanks above a concrete slab - combinatorial
// Shapes
TYPE 1 BOX 300 300 300
TYPE 2 CYLZ 14.85 49.90
TYPE 3 CYLZ 14.55 35.18
TYPE 4 CYLZ 14.55 14.27
TYPE 5 BOX 300 300 60
// Air box surrounding everything
VOLU 1 COMBI 1 0 0 150 ENDV
// Concrete slab
VOLU 2 COMBI 5 0 0 30
SMASH 1 1
ENDV
// Left tank: steel shell, air, solution
VOLU 3 COMBI 2 -15.1 0 234.75
SMASH 1 1
ENDV
VOLU 4 COMBI 3 -15.1 0 249.02
SMASH 1 3
ENDV
VOLU 5 COMBI 4 -15.1 0 199.57
SMASH 1 3
ENDV
// Right tank: steel shell, air, solution
VOLU 6 COMBI 2 15.1 0 234.75
SMASH 1 1
ENDV
VOLU 7 COMBI 3 15.1 0 249.02
SMASH 1 6
ENDV
VOLU 8 COMBI 4 15.1 0 199.57
SMASH 1 6
ENDV
// 2D view in the plane y = 0, no PostScript file
GRAPH
-160. -10. 0.
1 0 0 0 0 1
320. 320.
0
ENDGEOM

// No BOUNDARY_CONDITION block: leakage everywhere (default)

// ------------------------------------------------------------
// MATERIALS (concentrations in 1e24 at/cm3, T in K)
// ------------------------------------------------------------
COMPOSITION 4
// Stainless steel
POINT_WISE 300 INOX_STEEL 13
FE54 3.6805E-3 FE56 5.6188E-2 FE57 1.2943E-3
FE58 1.7176E-4 CR50 7.4596E-4 CR52 1.3832E-2
CR53 1.5397E-3 CR54 3.7545E-4 NI58 5.6052E-3
NI60 2.0697E-3 NI61 8.7556E-5 NI62 2.7564E-4
NI64 6.8909E-5
// Air
POINT_WISE 300 AIR 2
N14 1.900E-5 O16 9.7457E-6
// Uranyl nitrate solution
POINT_WISE 300 SOLUTION_U 11
U234 2.5554E-6 U235 2.8247E-4 U236 8.7585E-7
U238 2.7877E-5 FE54 5.6745E-8 FE56 8.6631E-7
FE57 1.9955E-8 FE58 2.6481E-9 N14 1.8650E-3
O16 3.6262E-2 H1 6.1314E-2
// Concrete
POINT_WISE 300 CONCRETE 6
H1 1.3740E-2 O16 4.5908E-2 AL27 1.7380E-3
SI 1.6608E-2 CA 1.4989E-3 NA23 2.7780E-3
END_COMPOSITION

// ------------------------------------------------------------
// VOLUME <-> MATERIAL (first integer after the name is a COUNT)
// ------------------------------------------------------------
GEOMCOMP
INOX_STEEL 2 3 6
SOLUTION_U 2 5 8
CONCRETE 1 2
AIR 3 1 4 7
END_GEOMCOMP

// ------------------------------------------------------------
// SOURCE: initial fission guess at the centre of the left solution
// NORM goes BEFORE the first SOURCE, not after END_SOURCE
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
// RESPONSES, GRIDS, SCORES (counts everywhere: responses, bounds, volumes)
// ------------------------------------------------------------
RESPONSES 2
NAME FLUX_NEUTRON
FLUX NEUTRON
NAME U238_TOTAL_REACTION_RATE
REACTION NEUTRON
NUCLEUS U238 COMPOSITION SOLUTION_U
INTERACTION 1 104
END_RESPONSES

GRID_LIST 1
GRID_FLUX 6
20. 5. 1. 0.1 0.01 1.E-11
END_GRID_LIST

SCORE 2
// Track-length flux in the air above both solutions (2 volumes: 4 and 7)
NAME FLUX_AIR
FLUX_NEUTRON TRACK
GRID GRID_FLUX
VOLUME LIST 2 4 7
// U238 total reaction rate in both solutions (2 volumes: 5 and 8)
NAME U238_RATE_SOLUTION
U238_TOTAL_REACTION_RATE TRACK
GRID GRID_FLUX
VOLUME LIST 2 5 8
END_SCORE

// ------------------------------------------------------------
// SIMULATION (placeholder statistics)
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

Notes on the skeleton:

- The materials are copied from the guide's example. In a real deck, apply the isotope rules of Step 4: `H1` in the solution is bound in water, so it would be `H1_H2O`; the natural elements `SI` and `CA` in the concrete would be `SI-NAT` and `CA-NAT`. Check the names in your dictionary.
- Compositions are written with the isotope count on the same line as the name; the guide also writes it on the next line. Both are free-format and equivalent.
- The grid `GRID_FLUX 6` has **6 bounds** (5 intervals): a common mistake is to write the number of intervals instead of the number of bounds.
- The `SCORE` entries use the full form of ch. 15.7 (`NAME`, response name, estimator). The guide's ch. 5 example uses the short form (`1 TRACK` / `GRID …` / `VOLUME LIST …`). Both are valid; keep one form per deck.
- Before reusing any piece, re-read its chapter: the skeleton shows the structure, the guide is the reference.

## Common pitfalls (from real debugging sessions)

These are errors that actually occurred when writing decks and the fixes:

### 1. `FICTIVE` + `SMASH` on the same volume → "erreur decodage centre du volume"

```
// WRONG: fictive volume cannot be smashed (it has no geometry/centre)
VOLU 2 COMBI 2 0 0 0 FICTIVE ENDV
SMASH 1 1
ENDV

// RIGHT: define the shape as a real volume, then smash it from the other volume
TYPE 2 SPHERE 10.
VOLU 1 COMBI 1 0 0 100 ENDV          // air box
VOLU 2 COMBI 2 0 0 0 ENDV            // sphere (real, not fictive)
// If you need to hollow out the sphere from the box:
// VOLU 1 COMBI 1 0 0 100 SMASH 2 1 ENDV
```

A `FICTIVE` volume has no centre and no boundary — it exists only as an operator argument or a source domain. Never put `SMASH` on a fictive volume.

### 2. GEOMCOMP: the first integer is a COUNT, not a volume number

```
// WRONG: trying to assign vols 1 and 2 without the count
AIR 1 2

// RIGHT: "2" = two volumes, "1" and "2" are those volumes
AIR 2 1 2
```

The error message "you should check coherency with number of volumes declared in composition" means the code read the first integer as a count that doesn't match the remaining numbers. Always write `<NAME> <count> <vol1> <vol2> …`. This is an instance of rule 4: it applies to every list in the deck, not only GEOMCOMP.

### 3. `NORM` after `END_SOURCE` → "next keyword expected is END_SOURCES_LIST"

```
// WRONG: NORM placed after the source block
SOURCES_LIST 1
SOURCE NEUTRON
POINT 0. 0. 0.
ANGULAR_DISTRIBUTION ISOTROPIC
ENERGETIC_DISTRIBUTION SPECTRUM MONOKINETIC 0.8
TIME_DISTRIBUTION DIRAC 0.
END_SOURCE
NORM 13              ← parser expects END_SOURCES_LIST here, not NORM
END_SOURCES_LIST

// RIGHT: NORM before the first SOURCE
SOURCES_LIST 1
NORM 13              ← total intensity for the whole list
SOURCE NEUTRON
POINT 0. 0. 0.
ANGULAR_DISTRIBUTION ISOTROPIC
ENERGETIC_DISTRIBUTION SPECTRUM MONOKINETIC 0.8
TIME_DISTRIBUTION DIRAC 0.
END_SOURCE
END_SOURCES_LIST
```

`NORM` is a parameter of the `SOURCES_LIST` block, not of an individual source. It must appear between `SOURCES_LIST n` and the first `SOURCE`.

### 4. Grid: counting intervals instead of bounds → "error reading file … next word is <bound>"

```
// WRONG: 11 values listed but only 2 declared as bounds;
// the parser reads "2", consumes two bounds, then chokes on the third value
GRID_ENERGY 2
20. 5. 1. 0.1 0.01 1.E-3 1.E-4 1.E-5 1.E-6 1.E-7 1.E-8 1.E-9 1.E-10 1.E-11

// RIGHT: the count is the number of BOUNDS (one more than the number of groups)
GRID_ENERGY 11
20. 5. 1. 0.1 0.01 1.E-3 1.E-4 1.E-5 1.E-6 1.E-7 1.E-8 1.E-9 1.E-10 1.E-11
```

The error is reported "before/about" the first value that does not fit the declared count, which makes it look like a grid-value problem when it is really a count problem. Count your bounds: N groups → N+1 bounds (ch. 14, PDF p. 213).

### 5. SCORE geometric element without its count → parse error at the next keyword or comment

```
// WRONG: VOLUME SUM expects nb(elements) then the list; "1" is read as the
// count of one volume, and the parser then looks for the volume number —
// it finds END_SCORE (or a comment / blank line) and fails
SCORE 1
1 TRACK
GRID GRID_ENERGY
VOLUME SUM 1
END_SCORE

// RIGHT: count = 1, then the single volume number
SCORE 1
1 TRACK
GRID GRID_ENERGY
VOLUME SUM 1 1
END_SCORE
```

The same pattern applies to `VOLUME LIST`, `FRONTIER LIST/SUM` (count is in *pairs*), `CELL LIST/SUM` and `POINT LIST`. When the error message says "last block keyword read was: SCORE … next word is : //", suspect a missing count somewhere in the score entries before that comment.

## How to answer a request

1. Do Step 0 with the user; ask only for what is missing.
2. Write the deck block by block in the order above, applying the four house rules (rule 4 — count-then-list — on every list), reading each block's chapter in `../tripoli4/docs/` first.
3. Run the Step 12 checklist, including the count-then-list audit.
4. Deliver the deck with, for each block, the guide chapter and PDF page used, e.g. "(ch. 12 *Defining sources*, PDF p. 141)". State plainly any value you assumed.
