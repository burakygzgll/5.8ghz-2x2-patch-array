# 5.8 GHz 2×2 Microstrip Patch Antenna Array (Ansys HFSS → 2-Layer PCB → VNA)

A complete **5.8 GHz ISM-band (5.725–5.875 GHz) 2×2 planar microstrip patch antenna array** with a symmetric corporate feed network (`50 Ω → 70.7 Ω λg/4 → 100 Ω` inset-fed elements), designed and simulated end-to-end in **Ansys HFSS** across four progressive stages—including **FR-4 dielectric tolerance analysis ($\varepsilon_r = 4.2, 4.4, 4.6$)** and a **FR-4 vs. Rogers RO4350B** substrate trade-off study—and packaged as a fabrication-ready `68 × 68 mm` 2-layer PCB (`ENIG`, soldermask-free top RF window, `50 Ω` edge-launch SMA).

![3D Top Render](pcb/fab_jlcpcb/Proje1A_3D_Top.png)

---

## Key Engineering Highlights

| Stage / Analysis | Architecture & Verified HFSS Performance | Artifact |
|---|---|---|
| **Stage 1 — Single Patch** | `1.6 mm` FR-4 ($\varepsilon_r = 4.4, \tan\delta = 0.02$), `100 Ω` inset feed ($W = 15.73\ \text{mm}$, $L = 11.38\ \text{mm}$, $y_0 = 3.10\ \text{mm}$): **$f_0 = 5.820\ \text{GHz}$**, **$S_{11} = -26.36\ \text{dB}$** (`-21.70 dB` @ 5.80 GHz), **210 MHz** `-10 dB` BW (`5.72–5.93 GHz`) | `hfss/01_single_patch_5p8ghz.aedt` |
| **Stage 2 — 2×1 Sub-Array** | Two inset-fed patches (`d = 30 mm`, $0.58\lambda_0$) combined via symmetric `100 Ω || 100 Ω → 50 Ω` T-junction: **$f_0 = 5.810\ \text{GHz}$**, **$S_{11} = -14.34\ \text{dB}$** (`-14.29 dB` @ 5.80 GHz), **210 MHz** `-10 dB` BW (`5.70–5.91 GHz`) | `hfss/02_array_2x1_5p8ghz.aedt` |
| **Stage 3 — 2×2 Corporate Array** | Symmetric 4-element planar array (`50 Ω` SMA → `70.7 Ω λg/4` transformers → `100 Ω` inset branches), same-orientation in-phase excitation: **$S_{11} = -12.77\ \text{dB}$ @ 5.80 GHz** (`-15.15 dB` @ 5.70 GHz), broadband match across full 5.8 GHz ISM band | `hfss/03_array_2x2_5p8ghz_v2.aedt` |
| **Stage 4A — FR-4 $\varepsilon_r$ Tolerance** | Parametric sweep across realistic FR-4 manufacturing spread ($\varepsilon_r = 4.2, 4.4, 4.6$): **$S_{11}$ @ 5.80 GHz stays below `-10 dB` in all corners** (`-15.23 dB`, `-12.77 dB`, `-10.56 dB`) | `measurements/stage4_fr4_er*.s1p` |
| **Stage 4B — FR-4 vs. Rogers RO4350B** | Substrate comparison against `0.762 mm` **Rogers RO4350B** ($\varepsilon_r = 3.48, \tan\delta = 0.0037$): higher Q / narrower `-10 dB` BW (**90 MHz** @ `5.89 GHz`, `-12.35 dB`) vs. lossier, wider-band FR-4 | `hfss/04_array_2x2_ro4350b.aedt` |
| **Stage 5 — 2-Layer RF PCB** | `68 × 68 mm` `1.6 mm` FR-4 (`ENIG`), unbroken `B.Cu` solid GND plane, soldermask-free `F.Mask` RF window over patches & feed network, 4× `M3` corner mounting holes, `50 Ω` edge-launch SMA pad, complete JLCPCB Gerbers & Drills | `pcb/5p8ghz_2x2_patch_array.kicad_pcb` |

---

## Notable RF Design Decisions

1. **Same-Orientation Corporate Feed Topology:** All four patches share identical polarization orientation so equal-length symmetric branches excite every element **in phase** without requiring a lossy $\lambda_g/2$ meandered phase-inversion section.
2. **Tolerance-Aware FR-4 Design ($\varepsilon_r \in [4.2, 4.6]$):** Rather than tuning for a razor-thin nominal dip that drifts out of band on real FR-4, the corporate feed network maintains **$S_{11} < -10.5\ \text{dB}$ at 5.80 GHz** across the entire $\pm 0.2$ permittivity spread.
3. **Soldermask-Free Top RF Window (`F.Mask` Opening):** Standard LPI soldermask adds uncontrolled dielectric loading ($\varepsilon_r \approx 3.5\text{--}4.0$, high $\tan\delta$) at 5.8 GHz. Opening `F.Mask` over the radiating patches and microstrip feed lines with **ENIG** finish keeps the fabricated resonance close to the HFSS model.
4. **FR-4 vs. Rogers RO4350B Trade-Off Quantified:** Modeling both substrates shows why `1.6 mm` FR-4 offers wider impedance bandwidth and low prototype cost while `0.762 mm` RO4350B dramatically cuts dielectric loss ($\tan\delta = 0.0037$ vs. $0.02$) at the cost of a tighter `90 MHz` resonance that demands tighter etching/tuning tolerance.

