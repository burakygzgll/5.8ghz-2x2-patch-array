"""
Proje 1A - Asama 4.1: FR-4 Uretim Toleransi Analizi (er = 4.2, 4.4, 4.6)
========================================================================
Neden bu analiz onemli?
    Ucuz standart FR-4 laminatlarda dielektrik sabiti (er) uretim partisine ve
    5.8 GHz gibi yuksek frekanslara bagli olarak +-0.2 oynayabilir.
    Bu script ayni 2x2 bakir geometrisinde er=4.2, 4.4 ve 4.6 icin tam dalga
    HFSS cozumu alir ve rezonans kaymasini tek grafikte karsilastirir.

    Not: En temiz 5.8 GHz uyumu veren kilitli geometriyi (L=10.75mm, y0=2.00mm,
    qw_w70=1.61mm) kullaniyoruz.
"""

from __future__ import annotations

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

ER_LIST = [4.2, 4.4, 4.6]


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


def plot_tolerance(s1p_map: dict[float, Path], out_png: Path) -> None:
    colors = {4.2: "#2980b9", 4.4: "#1e8449", 4.6: "#c0392b"}
    styles = {4.2: "--", 4.4: "-", 4.6: "-."}

    fig, ax = plt.subplots(figsize=(8.5, 4.8), dpi=160)
    print("\n=========== FR-4 er TOLERANS OZETI ===========")
    for er, s1p in s1p_map.items():
        ntw = rf.Network(str(s1p))
        f = ntw.f / 1e9
        s11 = ntw.s_db[:, 0, 0]

        # 5.0 - 6.2 GHz arasindaki ana patch cukurunu bul
        mask = (f >= 5.0) & (f <= 6.2)
        f_sub, s_sub = f[mask], s11[mask]
        min_i = int(np.argmin(s_sub))
        f_dip, s_dip = float(f_sub[min_i]), float(s_sub[min_i])

        i58 = int(np.argmin(np.abs(f - 5.80)))
        s58 = float(s11[i58])
        print(f"er = {er:.1f} | Ana Cukur: {f_dip:.3f} GHz ({s_dip:.2f} dB) | S11@5.80GHz: {s58:.2f} dB")

        ax.plot(
            f,
            s11,
            lw=2.1 if er == 4.4 else 1.7,
            ls=styles[er],
            color=colors[er],
            label=f"FR-4 ($\\varepsilon_r = {er:.1f}$) — $S_{{11}}$@5.8GHz = {s58:.1f} dB",
        )
    print("==============================================\n")

    ax.axhline(-10.0, color="#555555", ls=":", lw=1.1, label="-10 dB Eşiği")
    ax.axvspan(5.725, 5.875, color="#27ae60", alpha=0.10, label="5.8 GHz ISM Bandı")
    ax.axvline(5.80, color="#27ae60", ls="--", lw=1.0, alpha=0.7)

    ax.set_xlabel("Frekans (GHz)")
    ax.set_ylabel("$S_{11}$ (dB)")
    ax.set_title("5.8 GHz 2×2 Patch Dizisi — FR-4 $\\varepsilon_r$ Üretim Toleransı Analizi")
    ax.set_xlim(4.8, 6.6)
    ax.set_ylim(-25.0, 0.0)
    ax.grid(True, alpha=0.35)
    ax.legend(loc="lower left", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(out_png)
    plt.close(fig)
    print(f"[OK] Tolerans grafigi kaydedildi: {out_png}")


def main() -> None:
    _refresh_ansys_env()
    project_path = HFSS_WORK_DIR / "03_array_2x2_5p8ghz_v2.aedt"

    hfss = Hfss(
        project=str(project_path),
        design="Array_2x2_5p8GHz",
        student_version=True,
        non_graphical=False,
        new_desktop=False,
        close_on_exit=False,
    )

    # Kilitli en iyi 5.8 GHz 2x2 geometrisine sabitle
    hfss["patch_L"] = "10.75mm"
    hfss["inset_y0"] = "2.00mm"
    hfss["qw_w70"] = "1.61mm"

    s1p_map: dict[float, Path] = {}

    for er in ER_LIST:
        mat_name = f"FR4_er_{str(er).replace('.', 'p')}"
        if mat_name not in hfss.materials.material_keys:
            mat = hfss.materials.add_material(mat_name)
            mat.permittivity = er
            mat.dielectric_loss_tangent = 0.02

        hfss.modeler["Substrate_FR4"].material_name = mat_name
        print(f"\n[..] Cozuluyor: {mat_name} (er={er}, tand=0.02)...")
        ok = hfss.analyze_setup("Setup_5p8GHz")
        if not ok:
            print(f"[HATA] {mat_name} cozumunde hata olustu!")
            continue

        tag = str(er).replace(".", "p")
        work_s1p = HFSS_WORK_DIR / f"stage4_fr4_er{tag}.s1p"
        repo_s1p = MEAS_DIR / f"stage4_fr4_er{tag}.s1p"
        hfss.export_touchstone(
            setup="Setup_5p8GHz",
            sweep="Sweep_4p5_to_7GHz",
            output_file=str(work_s1p),
        )
        shutil.copy2(work_s1p, repo_s1p)
        s1p_map[er] = repo_s1p
        print(f"[OK] Kaydedildi: {repo_s1p}")

    # Nominal FR4_epoxy malzeme atamasina geri don ve kaydet
    hfss.modeler["Substrate_FR4"].material_name = "FR4_epoxy"
    hfss.save_project()
    shutil.copy2(project_path, HFSS_DIR / project_path.name)
    hfss.release_desktop(close_projects=False, close_desktop=False)

    if s1p_map:
        plot_tolerance(s1p_map, MEAS_DIR / "stage4_fr4_er_tolerance.png")


if __name__ == "__main__":
    main()
