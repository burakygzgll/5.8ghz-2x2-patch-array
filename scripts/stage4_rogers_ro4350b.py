"""
Proje 1A - Asama 4.2: Rogers RO4350B (0.762 mm) 2x2 Patch Dizisi Karsilastirmasi
================================================================================
Amac:
    Standart FR-4 (1.6 mm, er=4.4, tand=0.02) ile yuksek frekansli RF laminati
    Rogers RO4350B (0.762 mm / 30 mil, er=3.48, tand=0.0037) arasindaki kazanc,
    radyasyon verimliligi ve bant genisligi farkini ayni 2x2 dizi mimarisinde
    (dx=32mm, dy=30mm) birebir karsilastirmak (Maliyet vs. Performans Analizi).

Kullanim:
    python scripts/stage4_rogers_ro4350b.py --solve
"""

from __future__ import annotations

import argparse
import os
import shutil
import winreg
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import skrf as rf
from ansys.aedt.core import Hfss

PROJECT_ROOT = Path(__file__).resolve().parent.parent
HFSS_DIR = PROJECT_ROOT / "hfss"
MEAS_DIR = PROJECT_ROOT / "measurements"
HFSS_WORK_DIR = Path.home() / "hfss_work" / "01a_patch_array"


def _refresh_ansys_env() -> None:
    if any(k.startswith("ANSYSEM") for k in os.environ):
        return
    try:
        key_path = r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as key:
            idx = 0
            while True:
                try:
                    name, val, _ = winreg.EnumValue(key, idx)
                    if name.startswith("ANSYS") and name not in os.environ:
                        os.environ[name] = str(val)
                    idx += 1
                except OSError:
                    break
    except OSError:
        pass


