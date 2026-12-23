# CAM & CNC Operations: Lathe, Milling & AI-Assisted G-Code Evaluation

A university team project from **Advanced Production System Design (Chapter 2)** at Constructor University Bremen. The repository covers CAD modeling and assembly in **Onshape**, CAPP process planning, manual **FANUC-style G-code** development and simulation in **LatheLab** and **MillLab**, and a comparative evaluation of **Generative AI CNC programming** (drawing-driven Mode I vs. CAD-data-driven Mode II) for C45 medium-carbon steel components.

> **My Role (Youngu Kang — Part C):** Authored the manual 2-setup turning G-code (`APSD-LATHE`), configured stock dimensions, tooling, and G54 datums in **LatheLab**, verified collision-free toolpaths (`M30`, 0 errors, 0 warnings), and documented simulator scope boundaries.

## Preview

- **LatheLab Simulation (Setup 1 & Setup 2):**
  <img width="2710" height="1482" alt="setup_01_screenshot" src="https://github.com/user-attachments/assets/4e3d8e6e-fb9b-4a96-aaa1-974c578fe70b" />

  <img width="2717" height="1486" alt="setup_02_screenshot" src="https://github.com/user-attachments/assets/c28b93ea-63a0-4975-a9e3-11c9dbf9f16a" />

- **MillLab Simulation (Setup 1 & Setup 2):**
  <img width="1912" height="906" alt="setup_01_screenshot" src="https://github.com/user-attachments/assets/dc1914a1-099e-44ea-b053-2db3c12b4d15" />

  <img width="1913" height="904" alt="setup_02_screenshot" src="https://github.com/user-attachments/assets/290076d2-13df-4ee3-aeb2-843cf635e5dd" />


## Project Overview

1. **Part A — Onshape CAD Modeling & Assembly**
   - Parametric 3D modeling of `APSD-MILLING` (variable center-to-center distance `x`), assembly with `APSD-LATHE` using Mate Connectors and Fastened Mates, exploded view, BOM, and 2D engineering drawings.

2. **Part B — Process Planning, Tooling & Setups**
   - Unified **C45 (AISI 1045)** medium-carbon steel assumption, raw stock sizing, workholding strategies, multi-setup datum reorientations, and operation route sheets (`Op 10`–`Op 80`).

3. **Part C — Manual Lathe G-Code & LatheLab Simulation *(My Contribution)***
   - Programmed two sequential chucking setups (`setup_01_complete.nc`, `setup_02_complete.nc`) using **Ø105 × 250 mm** bar stock with a 13 mm existing axial bore and **G54** datums on each end face.
   - **Tools & Parameters:**
     - `T0101` (OD Roughing): `G96 S200`, `G50 S2500`, `F0.20–0.25 mm/rev` (`Op 10`, `Op 20`, `Op 60`, `Op 70A`)
     - `T0202` (OD Finishing): `G96 S220`, `G50 S3000`, `F0.12 mm/rev` (`Op 30`, `Op 70B`)
     - `T0606` (Internal Boring Bar): `G96 S180`, `G50 S2500`, `F0.12 mm/rev` (`Op 40` direct axial `G01` passes for safe retract)
     - `T0404` (External Threading): `G97 S600`, `5.0 mm` pitch (`Op 50` `G76` cycle to `Z-115.0` with 5 mm runout clearance before the R5 fillet)
   - **Verification:** Both setups ran to `M30` with **0 errors and 0 warnings**. Non-axisymmetric features (7.98 × 4.1 mm lug, 6 × 3.52 mm bolt-circle holes) and deep blind internal threading were documented as secondary operations outside 2-axis turning scope.

4. **Part D — Manual Milling G-Code & MillLab Simulation**
   - Two-setup FANUC 0i-M-style G-code (`OP01`–`OP07`) on **160 × 120 × 30 mm** C45 stock with a 180° flip about `X80` (`X_new = 160 - X_original`).
   - Uses `T01/H01` (Ø50 mm face mill), `T02/H02` (Ø10 mm end mill), and `T03/H03` (Ø6 mm end mill) with direct cutter-center coordinates (`G40`) and Python/Matplotlib trajectory plots.

5. **Part E — Dual-Mode Generative AI CNC Programming**
   - Benchmarked **Gemini** across four human-in-the-loop gates: **G1 (Geometry)**, **G2 (Process)**, **G3 (Code)**, and **G4 (Simulation)**.
   - **Mode I (Drawing-Driven):** Supplied 2D/isometric drawings and prompts.
   - **Mode II (CAD-Data-Driven):** Supplied structured JSON feature manifests extracted via `onshape_cam_extractor.py` (**Onshape REST API v6**).

## Validation Comparison (Manual vs. AI Modes)

| Workpiece | Source Mode | Input Coverage | Key Revisions & Findings | Result |
| :--- | :--- | :--- | :--- | :--- |
| `APSD-LATHE` | Manual Baseline | Full drawing & CAPP route | 2-setup turning NC verified in LatheLab (0 errors) | **Pass (DONE)** |
| `APSD-LATHE` | AI Mode I | 2D / Isometric / Section views | Human fixes to thread dimensions, drilling radius & Z clearance | **Pass (DONE)** |
| `APSD-LATHE` | AI Mode II | Onshape API JSON + G1 dims | `rev_v3`: removed `G80`/`M01`, added `G70` clearance & `Op 40` feed retract | **Pass (DONE)** |
| `APSD-MILLING` | Manual Baseline | Full drawing & CAPP route | 7-operation, 2-setup milling NC verified in MillLab | **Pass (DONE)** |
| `APSD-MILLING` | AI Mode I | 2D / Isometric / Section views | Radius/dimension mismatches & missing features | **Fail (G3 & G4)** |
| `APSD-MILLING` | AI Mode II | Onshape API JSON + G1 dims | 48 `G02`/`G03` `I`/`J` arc radius errors on compound curves (`R115`/`R60`/`R8`) | **Fail (G3 & G4)** |

## Repository Structure

```text
├── 00_Report/               # Project report (Chapter02_Report.pdf)
├── 01_Onshape_Drawings/     # 2D drawings (PDF), STL exports & Onshape link
├── 02_Process_Plans/        # Lathe & milling route sheets
├── 03_Lathe_Human/          # Manual lathe G-code (op_10–op_70, setup_01/02) & screenshots
├── 04_Mill_Human/           # Manual milling G-code (op_10–op_70, setup_01/02) & screenshots
├── 05_AI_CNC_PROGRAMMING/   # Mode I & Mode II prompts, logs, NC files & Onshape extractors
└── README.md
```

## Tools & Technologies

- **CAD / CAM & Simulation:** Onshape, LatheLab, MillLab
- **CNC Programming:** FANUC-style G-code (`G70`/`G71`/`G76`, `G02`/`G03`, `G43`, `G54`, `G96`/`G97`)
- **Automation & Analysis:** Python (Onshape REST API v6 JSON feature extractor, Matplotlib)
- **Engineering Topics:** Process Planning (CAPP), Multi-Setup Workholding, Toolpath Verification, Human-in-the-Loop AI Evaluation

## Author

- **Youngu Kang** — B.Sc. Industrial Engineering & Management (Minor in Data Science), Constructor University Bremen
- *Team 09 Project* (with Michelle Beckmann, Aya Ezzoubairi, and Keisuke Iwanami)
