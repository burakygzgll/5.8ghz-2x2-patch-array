<div align="center">

# 5.8 GHz 2×2 Microstrip Patch Antenna Array

**Tolerance-aware 5.8 GHz ISM-band 2×2 corporate-fed microstrip patch antenna array designed in Ansys HFSS and packaged as a fabrication-ready 2-layer RF PCB.**

[English](README.md) · [Türkçe](README.tr.md)

![Ansys HFSS](https://img.shields.io/badge/Ansys-HFSS-FFB71B?style=flat-square)
![KiCad](https://img.shields.io/badge/KiCad-9-314CB0?style=flat-square&logo=kicad&logoColor=white)
![Band](https://img.shields.io/badge/Band-5.8%20GHz%20ISM-007ACC?style=flat-square)
![Status](https://img.shields.io/badge/Status-Fab--Ready%20%2F%20Pre--VNA-brightgreen?style=flat-square)
[![License](https://img.shields.io/badge/License-MIT%20%2F%20CERN--OHL--P%20v2-blue?style=flat-square)](LICENSE)

<br />

<img src="pcb/fab_jlcpcb/Proje1A_3D_Top.png" alt="5.8 GHz 2x2 Patch Antenna Array 3D Top Render" width="760" />

</div>

---

<details>
<summary><b>Table of Contents</b></summary>

- [Overview](#overview)
- [Key Specifications & Progressive HFSS Results](#key-specifications--progressive-hfss-results)
- [Corporate Feed Architecture](#corporate-feed-architecture)
- [Notable RF Design Decisions](#notable-rf-design-decisions)
- [Simulation & Analysis (Ansys HFSS)](#simulation--analysis-ansys-hfss)
- [Hardware Design (2-Layer RF PCB)](#hardware-design-2-layer-rf-pcb)
- [Repository Structure](#repository-structure)
- [Getting Started & Reproduction](#getting-started--reproduction)
- [Hardware Status & VNA Validation Plan](#hardware-status--vna-validation-plan)
- [AI-Assisted Workflow Transparency](#ai-assisted-workflow-transparency)
- [License](#license)
- [Contact](#contact)

</details>

## Overview

This repository contains the end-to-end electromagnetic design, parametric tolerance study, and 2-layer PCB fabrication package for a **5.8 GHz ISM-band (5.725–5.875 GHz) 2×2 planar microstrip patch antenna array**.

The array is developed across four progressive **Ansys HFSS** stages—from a single `100 Ω` inset-fed patch to a symmetric `50 Ω → 70.7 Ω λg/4 → 100 Ω` corporate-fed 2×2 array—followed by an **FR-4 dielectric permittivity tolerance sweep** ($\varepsilon_r = 4.2, 4.4, 4.6$) and a quantitative **FR-4 vs. Rogers RO4350B** substrate trade-off study. The final design is exported as a fabrication-ready `68 × 68 mm` 2-layer FR-4 PCB (`ENIG` finish, soldermask-free top RF window, `50 Ω` edge-launch SMA).

## Key Specifications & Progressive HFSS Results

| Stage / Analysis | Architecture & Verified HFSS Performance | Artifact |
| :--- | :--- | :--- |
| **Stage 1 — Single Patch** | `1.6 mm` FR-4 ($\varepsilon_r = 4.4, \tan\delta = 0.02$), `100 Ω` inset feed ($W = 15.73\ \text{mm}$, $L = 11.38\ \text{mm}$, $y_0 = 3.10\ \text{mm}$): **$f_0 = 5.820\ \text{GHz}$**, **$S_{11} = -26.36\ \text{dB}$** (`-21.70 dB` @ 5.80 GHz), **210 MHz** `-10 dB` BW (`5.72–5.93 GHz`) | [`hfss/01_single_patch_5p8ghz.aedt`](hfss/01_single_patch_5p8ghz.aedt) |
| **Stage 2 — 2×1 Sub-Array** | Two inset-fed patches (`d = 30 mm`, $0.58\lambda_0$) combined via symmetric `100 Ω \|\| 100 Ω → 50 Ω` T-junction: **$f_0 = 5.810\ \text{GHz}$**, **$S_{11} = -14.34\ \text{dB}$** (`-14.29 dB` @ 5.80 GHz), **210 MHz** `-10 dB` BW (`5.70–5.91 GHz`) | [`hfss/02_array_2x1_5p8ghz.aedt`](hfss/02_array_2x1_5p8ghz.aedt) |
| **Stage 3 — 2×2 Corporate Array** | Symmetric 4-element planar array (`50 Ω` SMA → `70.7 Ω λg/4` transformers → `100 Ω` inset branches), same-orientation in-phase excitation: **$S_{11} = -12.77\ \text{dB}$ @ 5.80 GHz** (`-15.15 dB` @ 5.70 GHz), broadband match across full 5.8 GHz ISM band | [`hfss/03_array_2x2_5p8ghz_v2.aedt`](hfss/03_array_2x2_5p8ghz_v2.aedt) |
| **Stage 4A — FR-4 $\varepsilon_r$ Tolerance** | Parametric sweep across realistic FR-4 manufacturing spread ($\varepsilon_r = 4.2, 4.4, 4.6$): **$S_{11}$ @ 5.80 GHz stays below `-10 dB` in all corners** (`-15.23 dB`, `-12.77 dB`, `-10.56 dB`) | [`measurements/`](measurements/) |
| **Stage 4B — FR-4 vs. Rogers RO4350B** | Substrate comparison against `0.762 mm` **Rogers RO4350B** ($\varepsilon_r = 3.48, \tan\delta = 0.0037$): higher $Q$ / narrower `-10 dB` BW (**90 MHz** @ `5.89 GHz`, `-12.35 dB`) vs. lossier, wider-band FR-4 | [`hfss/04_array_2x2_ro4350b.aedt`](hfss/04_array_2x2_ro4350b.aedt) |
| **Stage 5 — 2-Layer RF PCB** | `68 × 68 mm` `1.6 mm` FR-4 (`ENIG`), unbroken `B.Cu` solid GND plane, soldermask-free `F.Mask` RF window over patches & feed network, 4× `M3` corner mounting holes, `50 Ω` edge-launch SMA, JLCPCB Gerbers & Drills | [`pcb/5p8ghz_2x2_patch_array.kicad_pcb`](pcb/5p8ghz_2x2_patch_array.kicad_pcb) |

## Corporate Feed Architecture

```mermaid
flowchart LR
    SMA["50 Ω Edge-Launch SMA"] --> T1["50 Ω → 100 Ω || 100 Ω Split"]
    T1 --> QW1["70.7 Ω λg/4 Transformer (Upper)"]
    T1 --> QW2["70.7 Ω λg/4 Transformer (Lower)"]
    QW1 --> P1["Patch 1 (100 Ω Inset)"]
    QW1 --> P2["Patch 2 (100 Ω Inset)"]
    QW2 --> P3["Patch 3 (100 Ω Inset)"]
    QW2 --> P4["Patch 4 (100 Ω Inset)"]
```

## Notable RF Design Decisions

1. **Same-Orientation Corporate Feed Topology:** All four patches share identical polarization orientation so equal-length symmetric branches excite every element **in phase** without requiring a lossy $\lambda_g/2$ meandered phase-inversion section.
2. **Tolerance-Aware FR-4 Design ($\varepsilon_r \in [4.2, 4.6]$):** Rather than tuning for a razor-thin nominal dip that drifts out of band on real FR-4, the corporate feed network maintains **$S_{11} < -10.5\ \text{dB}$ at 5.80 GHz** across the entire $\pm 0.2$ permittivity spread.
3. **Soldermask-Free Top RF Window (`F.Mask` Opening):** Standard LPI soldermask adds uncontrolled dielectric loading ($\varepsilon_r \approx 3.5\text{--}4.0$, high $\tan\delta$) at 5.8 GHz. Opening `F.Mask` over the radiating patches and microstrip feed lines with **ENIG** finish keeps the fabricated resonance close to the HFSS model.
4. **Quantified FR-4 vs. Rogers RO4350B Trade-Off:** Modeling both substrates shows why `1.6 mm` FR-4 offers wider impedance bandwidth and low prototype cost while `0.762 mm` RO4350B dramatically cuts dielectric loss ($\tan\delta = 0.0037$ vs. $0.02$) at the cost of a tighter `90 MHz` resonance that demands tighter etching/tuning tolerance.

## Simulation & Analysis (Ansys HFSS)

### Progressive $S_{11}$ Return Loss Verification

| Stage 1 — Single Patch (`5.82 GHz`, `-26.36 dB`) | Stage 2 — 2×1 Sub-Array (`5.81 GHz`, `-14.34 dB`) |
| :---: | :---: |
| <img src="measurements/stage1_single_patch_s11.png" alt="Single Patch S11" width="420" /> | <img src="measurements/stage2_2x1_array_s11.png" alt="2x1 Sub-Array S11" width="420" /> |

| Stage 3 — 2×2 Corporate Array (FR-4 `1.6 mm`) | Stage 4A — FR-4 $\varepsilon_r$ Tolerance (`4.2 / 4.4 / 4.6`) |
| :---: | :---: |
| <img src="measurements/stage3_2x2_array_s11.png" alt="2x2 Corporate Array S11" width="420" /> | <img src="measurements/stage4_fr4_er_tolerance.png" alt="FR-4 Er Tolerance" width="420" /> |

| Stage 4B — Rogers RO4350B (`0.762 mm`) | FR-4 vs. Rogers RO4350B Direct Comparison |
| :---: | :---: |
| <img src="measurements/stage4_ro4350b_2x2_s11.png" alt="Rogers RO4350B 2x2 S11" width="420" /> | <img src="measurements/stage4_fr4_vs_rogers_s11.png" alt="FR-4 vs Rogers Comparison" width="420" /> |

### Summary: Target vs. Simulated Performance (Final 2×2 FR-4 Array)

| Metric | Target | Simulated (HFSS) | Status |
| :--- | :---: | :---: | :---: |
| Operating Band | 5.725–5.875 GHz (ISM) | Full ISM band covered | Pass |
| $S_{11}$ @ 5.80 GHz (Nominal $\varepsilon_r = 4.4$) | < -10 dB | -12.77 dB | Pass |
| $S_{11}$ @ 5.80 GHz Worst-Case ($\varepsilon_r = 4.6$) | < -10 dB | -10.56 dB | Pass |
| $S_{11}$ @ 5.80 GHz Best-Case ($\varepsilon_r = 4.2$) | < -10 dB | -15.23 dB | Pass |

## Hardware Design (2-Layer RF PCB)

### PCB Layout & 3D Renders

| 3D Top View (ENIG + Soldermask-Free RF Window) | 3D Bottom View (Unbroken Solid GND Plane) |
| :---: | :---: |
| <img src="pcb/fab_jlcpcb/Proje1A_3D_Top.png" alt="PCB 3D Top" width="420" /> | <img src="pcb/fab_jlcpcb/Proje1A_3D_Bottom.png" alt="PCB 3D Bottom" width="420" /> |

<p align="center">
  <img src="pcb/pcb_layout_preview.png" alt="Annotated 2-Layer PCB Layout Preview" width="680" />
</p>

### Fabrication Specifications

| Property | Value |
| :--- | :--- |
| EDA Tool | KiCad 9 |
| Board Dimensions | `68 × 68 mm` |
| Layer Count & Stackup | 2-Layer (`F.Cu` RF Patches & Feed / `B.Cu` Unbroken Solid GND) |
| Substrate & Finish | `1.6 mm` FR-4, **ENIG** surface finish, `F.Mask` opened over RF window |
| RF Connector | `50 Ω` edge-launch SMA |
| Fabrication Pack | [`pcb/fab_jlcpcb/gerbers/`](pcb/fab_jlcpcb/gerbers/) |

## Repository Structure

```text
5.8ghz-2x2-patch-array/
├── DESIGN_SPEC.md                          # Analytical dimensions, stack-up & 5-stage design plan
├── README.md                               # English documentation
├── README.tr.md                            # Turkish documentation
├── hfss/
│   ├── 01_single_patch_5p8ghz.aedt         # Stage 1: Single 100 Ω inset-fed patch (FR-4 1.6 mm)
│   ├── 02_array_2x1_5p8ghz.aedt            # Stage 2: 2×1 sub-array + symmetric T-junction
│   ├── 03_array_2x2_5p8ghz_v2.aedt         # Stage 3: Final 2×2 corporate-fed planar array (FR-4)
│   └── 04_array_2x2_ro4350b.aedt           # Stage 4: Rogers RO4350B (0.762 mm) comparison model
├── measurements/
│   ├── *.s1p                               # HFSS Touchstone S1P exports (Stages 1–4 & εr sweeps)
│   └── *.png                               # S11 plots & tolerance/substrate comparisons
├── pcb/
│   ├── 5p8ghz_2x2_patch_array.kicad_pcb    # KiCad 9 2-layer 68×68 mm RF PCB
│   ├── 2x2_patch_array_{top_copper,board_outline}.dxf
│   ├── pcb_layout_preview.png              # Annotated 2D layout preview
│   └── fab_jlcpcb/                         # Production Gerbers, PTH/NPTH Drills, 3D Top/Bottom PNGs
└── scripts/                                # PyAEDT parametric HFSS sweep & plotting scripts
```

## Getting Started & Reproduction

- **Ansys HFSS:** Open any `.aedt` file under `hfss/` in Ansys Electronics Desktop (HFSS) to inspect geometry, boundaries, ports, and solution setups.
- **PyAEDT Scripts:** Run the parametric scripts in `scripts/` inside a Python 3.12+ environment with `pyaedt`, `numpy`, and `matplotlib` installed.
- **KiCad 9 PCB:** Open [`pcb/5p8ghz_2x2_patch_array.kicad_pcb`](pcb/5p8ghz_2x2_patch_array.kicad_pcb) in KiCad 9, or upload [`pcb/fab_jlcpcb/gerbers/`](pcb/fab_jlcpcb/gerbers/) directly to JLCPCB (`2-layer`, `1.6 mm FR-4`, `ENIG`).

## Hardware Status & VNA Validation Plan

> **Status: Design & HFSS Verification Complete — Scheduled for PCB Fabrication & VNA Testing**
>
> Planned physical characterization on a lab Vector Network Analyzer (VNA):
> - [ ] Fabricate `2-layer 1.6 mm FR-4` (`ENIG`) board and solder `50 Ω` edge-launch SMA connector.
> - [ ] Perform `4.5 – 7.0 GHz` 1-port SOLT calibration at the SMA reference plane.
> - [ ] Export measured `.s1p` into `measurements/` and overlay against HFSS nominal & $\varepsilon_r \in [4.2, 4.6]$ curves.
> - [ ] Append assembled board photos and measured vs. simulated comparison to this repository.

## AI-Assisted Workflow Transparency

This project explores **minimal, targeted AI assistance** in RF hardware engineering using **Google Antigravity**, while keeping all electromagnetic architecture, impedance matching, substrate selection, and PCB layout decisions human-driven:

- **Manual Core Engineering:** Antenna topology, analytical microstrip/inset sizing, corporate feed architecture, substrate trade-off criteria, and KiCad PCB fabrication preparation.
- **Minimal AI Scope:** PyAEDT parametric sweep/plotting scripts (`scripts/stage*.py`, `scripts/solve_and_inspect.py`) and structured pre-fabrication review checks—with every electromagnetic result solved deterministically by **Ansys HFSS**.

## License

- **Hardware / PCB / HFSS Models (`pcb/`, `hfss/`):** Licensed under the **CERN Open Hardware Licence Version 2 — Permissive (CERN-OHL-P v2)**. See [LICENSE-HARDWARE](LICENSE-HARDWARE).
- **Scripts & Documentation (`scripts/`):** Licensed under the **MIT License**. See [LICENSE](LICENSE).

## Contact

**Burak Yağız Güllü** — [LinkedIn](https://www.linkedin.com/in/gulluburakyagiz/) · [GitHub](https://github.com/burakygzgll) · `gulluburakyagiz@gmail.com`
