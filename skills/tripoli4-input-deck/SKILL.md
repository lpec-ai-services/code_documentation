---
name: tripoli4-input-deck
description: Step-by-step method to write a NEW TRIPOLI-4® (T4, v12) input deck (data file / jeu de données) from scratch — house rules (LANG ENGLISH, // comments, TITLE first in GEOMETRY), isotope naming (C-NAT, bound hydrogen H1_ZRH / H1_H2O), temperature interpolation and the order to build the blocks GEOMETRY, BOUNDARY_CONDITION, COMPOSITION, GEOMCOMP, SOURCES_LIST, RESPONSES, GRID_LIST, SCORE, SIMULATION. Use when the user asks to create, draft, scaffold or restructure a TRIPOLI-4 input file. Keyword syntax comes from the tripoli4 skill's user guide. Not for TRIPOLI-5 (Python API).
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
4. Define the volumes from the outside in. Each `VOLU` ends with `ENDV`. Use the operators in the order of App. B C-3.f: `SMASH`, `VMINUS`, `INTE`, `UNION`, then `FICTIVE`, `VOL_EXCEPT`. Volume numbers must not start with `0`.
5. Add at least one `GRAPH` 2D-cut (and `COLOR`) to check the geometry, and `POSITION x y z` to check points.
6. Close with `ENDGEOM`.
7. Check: run the deck once with only the geometry and look at the 2D views (or T4G, ch. 38). Lengths below 1e-4 cm are meaningless (ch. 7.1).

Optional, after the geometry: `VOLSURF … END_VOLSURF` (ch. 8) to give volumes/areas used to normalize scores.

### Step 3 — `BOUNDARY_CONDITION … END_BOUNDARY_CONDITION` (ch. 9, optional)

Leakage is the default on the outer boundary, so this block is only needed for `REFLECTION`, `TRANSLATION`, `COSINUS`, `ALBEDO` or `ROTATION`. Each line is `num(vol) <TYPE_CONDITION> num(face)`: the condition is oriented and applies to particles leaving that volume through that face.

### Step 4 — `COMPOSITION … END_COMPOSITION` (ch. 10, `10-defining-compositions.md`)

One entry per material: `POINT_WISE <temperature> <NAME>`, the number of isotopes, then `isotope concentration` pairs. The count after `COMPOSITION` must equal the number of materials. Isotope names must exist in the nuclear-data dictionary (ch. 3). Give materials explicit UPPERCASE names (`FUEL_UO2`, `WATER_300K`) — they are reused in `GEOMCOMP`, `RESPONSES` and `SCORE`.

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

### Step 6 — `SOURCES_LIST … END_SOURCES_LIST` (ch. 12, `12-defining-sources.md`)

Number of sources, optional `NORM`, then for each source: particle type, spatial part (`POINT` or `FACTORIZED` with `FRAME` and `GEOMETRIC_DISTRIBUTION`), `ANGULAR_DISTRIBUTION`, `ENERGETIC_DISTRIBUTION`, `TIME_DISTRIBUTION`, closing keyword. The guide writes the closing keyword `END_SOURCE` in ch. 12 syntax and `END_SOURCES` in its examples and in the translation table (App. C); use `END_SOURCES` as in the guide's worked example. For a criticality case the source is only the initial guess: spread it over the fissile volumes.

### Step 7 — `RESPONSES … END_RESPONSES` (ch. 13)

What is computed: `FLUX`, `CURRENT`, `REACTION`, `DOSE`, `DEPOSITED_ENERGY`, … Always give a `NAME` to each response so scores refer to names, not to positions (numbering shifts when a response is added). Reaction codes are in tables 13.1/13.2.

### Step 8 — `GRID_LIST … END_GRID_LIST` (ch. 14)

Energy (and time/angle) grids by name. Predefined grids (`GAM2`, `APOLLO_172`, `TRIPOLI_315`, …) need no bounds. User grids: nb(bounds) then the bounds, monotonic; there is one more bound than intervals. `IN_LIN n` / `IN_LOG n` generate bounds and count in nb(bounds).

### Step 9 — `SCORE … END_SCORE` (ch. 15, `15-defining-scores.md`)

Per score: optional `NAME`, the response (name or number), the estimator (`TRACK`, `COLL`, `SURF`, `FLUX_PT`), `GRID <grid>`, then the geometric element (`VOLUME LIST/SUM`, `FRONTIER LIST/SUM vol1 vol2`, `CELL …`, `POINT LIST`). The `SCORE` count must match.

### Step 10 — Optional blocks

Only if needed, each after the blocks it depends on: `VARIANCE_REDUCTION` (ch. 17–20), `PERTURBATION_LIST` (ch. 28–30), `HOMOGENIZE` (ch. 21), `CALCULATION` volume/density checks (ch. 23), `STORAGE` (ch. 27), `OUTPUT` (ch. 31), depletion/activation (ch. 40–41).

### Step 11 — `SIMULATION … END_SIMULATION` (ch. 22, `22-defining-numerical-simulation-parameters.md`)

Last block. Mandatory: `BATCH`, `SIZE`, `PARTICLE n <TYPES>`. Then the mode: `CRITICALITY` (+ `DISCARD n` for inactive batches), `FIXED_SOURCES_CRITICALITY`, or nothing / `SHIELDING` for shielding. Useful options: `EDITION`, `ENERGY_INF/ENERGY_SUP`, `XML_EXPORT`, `KEEP_RESULT`, and `TEMPERATURE_INTERPOL LINEAR` when a material temperature is not in the library (see Step 4). In shielding mode monitoring adds 500 particles in batch 1 (`MONITORING 0` disables it).

### Step 12 — Check before delivering

- [ ] Line 1 is `LANG ENGLISH`; no French/old keyword left (check against `48-translation-keywords.md`).
- [ ] Only `//` comments, each one before a keyword, never between a keyword and its value.
- [ ] `TITLE` is the first line after `GEOMETRY`; no comment between them.
- [ ] Every block is closed by its own `END…` keyword (`ENDV`, `ENDGEOM`, `END_COMPOSITION`, …).
- [ ] Every count (`COMPOSITION n`, `SOURCES_LIST n`, `RESPONSES n`, `GRID_LIST n`, `SCORE n`, isotopes, volumes in lists) matches the items that follow.
- [ ] Natural elements written with `-NAT` (carbon = `C-NAT`); bound hydrogen uses its thermal-scattering name (`H1_ZRH` in ZrH₂, `H1_H2O` in water, …); every isotope name exists in the dictionary.
- [ ] Temperatures are integers; if any is not in the library, `TEMPERATURE_INTERPOL` is in `SIMULATION`.
- [ ] Every volume has one composition; names used in `GEOMCOMP`/`RESPONSES`/`SCORE` are defined above.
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
// VOLUME <-> MATERIAL
// ------------------------------------------------------------
GEOMCOMP
INOX_STEEL 2 3 6
SOLUTION_U 2 5 8
CONCRETE 1 2
AIR 3 1 4 7
END_GEOMCOMP

// ------------------------------------------------------------
// SOURCE: initial fission guess at the centre of the left solution
// ------------------------------------------------------------
SOURCES_LIST 1
SOURCE NEUTRON
POINT -15.1 0. 199.57
ANGULAR_DISTRIBUTION ISOTROPIC
ENERGETIC_DISTRIBUTION SPECTRUM WATT_SPECTRUM
TIME_DISTRIBUTION DIRAC 0.
END_SOURCES
END_SOURCES_LIST

// ------------------------------------------------------------
// RESPONSES, GRIDS, SCORES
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
GRID_FLUX 10
20. 5. 1. 0.1 0.01 1.E-3 1.E-4 1.E-5 1.E-6 1.E-11
END_GRID_LIST

SCORE 2
// Track-length flux in the air above both solutions
NAME FLUX_AIR
FLUX_NEUTRON TRACK
GRID GRID_FLUX
VOLUME LIST 2 4 7
// U238 total reaction rate in both solutions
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
- The `SCORE` entries use the full form of ch. 15.7 (`NAME`, response name, estimator). The guide's ch. 5 example uses the short form (`1 TRACK` / `GRID …` / `VOLUME LIST …`). Both are valid; keep one form per deck.
- Before reusing any piece, re-read its chapter: the skeleton shows the structure, the guide is the reference.

## How to answer a request

1. Do Step 0 with the user; ask only for what is missing.
2. Write the deck block by block in the order above, applying the three house rules, reading each block's chapter in `../tripoli4/docs/` first.
3. Run the Step 12 checklist.
4. Deliver the deck with, for each block, the guide chapter and PDF page used, e.g. "(ch. 12 *Defining sources*, PDF p. 141)". State plainly any value you assumed.