def plot_fr4_vs_rogers(rogers_s1p: Path, fr4_s1p: Path, out_png: Path) -> None:
    """FR-4 (er=4.4) ve Rogers RO4350B S11 egrilerini ayni grafikte kiyaslar."""
    n_rog = rf.Network(str(rogers_s1p))
    f_r, s_r = n_rog.f / 1e9, n_rog.s_db[:, 0, 0]
    i_r = int(np.argmin(s_r))
    i58_r = int(np.argmin(np.abs(f_r - 5.80)))
    b_r = f_r[s_r <= -10.0]
    bw_r = (float(b_r[-1]) - float(b_r[0])) * 1000.0 if len(b_r) >= 2 else 0.0

    print("\n========= ROGERS RO4350B 2x2 S11 OZET =========")
    print(f"Rezonans Frekansi (f0) : {f_r[i_r]:.4f} GHz")
    print(f"Minimum |S11| @ f0     : {s_r[i_r]:.2f} dB")
    print(f"|S11| @ 5.80 GHz       : {s_r[i58_r]:.2f} dB")
    print(f"-10 dB Bant Genisligi  : {bw_r:.1f} MHz")
    print("===============================================\n")

    fig, ax = plt.subplots(figsize=(8.5, 4.8), dpi=160)
    if fr4_s1p.exists():
        n_fr4 = rf.Network(str(fr4_s1p))
        ax.plot(
            n_fr4.f / 1e9,
            n_fr4.s_db[:, 0, 0],
            lw=1.9,
            ls="--",
            color="#c0392b",
            label="FR-4 (1.6 mm, $\\varepsilon_r=4.4, \\tan\\delta=0.02$)",
        )
    ax.plot(
        f_r,
        s_r,
        lw=2.1,
        color="#1f4e79",
        label="Rogers RO4350B (0.762 mm, $\\varepsilon_r=3.48, \\tan\\delta=0.0037$)",
    )
    ax.axhline(-10.0, color="#555555", ls=":", lw=1.1, label="-10 dB Eşiği")
    ax.axvspan(5.725, 5.875, color="#27ae60", alpha=0.10, label="5.8 GHz ISM Bandı")
    ax.axvline(5.80, color="#27ae60", ls="--", lw=1.0, alpha=0.7)

    ax.set_xlabel("Frekans (GHz)")
    ax.set_ylabel("$S_{11}$ (dB)")
    ax.set_title("5.8 GHz 2×2 Patch Dizisi — FR-4 vs. Rogers RO4350B ($S_{11}$ Karşılaştırması)")
    ax.set_xlim(4.8, 6.8)
    ax.set_ylim(-30.0, 0.0)
    ax.grid(True, alpha=0.35)
    ax.legend(loc="lower left", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(out_png)
    plt.close(fig)
    print(f"[OK] FR-4 vs Rogers grafigi kaydedildi: {out_png}")


def build_rogers_2x2(
    project_path: Path,
    run_solve: bool = False,
    student_version: bool = True,
) -> None:
    _refresh_ansys_env()
    HFSS_DIR.mkdir(parents=True, exist_ok=True)
    MEAS_DIR.mkdir(parents=True, exist_ok=True)
    HFSS_WORK_DIR.mkdir(parents=True, exist_ok=True)

    hfss = Hfss(
        project=str(project_path),
        design="Array_2x2_RO4350B",
        solution_type="Modal",
        student_version=student_version,
        non_graphical=False,
        new_desktop=False,
        close_on_exit=False,
    )

    # Rogers RO4350B datasheet degerleri (10 GHz tasarim degeri er=3.66, 5.8 GHz ~3.48)
    mat_name = "Rogers_RO4350B_5p8GHz"
    if mat_name not in hfss.materials.material_keys:
        mat = hfss.materials.add_material(mat_name)
        mat.permittivity = 3.48
        mat.dielectric_loss_tangent = 0.0037

    params = {
        "sub_h": "0.762mm",      # Standart 30 mil Rogers RO4350B
        "sub_x": "68mm",         # FR-4 ile birebir ayni kart ayak izi
        "sub_y": "68mm",
        "patch_W": "17.27mm",    # er=3.48 icin 5.8 GHz patch genisligi
        "patch_L": "13.00mm",    # 2x2 kuplaj payiyla baslangic uzunlugu
        "inset_y0": "2.60mm",
        "inset_g": "0.45mm",
        "dx": "32mm",            # FR-4 ile birebir ayni eleman araligi (0.62 x 0.58 lambda_0)
        "dy": "30mm",
        "feed_w50": "1.69mm",    # 50 Ohm @ 0.762mm RO4350B
        "qw_w70": "0.90mm",      # 70.7 Ohm lambda_g/4
        "qw_len": "7.85mm",      # lambda_g/4 @ 5.8 GHz, RO4350B
        "feed_w100": "0.43mm",   # 100 Ohm @ 0.762mm RO4350B
        "x_trunk": "1.8mm",
        "x_col": "4.6mm",
        "y_main_t": "-28.0mm",
        "y_col_t": "-9.0mm",
        "y_arm_top": "6.0mm",
        "y_arm_bot": "-24.0mm",
        "air_pad": "13mm",
        "air_pad_bot": "3mm",
    }
    for name, val in params.items():
        hfss[name] = val

    mod = hfss.modeler
    mod.model_units = "mm"

    mod.create_box(
        origin=["-sub_x/2", "-sub_y/2", "0mm"],
        sizes=["sub_x", "sub_y", "sub_h"],
        name="Substrate_RO4350B",
        material=mat_name,
    )

    gnd = mod.create_rectangle(
        orientation="XY",
        origin=["-sub_x/2", "-sub_y/2", "0mm"],
        sizes=["sub_x", "sub_y"],
        name="GND_Plane",
    )
    hfss.assign_finite_conductivity(
        assignment=gnd.name,
        material="copper",
        use_thickness=True,
        thickness="35um",
        name="Cond_GND",
    )

    copper_parts: list[str] = []
    patch_coords = [
        ("TL", "-dx/2", "dy/2", "y_arm_top"),
        ("TR", "dx/2", "dy/2", "y_arm_top"),
        ("BL", "-dx/2", "-dy/2", "y_arm_bot"),
        ("BR", "dx/2", "-dy/2", "y_arm_bot"),
    ]
    for tag, cx, cy, y_arm in patch_coords:
        p = mod.create_rectangle(
            orientation="XY",
            origin=[f"{cx} - patch_W/2", f"{cy} - patch_L/2", "sub_h"],
            sizes=["patch_W", "patch_L"],
            name=f"Patch_{tag}",
        )
        n = mod.create_rectangle(
            orientation="XY",
            origin=[f"{cx} - (feed_w100/2 + inset_g)", f"{cy} - patch_L/2", "sub_h"],
            sizes=["feed_w100 + 2*inset_g", "inset_y0"],
            name=f"Notch_{tag}",
        )
        mod.subtract(blank_list=p.name, tool_list=n.name, keep_originals=False)

        stub = mod.create_rectangle(
            orientation="XY",
            origin=[f"{cx} - feed_w100/2", f"{y_arm} - feed_w100/2", "sub_h"],
            sizes=["feed_w100", f"({cy} - patch_L/2 + inset_y0 + 0.2mm) - ({y_arm} - feed_w100/2)"],
            name=f"Stub_{tag}",
        )
        copper_parts.extend([p.name, stub.name])

    for side, sgn in [("L", "-"), ("R", "")]:
        col_vert = mod.create_rectangle(
            orientation="XY",
            origin=[f"{sgn}x_col - feed_w100/2", "y_arm_bot - feed_w100/2", "sub_h"],
            sizes=["feed_w100", "(y_arm_top - y_arm_bot) + feed_w100"],
            name=f"Col100_Vert_{side}",
        )
        copper_parts.append(col_vert.name)

        for row_tag, y_arm in [("Top", "y_arm_top"), ("Bot", "y_arm_bot")]:
            x0 = "-dx/2 - feed_w100/2" if side == "L" else "x_col - feed_w100/2"
            arm_h = mod.create_rectangle(
                orientation="XY",
                origin=[x0, f"{y_arm} - feed_w100/2", "sub_h"],
                sizes=["(dx/2 - x_col) + feed_w100", "feed_w100"],
                name=f"Arm100_{row_tag}_{side}",
            )
            copper_parts.append(arm_h.name)

        bx0 = "-x_col - feed_w100/2" if side == "L" else "x_trunk - qw_w70/2"
        bw = "(x_col - x_trunk) + feed_w100/2 + qw_w70/2"
        bridge50 = mod.create_rectangle(
            orientation="XY",
            origin=[bx0, "y_col_t - feed_w50/2", "sub_h"],
            sizes=[bw, "feed_w50"],
            name=f"Bridge50_{side}",
        )
        copper_parts.append(bridge50.name)

        qw = mod.create_rectangle(
            orientation="XY",
            origin=[f"{sgn}x_trunk - qw_w70/2", "y_col_t - qw_len", "sub_h"],
            sizes=["qw_w70", "qw_len + feed_w50/2"],
            name=f"QW70_{side}",
        )
        copper_parts.append(qw.name)

        trunk100 = mod.create_rectangle(
            orientation="XY",
            origin=[f"{sgn}x_trunk - feed_w100/2", "y_main_t - feed_w100/2", "sub_h"],
            sizes=["feed_w100", "(y_col_t - qw_len) - (y_main_t - feed_w100/2) + 0.1mm"],
            name=f"Trunk100_{side}",
        )
        copper_parts.append(trunk100.name)

    main_tbar = mod.create_rectangle(
        orientation="XY",
        origin=["-x_trunk - feed_w100/2", "y_main_t - feed_w100/2", "sub_h"],
        sizes=["2*x_trunk + feed_w100", "feed_w100"],
        name="Main_TBar_100Ohm",
    )
    main_feed50 = mod.create_rectangle(
        orientation="XY",
        origin=["-feed_w50/2", "-sub_y/2", "sub_h"],
        sizes=["feed_w50", "sub_y/2 + y_main_t + feed_w100/2"],
        name="Main_Feed_50Ohm",
    )
    copper_parts.extend([main_tbar.name, main_feed50.name])

    mod.unite(copper_parts)
    hfss.assign_finite_conductivity(
        assignment=copper_parts[0],
        material="copper",
        use_thickness=True,
        thickness="35um",
        name="Cond_Array_2x2",
    )

    port_sheet = mod.create_rectangle(
        orientation="XZ",
        origin=["-feed_w50/2", "-sub_y/2", "0mm"],
        sizes=["sub_h", "feed_w50"],
        name="Port_50Ohm_Sheet",
    )
    hfss.lumped_port(
        assignment=port_sheet.name,
        integration_line=hfss.axis_directions.ZPos,
        impedance=50,
        name="Port_50Ohm",
        renormalize=True,
    )

    airbox = mod.create_box(
        origin=["-sub_x/2 - air_pad", "-sub_y/2 - air_pad", "-air_pad_bot"],
        sizes=["sub_x + 2*air_pad", "sub_y + 2*air_pad", "sub_h + air_pad + air_pad_bot"],
        name="Airbox",
        material="vacuum",
    )
    airbox.display_wireframe = True
    hfss.assign_radiation_boundary_to_objects(airbox.name, name="Rad_Boundary")

    setup = hfss.create_setup(name="Setup_5p8GHz")
    setup.props["Frequency"] = "5.8GHz"
    setup.props["MaximumPasses"] = 12
    setup.props["MaxDeltaS"] = 0.03
    setup.props["PercentRefinement"] = 20
    setup.update()

    setup.add_sweep(
        name="Sweep_4p5_to_7GHz",
        sweep_type="Interpolating",
        RangeStart="4.5GHz",
        RangeEnd="7.0GHz",
        RangeCount=251,
        SaveFields=False,
    )

    hfss.insert_infinite_sphere(
        phi_start=0,
        phi_stop=360,
        phi_step=10,
        theta_start=0,
        theta_stop=180,
        theta_step=5,
        name="FF_3D",
    )

    hfss.post.create_report(
        expressions="dB(S(Port_50Ohm,Port_50Ohm))",
        setup_sweep_name="Setup_5p8GHz : Sweep_4p5_to_7GHz",
        plot_name="S11_RO4350B_Return_Loss",
    )

    hfss.save_project()
    shutil.copy2(project_path, HFSS_DIR / project_path.name)
    print(f"[OK] Rogers RO4350B 2x2 modeli kaydedildi: {project_path}")

    if run_solve:
        print("[..] Rogers RO4350B 2x2 cozumu baslatiliyor...")
        ok = hfss.analyze_setup("Setup_5p8GHz")
        if ok:
            work_s1p = HFSS_WORK_DIR / "stage4_ro4350b_2x2_sim.s1p"
            repo_s1p = MEAS_DIR / "stage4_ro4350b_2x2_sim.s1p"
            hfss.export_touchstone(
                setup="Setup_5p8GHz",
                sweep="Sweep_4p5_to_7GHz",
                output_file=str(work_s1p),
            )
            shutil.copy2(work_s1p, repo_s1p)
            hfss.save_project()
            shutil.copy2(project_path, HFSS_DIR / project_path.name)
            hfss.release_desktop(close_projects=False, close_desktop=False)
            plot_fr4_vs_rogers(
                repo_s1p,
                MEAS_DIR / "stage4_fr4_er4p4.s1p",
                MEAS_DIR / "stage4_fr4_vs_rogers_s11.png",
            )
            return
        print("[HATA] Rogers cozumu basarisiz oldu, HFSS Message Manager'a bak.")

    hfss.release_desktop(close_projects=False, close_desktop=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--solve", action="store_true", help="Modeli kurduktan sonra hemen coz.")
    args = parser.parse_args()

    out_aedt = HFSS_WORK_DIR / "04_array_2x2_ro4350b.aedt"
    build_rogers_2x2(out_aedt, run_solve=args.solve)
