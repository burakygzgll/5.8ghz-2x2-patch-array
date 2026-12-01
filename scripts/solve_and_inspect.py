"""
Acik olan HFSS tek patch projesini cozer, S11 ve kazanc metriklerini okur.
Istenirse --patch-l ve --inset-y0 parametreleriyle aninda ince ayar yapar.

Ornek kullanim:
    python scripts/solve_and_inspect.py
    python scripts/solve_and_inspect.py --patch-l 11.50mm --inset-y0 4.10mm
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


def analyze_s1p(s1p_path: Path, png_path: Path, title_suffix: str = "") -> None:
    """scikit-rf ile S11 dip frekansi, 5.8 GHz uyumu ve -10 dB bant genisligini hesaplar."""
    ntw = rf.Network(str(s1p_path))
    freqs_ghz = ntw.f / 1e9
    s11_db = ntw.s_db[:, 0, 0]

    min_idx = int(np.argmin(s11_db))
    f_res = float(freqs_ghz[min_idx])
    s11_min = float(s11_db[min_idx])

    idx_58 = int(np.argmin(np.abs(freqs_ghz - 5.80)))
    s11_58 = float(s11_db[idx_58])

    # -10 dB altinda kalan bolge (bant genisligi)
    below_10 = freqs_ghz[s11_db <= -10.0]
    if len(below_10) >= 2:
        f_low, f_high = float(below_10[0]), float(below_10[-1])
        bw_mhz = (f_high - f_low) * 1000.0
        bw_pct = (f_high - f_low) / f_res * 100.0
    else:
        f_low, f_high, bw_mhz, bw_pct = 0.0, 0.0, 0.0, 0.0

    print("\n================ S11 OZET ================")
    print(f"Rezonans Frekansi (f0) : {f_res:.4f} GHz")
    print(f"Minimum |S11| @ f0     : {s11_min:.2f} dB")
    print(f"|S11| @ 5.80 GHz       : {s11_58:.2f} dB")
    if bw_mhz > 0:
        print(f"-10 dB Bant Genisligi  : {f_low:.3f} - {f_high:.3f} GHz ({bw_mhz:.1f} MHz / %{bw_pct:.2f})")
    else:
        print("-10 dB Bant Genisligi  : Yok (S11 -10 dB altina inmedi)")
    print("==========================================\n")

    # Temiz S11 grafigi kaydet (portfoy / inceleme icin)
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    ax.plot(freqs_ghz, s11_db, lw=2.0, color="#1f4e79", label="HFSS Simülasyon ($S_{11}$)")
    ax.axhline(-10.0, color="#c0392b", ls="--", lw=1.1, label="-10 dB Eşiği")
    ax.axvline(5.80, color="#27ae60", ls=":", lw=1.2, label="Hedef $f_0 = 5.80$ GHz")
    ax.scatter([f_res], [s11_min], color="#d35400", zorder=5)
    ax.annotate(
        f"{f_res:.3f} GHz\n{s11_min:.1f} dB",
        xy=(f_res, s11_min),
        xytext=(f_res + 0.12, s11_min + 2.5),
        arrowprops=dict(arrowstyle="->", color="#d35400"),
        fontsize=9,
    )
    ax.set_xlabel("Frekans (GHz)")
    ax.set_ylabel("$S_{11}$ (dB)")
    ax.set_title(f"5.8 GHz Tek Patch (FR-4, 1.6 mm, 100 Ω Inset){title_suffix}")
    ax.set_xlim(4.5, 7.0)
    ax.set_ylim(min(-30.0, s11_min - 4.0), 0.0)
    ax.grid(True, alpha=0.35)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(png_path)
    plt.close(fig)
    print(f"[OK] Grafik kaydedildi: {png_path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=str, default="01_single_patch_5p8ghz.aedt", help="HFSS proje dosya adi")
    parser.add_argument("--design", type=str, default="Single_Patch_5p8GHz", help="HFSS design adi")
    parser.add_argument("--out-prefix", type=str, default="stage1_single_patch", help="Cikti .s1p/.png oneki")
    parser.add_argument("--patch-l", type=str, default=None, help="Yeni patch_L degeri (orn: 11.45mm)")
    parser.add_argument("--inset-y0", type=str, default=None, help="Yeni inset_y0 degeri (orn: 4.10mm)")
    parser.add_argument("--inset-g", type=str, default=None, help="Yeni inset_g degeri (orn: 0.6mm)")
    parser.add_argument("--qw-w70", type=str, default=None, help="Yeni qw_w70 degeri (orn: 2.00mm)")
    args = parser.parse_args()

    _refresh_ansys_env()
    project_path = HFSS_WORK_DIR / args.project

    hfss = Hfss(
        project=str(project_path),
        design=args.design,
        student_version=True,
        non_graphical=False,
        new_desktop=False,
        close_on_exit=False,
    )

    # Istenen parametre degisiklikleri varsa uygula
    if args.patch_l:
        hfss["patch_L"] = args.patch_l
        print(f"[TUNE] patch_L -> {args.patch_l}")
    if args.inset_y0:
        hfss["inset_y0"] = args.inset_y0
        print(f"[TUNE] inset_y0 -> {args.inset_y0}")
    if args.inset_g:
        hfss["inset_g"] = args.inset_g
        print(f"[TUNE] inset_g -> {args.inset_g}")
    if args.qw_w70:
        hfss["qw_w70"] = args.qw_w70
        print(f"[TUNE] qw_w70 -> {args.qw_w70}")

    cur_l = hfss["patch_L"]
    cur_y0 = hfss["inset_y0"]
    print(f"[..] Cozum basliyor (patch_L={cur_l}, inset_y0={cur_y0})...")

    ok = hfss.analyze_setup("Setup_5p8GHz")
    if not ok:
        print("[HATA] Cozum tamamlanamadi. HFSS Message Manager'a bak.")
        hfss.release_desktop(close_projects=False, close_desktop=False)
        return

    work_s1p = HFSS_WORK_DIR / f"{args.out_prefix}_sim.s1p"
    repo_s1p = MEAS_DIR / f"{args.out_prefix}_sim.s1p"
    hfss.export_touchstone(
        setup="Setup_5p8GHz",
        sweep="Sweep_4p5_to_7GHz",
        output_file=str(work_s1p),
    )
    shutil.copy2(work_s1p, repo_s1p)

    # Not: AEDT Student uzerinde gRPC Far Fields sorgusu zaman zaman takilabildigi icin
    # uzak alan paternlerini (Gain / E-H cut) HFSS arayuzundeki FF_3D raporundan okuyoruz.
    hfss.save_project()
    shutil.copy2(project_path, HFSS_DIR / project_path.name)
    hfss.release_desktop(close_projects=False, close_desktop=False)

    analyze_s1p(
        repo_s1p,
        MEAS_DIR / f"{args.out_prefix}_s11.png",
        title_suffix=f" | {args.design} | L={cur_l}, y0={cur_y0}",
    )


if __name__ == "__main__":
    main()
