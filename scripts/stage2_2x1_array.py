"""
Proje 1A - Asama 2: 5.8 GHz 2x1 Mikroserit Patch Dizisi + Simetrik T-Junction
=============================================================================
Amac:
    Asama 1'de dogrulanan 100 Ohm inset beslemeli tek patch elemanini (L=11.38mm,
    y0=3.10mm) dx=30mm (~0.58 lambda_0) aralikla 2x1 diziye cikarmak ve iki
    100 Ohm kolu simetrik T-junction'da birlestirip 50 Ohm ana hatta indirmek.

Beklenen Fizik:
    - 100 || 100 = 50 Ohm -> Ekstra lambda/4 donusturucu olmadan dogrudan 50 Ohm port.
    - Iki ozdes eleman es-fazli beslendigi icin ana lob tam dikeyde (theta=0 deg)
      ve kazanc tek patch'e gore ~2.5 - 3.0 dB artmis olmali.
    - Karsilikli kuplaj (mutual coupling) yuzunden rezonans frekansi tek patch'e
      gore 20-50 MHz kayabilir; gerekirse patch_L'yi cok hafif duzeltiriz.

Kullanim:
    # Sadece modeli acik HFSS penceresinde kurmak icin:
    python scripts/stage2_2x1_array.py

    # Modeli kurup hemen cozmek ve .s1p + S11 grafigi almak icin:
    python scripts/stage2_2x1_array.py --solve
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


def plot_s11(s1p_path: Path, png_path: Path) -> None:
    """2x1 dizi S11 ozetini yazdirir ve temiz grafik kaydeder."""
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

    print("\n============= 2x1 DIZI S11 OZET =============")
    print(f"Rezonans Frekansi (f0) : {f_res:.4f} GHz")
    print(f"Minimum |S11| @ f0     : {s11_min:.2f} dB")
    print(f"|S11| @ 5.80 GHz       : {s11_58:.2f} dB")
    print(f"Giris Empedansi @ f0   : {z_res.real:.1f} + j({z_res.imag:.1f}) Ohm (50 Ohm port)")
    if bw_mhz > 0:
        print(f"-10 dB Bant Genisligi  : {f_low:.3f} - {f_high:.3f} GHz ({bw_mhz:.1f} MHz / %{bw_pct:.2f})")
    print("=============================================\n")

    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    ax.plot(freqs_ghz, s11_db, lw=2.0, color="#1f4e79", label="2×1 Dizi HFSS ($S_{11}$, 50 Ω)")
    ax.axhline(-10.0, color="#c0392b", ls="--", lw=1.1, label="-10 dB Eşiği")
    ax.axvline(5.80, color="#27ae60", ls=":", lw=1.2, label="Hedef $f_0 = 5.80$ GHz")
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
    ax.set_title("5.8 GHz 2×1 Patch Dizisi + T-Junction (FR-4, 1.6 mm)")
    ax.set_xlim(4.5, 7.0)
    ax.set_ylim(min(-30.0, s11_min - 4.0), 0.0)
    ax.grid(True, alpha=0.35)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(png_path)
    plt.close(fig)
    print(f"[OK] Grafik kaydedildi: {png_path}")


def build_2x1_array(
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
        design="Array_2x1_5p8GHz",
        solution_type="Modal",
        student_version=student_version,
        non_graphical=False,
        new_desktop=False,
        close_on_exit=False,
    )

    # Asama 1'de kilitlenen tek patch boyutlari + 2x1 dizi parametreleri
    params = {
        "sub_h": "1.6mm",
        "sub_x": "70mm",         # 2x2'de de 70 mm genislik kullanacagiz, tutarli olsun
        "sub_y": "48mm",
        "patch_W": "15.73mm",
        "patch_L": "11.38mm",    # Asama 1'de 5.82 GHz / -26.4 dB veren deger
        "inset_y0": "3.10mm",    # Asama 1'de tam 100.0 Ohm veren inset derinligi
        "inset_g": "0.6mm",
        "dx": "30mm",            # ~0.58 lambda_0: grating lobe yok, beslemeye rahat yer var
        "y_patch": "8mm",        # Patch merkezlerinin Y konumu
        "y_tbar": "-8mm",        # Yatay 100 Ohm T-junction kolunun Y ekseni
        "feed_w100": "0.71mm",   # 100 Ohm mikroserit genisligi (h=1.6mm FR-4)
        "feed_w50": "3.08mm",    # 50 Ohm ana besleme hatti genisligi
        "air_pad": "15mm",
    }
    for name, val in params.items():
        hfss[name] = val

    mod = hfss.modeler
    mod.model_units = "mm"

    # 1) FR-4 taban
    mod.create_box(
        origin=["-sub_x/2", "-sub_y/2", "0mm"],
        sizes=["sub_x", "sub_y", "sub_h"],
        name="Substrate_FR4",
        material="FR4_epoxy",
    )

    # 2) Alt GND duzlemi (2D sheet + 35um bakir)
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

    # 3) Sol ve Sag patch elemanlari + inset yariklari + dikey 100 Ohm kollari
    # Not: 0.71 mm dar 100 Ohm hatlarda 90 deg kose kapasitansi ihmal edilebilir
    # (~0.02 pF); asil 50 Ohm / 70.7 Ohm donuslerde 45 deg pah (miter) kritik olacak.
    copper_parts: list[str] = []
    stub_len_expr = "(y_patch - patch_L/2 + inset_y0 + 0.2mm) - y_tbar"

    for side, x_expr in [("L", "-dx/2"), ("R", "dx/2")]:
        p = mod.create_rectangle(
            orientation="XY",
            origin=[f"{x_expr} - patch_W/2", "y_patch - patch_L/2", "sub_h"],
            sizes=["patch_W", "patch_L"],
            name=f"Patch_{side}",
        )
        n = mod.create_rectangle(
            orientation="XY",
            origin=[f"{x_expr} - (feed_w100/2 + inset_g)", "y_patch - patch_L/2", "sub_h"],
            sizes=["feed_w100 + 2*inset_g", "inset_y0"],
            name=f"Notch_{side}",
        )
        mod.subtract(blank_list=p.name, tool_list=n.name, keep_originals=False)

        stub = mod.create_rectangle(
            orientation="XY",
            origin=[f"{x_expr} - feed_w100/2", "y_tbar", "sub_h"],
            sizes=["feed_w100", stub_len_expr],
            name=f"Stub100_{side}",
        )
        copper_parts.extend([p.name, stub.name])

    # 4) Yatay 100 Ohm T-junction kolu (iki dikey kolu simetrik birlestirir)
    tbar = mod.create_rectangle(
        orientation="XY",
        origin=["-dx/2 - feed_w100/2", "y_tbar - feed_w100/2", "sub_h"],
        sizes=["dx + feed_w100", "feed_w100"],
        name="TBar_100Ohm",
    )
    copper_parts.append(tbar.name)

    # 5) Ana 50 Ohm besleme hatti (T-junction merkezinden kartin -Y kenarina)
    trunk50 = mod.create_rectangle(
        orientation="XY",
        origin=["-feed_w50/2", "-sub_y/2", "sub_h"],
        sizes=["feed_w50", "sub_y/2 + y_tbar + feed_w100/2"],
        name="Feed_50Ohm",
    )
    copper_parts.append(trunk50.name)

    # Tum ust bakiri tek nesnede birlestirip 35um bakir iletkenlik ata
    mod.unite(copper_parts)
    hfss.assign_finite_conductivity(
        assignment=copper_parts[0],
        material="copper",
        use_thickness=True,
        thickness="35um",
        name="Cond_Array_2x1",
    )

    # 6) 50 Ohm Lumped Port (XZ duzleminde sizes = [dZ, dX]!)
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

    # 7) Airbox + Radiation
    airbox = mod.create_box(
        origin=["-sub_x/2 - air_pad", "-sub_y/2 - air_pad", "-air_pad"],
        sizes=["sub_x + 2*air_pad", "sub_y + 2*air_pad", "sub_h + 2*air_pad"],
        name="Airbox",
        material="vacuum",
    )
    airbox.display_wireframe = True
    hfss.assign_radiation_boundary_to_objects(airbox.name, name="Rad_Boundary")

    # 8) Cozum kurulumu + tarama + uzak alan kuresi
    setup = hfss.create_setup(name="Setup_5p8GHz")
    setup.props["Frequency"] = "5.8GHz"
    setup.props["MaximumPasses"] = 18
    setup.props["MaxDeltaS"] = 0.02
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
        plot_name="S11_2x1_Return_Loss",
    )

    hfss.save_project()
    shutil.copy2(project_path, HFSS_DIR / project_path.name)
    print(f"[OK] 2x1 Dizi modeli kaydedildi: {project_path}")

    if run_solve:
        print("[..] 2x1 Dizi cozumu baslatiliyor (Setup_5p8GHz)...")
        ok = hfss.analyze_setup("Setup_5p8GHz")
        if ok:
            work_s1p = HFSS_WORK_DIR / "stage2_2x1_array_sim.s1p"
            repo_s1p = MEAS_DIR / "stage2_2x1_array_sim.s1p"
            hfss.export_touchstone(
                setup="Setup_5p8GHz",
                sweep="Sweep_4p5_to_7GHz",
                output_file=str(work_s1p),
            )
            shutil.copy2(work_s1p, repo_s1p)
            hfss.save_project()
            shutil.copy2(project_path, HFSS_DIR / project_path.name)
            hfss.release_desktop(close_projects=False, close_desktop=False)
            plot_s11(repo_s1p, MEAS_DIR / "stage2_2x1_array_s11.png")
            return
        print("[HATA] Cozum basarisiz oldu, HFSS Message Manager'a bak.")

    hfss.release_desktop(close_projects=False, close_desktop=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--solve", action="store_true", help="Modeli kurduktan sonra hemen coz.")
    parser.add_argument("--commercial", action="store_true", help="Ticari HFSS lisansi kullan.")
    args = parser.parse_args()

    out_aedt = HFSS_WORK_DIR / "02_array_2x1_5p8ghz.aedt"
    build_2x1_array(out_aedt, run_solve=args.solve, student_version=not args.commercial)
