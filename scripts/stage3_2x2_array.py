"""
Proje 1A - Asama 3: 5.8 GHz 2x2 Kurumsal Beslemeli Mikroserit Patch Dizisi
==========================================================================
Mimari (Sifir Caprazlama, Tam Es-Fazli, Tek Katmanli Duzlemsel H-Agaci):
    - 4 ozdes patch ayni +Y yonune bakar (180 deg ters donus yok, dolayisiyla
      ekstra lambda_g/2 faz gecikme hattina gerek kalmaz).
    - Empedans zinciri (SMA'dan patch'e):
        50 Ohm SMA girisi (0, -37mm)
          -> Ana T-junction (0, -28mm): 100 || 100 = 50 Ohm
          -> Sol/Sag 100 Ohm govde (x = +-2.2mm)
          -> 70.7 Ohm lambda_g/4 empedans donusturucu (100 Ohm -> 50 Ohm)
          -> Kisa 50 Ohm kopru (x = +-2.2mm -> +-5.4mm, y = -9.0mm)
          -> Kolon T-junction (+-5.4mm, -9.0mm): 100 || 100 = 50 Ohm
          -> Ust ve Alt 100 Ohm kollar (birebir esit yol uzunlugu: 28.98 mm)
          -> 4 adet 100 Ohm inset beslemeli 5.8 GHz patch.

Neden dx=32mm, dy=30mm?
    5.8 GHz'de lambda_0 = 51.69 mm -> 0.62*lambda_0 x 0.58*lambda_0.
    Grating lobe olusturmaz, orta dikey koridorda (16.27 mm) 70.7 Ohm + 100 Ohm
    besleme hatlari arasinda en az 2 mm temiz hava boslugu birakir.

Kullanim:
    # Sadece modeli acik HFSS penceresinde kurmak icin:
    python scripts/stage3_2x2_array.py

    # Modeli kurup hemen cozmek ve .s1p + S11 grafigi almak icin:
    python scripts/stage3_2x2_array.py --solve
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


def plot_s11(s1p_path: Path, png_path: Path, subtitle: str = "") -> None:
    """2x2 dizi S11 ozetini yazdirir ve temiz grafik kaydeder."""
    ntw = rf.Network(str(s1p_path))
    freqs_ghz = ntw.f / 1e9
    s11_db = ntw.s_db[:, 0, 0]

    min_idx = int(np.argmin(s11_db))
    f_res = float(freqs_ghz[min_idx])
    s11_min = float(s11_db[min_idx])

    idx_58 = int(np.argmin(np.abs(freqs_ghz - 5.80)))
    s11_58 = float(s11_db[idx_58])
    z_res = ntw.z[min_idx, 0, 0]

    below_10 = freqs_ghz[s11_db <= -10.0]
    if len(below_10) >= 2:
        f_low, f_high = float(below_10[0]), float(below_10[-1])
        bw_mhz = (f_high - f_low) * 1000.0
        bw_pct = (f_high - f_low) / f_res * 100.0
    else:
        f_low, f_high, bw_mhz, bw_pct = 0.0, 0.0, 0.0, 0.0

    print("\n============= 2x2 DIZI S11 OZET =============")
    print(f"Rezonans Frekansi (f0) : {f_res:.4f} GHz")
    print(f"Minimum |S11| @ f0     : {s11_min:.2f} dB")
    print(f"|S11| @ 5.80 GHz       : {s11_58:.2f} dB")
    print(f"Giris Empedansi @ f0   : {z_res.real:.1f} + j({z_res.imag:.1f}) Ohm (50 Ohm port)")
    if bw_mhz > 0:
        print(f"-10 dB Bant Genisligi  : {f_low:.3f} - {f_high:.3f} GHz ({bw_mhz:.1f} MHz / %{bw_pct:.2f})")
    print("=============================================\n")

    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    ax.plot(freqs_ghz, s11_db, lw=2.0, color="#1f4e79", label="2×2 Kurumsal Dizi HFSS ($S_{11}$, 50 Ω)")
    ax.axhline(-10.0, color="#c0392b", ls="--", lw=1.1, label="-10 dB Eşiği")
    ax.axvline(5.80, color="#27ae60", ls=":", lw=1.2, label="Hedef $f_0 = 5.80$ GHz")
    ax.axvspan(5.725, 5.875, color="#27ae60", alpha=0.08, label="5.8 GHz ISM Bandı")
    ax.scatter([f_res], [s11_min], color="#d35400", zorder=5)
    ax.annotate(
        f"{f_res:.3f} GHz\n{s11_min:.1f} dB",
        xy=(f_res, s11_min),
        xytext=(f_res + 0.12, s11_min + 3.0),
        arrowprops=dict(arrowstyle="->", color="#d35400"),
        fontsize=9,
    )
    ax.set_xlabel("Frekans (GHz)")
    ax.set_ylabel("$S_{11}$ (dB)")
    ax.set_title(f"5.8 GHz 2×2 Patch Anten Dizisi (FR-4, 1.6 mm){subtitle}")
    ax.set_xlim(4.5, 7.0)
    ax.set_ylim(min(-30.0, s11_min - 4.0), 0.0)
    ax.grid(True, alpha=0.35)
    ax.legend(loc="lower right", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(png_path)
    plt.close(fig)
    print(f"[OK] Grafik kaydedildi: {png_path}")


def build_2x2_array(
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
        design="Array_2x2_5p8GHz",
        solution_type="Modal",
        student_version=student_version,
        non_graphical=False,
        new_desktop=False,
        close_on_exit=False,
    )

    # Tum boyutlar HFSS degiskeni: son ince ayar icin patch_L, inset_y0 ve qw_w70
    # uzerinden hizlica optimizasyon yapabiliriz.
    params = {
        "sub_h": "1.6mm",
        "sub_x": "68mm",         # Kenarlarda >= 10 mm toprak payi (Student mesh limiti icin kompakt)
        "sub_y": "68mm",
        "patch_W": "15.73mm",
        "patch_L": "11.24mm",    # Asama 2'de tam 5.81 GHz veren deger
        "inset_y0": "2.00mm",    # Asama 2 baslangici (gerekirse 2x2'de ince ayar)
        "inset_g": "0.6mm",
        "dx": "32mm",            # 0.62 lambda_0 -> orta koridor 16.27 mm genis
        "dy": "30mm",            # 0.58 lambda_0
        "feed_w50": "3.08mm",    # 50 Ohm
        "qw_w70": "1.61mm",      # 70.7 Ohm lambda_g/4 donusturucu genisligi
        "qw_len": "7.26mm",      # 70.7 Ohm lambda_g/4 uzunlugu
        "feed_w100": "0.71mm",   # 100 Ohm
        "x_trunk": "2.2mm",      # Sol/Sag 70.7+100 Ohm ana govde X ofseti
        "x_col": "5.4mm",        # Sol/Sag dikey 100 Ohm kolon ayirici X ofseti
        "y_main_t": "-27.5mm",   # Ana 50 -> 100||100 T-junction Y konumu
        "y_col_t": "-9.0mm",     # Kolon T-junction Y konumu (tam orta: (+6 - 24)/2 = -9mm)
        "y_arm_top": "6.0mm",    # Ust sira yatay 100 Ohm kol Y konumu
        "y_arm_bot": "-24.0mm",  # Alt sira yatay 100 Ohm kol Y konumu
        "air_pad": "13mm",       # >= lambda_0/4 (12.9 mm) ust/yan radyasyon marji
        "air_pad_bot": "3mm",    # Tam bakir GND altinda alan yok; 15mm -> 3mm ~18k tetrahedra tasarrufu saglar
    }
    for name, val in params.items():
        hfss[name] = val

    mod = hfss.modeler
    mod.model_units = "mm"

    # 1) FR-4 taban + Alt GND duzlemi
    mod.create_box(
        origin=["-sub_x/2", "-sub_y/2", "0mm"],
        sizes=["sub_x", "sub_y", "sub_h"],
        name="Substrate_FR4",
        material="FR4_epoxy",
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

    # 2) 4 adet ozdes patch + inset yariklari (hepsi +Y yonunde, -Y'den beslemeli)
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

        # Her patch'in inset'inden kendi yatay 100 Ohm koluna inen kisa dikey saplama
        stub = mod.create_rectangle(
            orientation="XY",
            origin=[f"{cx} - feed_w100/2", f"{y_arm} - feed_w100/2", "sub_h"],
            sizes=["feed_w100", f"({cy} - patch_L/2 + inset_y0 + 0.2mm) - ({y_arm} - feed_w100/2)"],
            name=f"Stub_{tag}",
        )
        copper_parts.extend([p.name, stub.name])

    # 3) Sol (sign=-1) ve Sag (sign=+1) simetrik kolon besleme aglari
    for side, sgn in [("L", "-"), ("R", "")]:
        # Dikey 100 Ohm kolon hatti (y_arm_bot -> y_arm_top, x = +-x_col)
        col_vert = mod.create_rectangle(
            orientation="XY",
            origin=[f"{sgn}x_col - feed_w100/2", "y_arm_bot - feed_w100/2", "sub_h"],
            sizes=["feed_w100", "(y_arm_top - y_arm_bot) + feed_w100"],
            name=f"Col100_Vert_{side}",
        )
        copper_parts.append(col_vert.name)

        # Ust ve Alt yatay 100 Ohm kollar (+-x_col -> +-dx/2)
        for row_tag, y_arm in [("Top", "y_arm_top"), ("Bot", "y_arm_bot")]:
            if side == "L":
                x0 = "-dx/2 - feed_w100/2"
            else:
                x0 = "x_col - feed_w100/2"
            arm_h = mod.create_rectangle(
                orientation="XY",
                origin=[x0, f"{y_arm} - feed_w100/2", "sub_h"],
                sizes=["(dx/2 - x_col) + feed_w100", "feed_w100"],
                name=f"Arm100_{row_tag}_{side}",
            )
            copper_parts.append(arm_h.name)

        # Kisa 50 Ohm yatay kopru (x = +-x_trunk <-> +-x_col, y = y_col_t)
        if side == "L":
            bx0 = "-x_col - feed_w100/2"
            bw = "(x_col - x_trunk) + feed_w100/2 + qw_w70/2"
        else:
            bx0 = "x_trunk - qw_w70/2"
            bw = "(x_col - x_trunk) + feed_w100/2 + qw_w70/2"
        bridge50 = mod.create_rectangle(
            orientation="XY",
            origin=[bx0, "y_col_t - feed_w50/2", "sub_h"],
            sizes=[bw, "feed_w50"],
            name=f"Bridge50_{side}",
        )
        copper_parts.append(bridge50.name)

        # 70.7 Ohm lambda_g/4 empedans donusturucu (y_col_t'den asagi qw_len boyunca)
        qw = mod.create_rectangle(
            orientation="XY",
            origin=[f"{sgn}x_trunk - qw_w70/2", "y_col_t - qw_len", "sub_h"],
            sizes=["qw_w70", "qw_len + feed_w50/2"],
            name=f"QW70_{side}",
        )
        copper_parts.append(qw.name)

        # 100 Ohm dikey govde (y_main_t -> y_col_t - qw_len)
        trunk100 = mod.create_rectangle(
            orientation="XY",
            origin=[f"{sgn}x_trunk - feed_w100/2", "y_main_t - feed_w100/2", "sub_h"],
            sizes=["feed_w100", "(y_col_t - qw_len) - (y_main_t - feed_w100/2) + 0.1mm"],
            name=f"Trunk100_{side}",
        )
        copper_parts.append(trunk100.name)

    # 4) Ana T-junction (100 || 100 = 50 Ohm, y = y_main_t) + 50 Ohm SMA besleme hatti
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

    # Tum ust bakiri tek nesnede birlestir + 35um bakir iletkenlik siniri
    mod.unite(copper_parts)
    hfss.assign_finite_conductivity(
        assignment=copper_parts[0],
        material="copper",
        use_thickness=True,
        thickness="35um",
        name="Cond_Array_2x2",
    )

    # 5) 50 Ohm Lumped Port (kartin -Y kenari, XZ duzleminde sizes=[dZ, dX])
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

    # 6) Airbox + Radiation siniri (GND altinda 3 mm kompakt bosluk -> Student mesh dostu)
    airbox = mod.create_box(
        origin=["-sub_x/2 - air_pad", "-sub_y/2 - air_pad", "-air_pad_bot"],
        sizes=["sub_x + 2*air_pad", "sub_y + 2*air_pad", "sub_h + air_pad + air_pad_bot"],
        name="Airbox",
        material="vacuum",
    )
    airbox.display_wireframe = True
    hfss.assign_radiation_boundary_to_objects(airbox.name, name="Rad_Boundary")

    # 7) Cozum kurulumu (AEDT Student ~64k tetrahedra limitine sigacak sekilde ayarli)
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
        plot_name="S11_2x2_Return_Loss",
    )

    hfss.save_project()
    shutil.copy2(project_path, HFSS_DIR / project_path.name)
    print(f"[OK] 2x2 Dizi modeli kaydedildi: {project_path}")

    if run_solve:
        print("[..] 2x2 Dizi cozumu baslatiliyor (Setup_5p8GHz)...")
        ok = hfss.analyze_setup("Setup_5p8GHz")
        if ok:
            work_s1p = HFSS_WORK_DIR / "stage3_2x2_array_sim.s1p"
            repo_s1p = MEAS_DIR / "stage3_2x2_array_sim.s1p"
            hfss.export_touchstone(
                setup="Setup_5p8GHz",
                sweep="Sweep_4p5_to_7GHz",
                output_file=str(work_s1p),
            )
            shutil.copy2(work_s1p, repo_s1p)
            hfss.save_project()
            shutil.copy2(project_path, HFSS_DIR / project_path.name)
            hfss.release_desktop(close_projects=False, close_desktop=False)
            plot_s11(repo_s1p, MEAS_DIR / "stage3_2x2_array_s11.png")
            return
        print("[HATA] Cozum basarisiz oldu, HFSS Message Manager'a bak.")

    hfss.release_desktop(close_projects=False, close_desktop=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--solve", action="store_true", help="Modeli kurduktan sonra hemen coz.")
    parser.add_argument("--commercial", action="store_true", help="Ticari HFSS lisansi kullan.")
    args = parser.parse_args()

    out_aedt = HFSS_WORK_DIR / "03_array_2x2_5p8ghz_v2.aedt"
    build_2x2_array(out_aedt, run_solve=args.solve, student_version=not args.commercial)