---

## Verification Visuals (Ansys HFSS & PCB)

### Progressive HFSS $S_{11}$ Verification & Tolerance Studies

| Stage 1 — Single Patch (`5.82 GHz`, `-26.4 dB`) | Stage 2 — 2×1 Array (`5.81 GHz`, `-14.3 dB`) |
|---|---|
| ![Single Patch S11](measurements/stage1_single_patch_s11.png) | ![2x1 Array S11](measurements/stage2_2x1_array_s11.png) |

| Stage 4A — FR-4 $\varepsilon_r$ Tolerance (`4.2 / 4.4 / 4.6`) | Stage 4B — FR-4 vs. Rogers RO4350B Comparison |
|---|---|
| ![FR-4 Er Tolerance](measurements/stage4_fr4_er_tolerance.png) | ![FR-4 vs Rogers](measurements/stage4_fr4_vs_rogers_s11.png) |

### PCB Layout & Solid Ground Reference Plane

| Annotated 2-Layer Layout (`68 × 68 mm`) | 3D Bottom View (Unbroken Solid GND Plane) |
|---|---|
| ![PCB Layout Preview](pcb/pcb_layout_preview.png) | ![3D Bottom Render](pcb/fab_jlcpcb/Proje1A_3D_Bottom.png) |

---

## Repository Structure

```text
01a-5.8ghz-patch-array-hfss/
├── DESIGN_SPEC.md                          # Analytical dimensions, stack-up & 5-stage design plan
├── hfss/
│   ├── 01_single_patch_5p8ghz.aedt         # Stage 1: Single 100 Ω inset-fed patch (FR-4 1.6 mm)
│   ├── 02_array_2x1_5p8ghz.aedt            # Stage 2: 2×1 sub-array + symmetric T-junction
│   ├── 03_array_2x2_5p8ghz_v2.aedt         # Stage 3: Final 2×2 corporate-fed planar array (FR-4)
│   └── 04_array_2x2_ro4350b.aedt           # Stage 4: Rogers RO4350B (0.762 mm) comparison model
├── measurements/
│   ├── stage1_single_patch_sim.s1p         # HFSS Touchstone S1P exports (Stages 1–4)
│   ├── stage2_2x1_array_sim.s1p
│   ├── stage3_2x2_array_sim.s1p
│   ├── stage4_fr4_er4p{2,4,6}.s1p          # FR-4 εr tolerance sweep Touchstone files
│   ├── stage4_ro4350b_2x2_sim.s1p
│   └── *.png                               # S11 plots & tolerance/substrate comparisons
├── pcb/
│   ├── 5p8ghz_2x2_patch_array.kicad_pcb    # KiCad 9 2-layer 68×68 mm RF PCB
│   ├── 2x2_patch_array_{top_copper,board_outline}.dxf
│   └── fab_jlcpcb/                         # Production Gerbers, PTH/NPTH Drills, 3D Top/Bottom PNGs
└── scripts/                                # PyAEDT parametric HFSS sweep & plotting scripts
```

---

## Hardware Status & VNA Bench Validation Plan

> **Status: Design & HFSS Verification Complete — Scheduled for PCB Fabrication & VNA Testing**
>
> This antenna array is scheduled to be fabricated (`2-layer 1.6 mm FR-4`, **ENIG** finish, Gerbers in `pcb/fab_jlcpcb/gerbers/`), fitted with a `50 Ω` edge-launch SMA connector, and physically characterized on a lab Vector Network Analyzer (VNA):
> - **SOLT Calibration:** `4.5 – 7.0 GHz` full 1-port calibration at the SMA reference plane,
> - **Measured vs. Simulated $S_{11}$ Overlay:** Export `.s1p` from the VNA into `measurements/` and plot directly against the HFSS curves (including the $\varepsilon_r = 4.2\text{--}4.6$ tolerance envelope).
>
> Real VNA measurements and assembled board photos will be appended to this repository after fabrication and lab testing.

---

## AI-Assisted Engineering Workflow & Transparency

This project is also part of a **new, experimental test** exploring **minimal, targeted AI assistance** in RF hardware engineering using **Google Antigravity**, while keeping all electromagnetic architecture, impedance matching, substrate selection, and PCB layout decisions human-driven:

- **Manual Core Engineering:** Antenna topology, analytical microstrip/inset sizing, corporate feed architecture, substrate trade-off criteria, and KiCad PCB fabrication preparation were driven manually.
- **Minimal AI Scope:** AI assistance was deliberately kept minimal and used for **PyAEDT parametric sweep/plotting scripts** (`scripts/stage*.py`, `scripts/solve_and_inspect.py`) and structured pre-fabrication review checks—with every electromagnetic result solved deterministically by **Ansys HFSS**.
