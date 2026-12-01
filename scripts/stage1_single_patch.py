"""
Proje 1A - Asama 1: 5.8 GHz Tek Mikroserit Patch Anten (100 Ohm Inset Besleme)
=============================================================================
Amac:
    2x2 diziye gecmeden once tek elemanin 5.80 GHz'de tam rezonansa geldigini
    ve 100 Ohm'a iyi uydugunu (S11 < -20 dB) dogrulamak.

Neden 100 Ohm besleme?
    Asama 2'de iki patch'i simetrik bir T-junction ile birlestirdigimizde
    100 || 100 = 50 Ohm olacak. Bastan 100 Ohm'a gore inset ayarlayip
    birakmak, dizi asamasinda ekstra empedans donusturucu karmasasini azaltiyor.

Neden 1.6 mm FR-4?
    Okulda / yerel ureticide en kolay ve ucuz bulunabilen standart laminat,
    piyasadaki klasik edge-launch SMA konnektorler de direkt 1.6 mm'ye oturuyor.
    (FR-4'un er degeri uretimden uretime 4.2 - 4.6 arasi oynayabiliyor;
    Asama 4'te bunu ayrica parametrik taramayla gorecegiz.)

Kullanim:
    # Sadece .aedt modelini olusturup HFSS arayuzunde incelemek icin:
    python scripts/stage1_single_patch.py

    # Modeli kurup hemen cozmek ve .s1p ciktisi almak icin:
    python scripts/stage1_single_patch.py --solve
"""

from __future__ import annotations

import argparse
import os
import shutil
import winreg
from pathlib import Path

from ansys.aedt.core import Hfss


def _refresh_ansys_env() -> None:
    """Yeni kurulumdan sonra terminal yeniden baslatilmadiysa sistem ortam
    degiskenlerinden ANSYSEM* yollarini cekip mevcut Python surecine yukler."""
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


# Proje kok dizini (scripts/ klasorunun bir ustu)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
HFSS_DIR = PROJECT_ROOT / "hfss"
MEAS_DIR = PROJECT_ROOT / "measurements"

# HFSS'in C++ cozucusu Turkce karakterli ("Kisisel Projeler" -> 's') ve bosluklu
# yollarda kaydetme/cozum hatasi verdigi icin aktif .aedt dosyasini saf ASCII
# calisma dizininde tutuyoruz; bitince ciktilar proje klasorune kopyalaniyor.
HFSS_WORK_DIR = Path.home() / "hfss_work" / "01a_patch_array"


def build_single_patch(
    project_path: Path,
    student_version: bool = True,
    non_graphical: bool = False,
    run_solve: bool = False,
) -> None:
    """5.8 GHz tek patch HFSS modelini kurar, opsiyonel olarak cozer."""

    _refresh_ansys_env()
    HFSS_DIR.mkdir(parents=True, exist_ok=True)
    MEAS_DIR.mkdir(parents=True, exist_ok=True)
    HFSS_WORK_DIR.mkdir(parents=True, exist_ok=True)

    # Not: AEDT Student kuruluysa student_version=True sart, yoksa PyAEDT
    # ticari lisansli ANSYSEM_ROOT degiskenini arayip hata verir.
    hfss = Hfss(
        project=str(project_path),
        design="Single_Patch_5p8GHz",
        solution_type="Modal",
        student_version=student_version,
        non_graphical=non_graphical,
        new_desktop=False,
        close_on_exit=non_graphical,
    )

    # Tum geometriyi HFSS degiskeni olarak tanimliyoruz ki sonra GUI icinden
    # Optimetrics ile patch_L ve inset_y0 taramasi yapmak tek tik olsun.
    # Baslangic boyutlari: Hammerstad-Jensen + Balanis analitik hesabi (er=4.4, h=1.6mm).
    params = {
        "sub_h": "1.6mm",       # Standart 2 katmanli FR-4 kalinligi
        "sub_x": "40mm",        # Kenarlarda > lambda_g/2 pay kalsin, ama Student mesh'i sisirmesin
        "sub_y": "40mm",
        "patch_W": "15.73mm",   # Genislik -> radyasyon direncini ve bant genisligini etkiler
        "patch_L": "11.74mm",   # Uzunluk  -> rezonans frekansini (f0) belirler, ilk bunu ince ayarlayacagiz
        "inset_y0": "4.36mm",   # 100 Ohm giris empedansi icin baslangic inset derinligi
        "inset_g": "0.6mm",     # Inset yarik boslugu (cok dar olursa uretimde kisa devre riski)
        "feed_w100": "0.71mm",  # 1.6 mm FR-4 uzerinde 100 Ohm mikroserit genisligi
        "air_pad": "15mm",      # 5.8 GHz'de lambda_0/4 = 12.9 mm; 15 mm guvenli marj
    }
    for name, val in params.items():
        hfss[name] = val

    mod = hfss.modeler
    mod.model_units = "mm"

    # 1) Dielektrik taban (FR4_epoxy: er=4.4, tand=0.02 - HFSS yerlesik kutuphanesi)
    # Koordinat merkezi (0, 0, 0) alt bakirin tam ortasinda duruyor.
    mod.create_box(
        origin=["-sub_x/2", "-sub_y/2", "0mm"],
        sizes=["sub_x", "sub_y", "sub_h"],
        name="Substrate_FR4",
        material="FR4_epoxy",
    )

    # 2) Alt toprak duzlemi (GND) - 2D sheet + Finite Conductivity
    # Onemli ipucu: 35 um bakiri 3D kutu olarak cizmek ozellikle Student surumunde
    # ince-uzun tetrahedra sayisini gereksiz patlatiyor. 2D sheet + 35um bakir
    # iletkenlik siniri neredeyse ayni S11/kazanc sonucunu cok daha hizli verir.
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

    # 3) Ust bakir: Patch + Inset yarik + 100 Ohm besleme hatti
    # Beslemeyi -Y kenarindan giriyoruz (rezonans uzunlugu L -> Y ekseninde).
    patch = mod.create_rectangle(
        orientation="XY",
        origin=["-patch_W/2", "-patch_L/2", "sub_h"],
        sizes=["patch_W", "patch_L"],
        name="Patch_Radiator",
    )

    notch = mod.create_rectangle(
        orientation="XY",
        origin=["-(feed_w100/2 + inset_g)", "-patch_L/2", "sub_h"],
        sizes=["feed_w100 + 2*inset_g", "inset_y0"],
        name="Inset_Notch_Cut",
    )
    mod.subtract(blank_list=patch.name, tool_list=notch.name, keep_originals=False)

    # Besleme hattini yarigin ic duvarina 0.2 mm bindiriyoruz ki boolean unite
    # isleminde kayan nokta kaynakli mikro bosluk kalmasin.
    feed_len_expr = "sub_y/2 - patch_L/2 + inset_y0 + 0.2mm"
    feed = mod.create_rectangle(
        orientation="XY",
        origin=["-feed_w100/2", "-sub_y/2", "sub_h"],
        sizes=["feed_w100", feed_len_expr],
        name="Feed_100Ohm",
    )
    mod.unite([patch.name, feed.name])

    hfss.assign_finite_conductivity(
        assignment=patch.name,
        material="copper",
        use_thickness=True,
        thickness="35um",
        name="Cond_Patch",
    )

    # 4) Lumped Port (100 Ohm) - kartin -Y kenarinda GND ile besleme hatti arasi
    # Dikkat: HFSS'te "XZ" (WhichAxis=Y) duzleminde sizes = [dZ, dX] sirasiyla gider!
    port_sheet = mod.create_rectangle(
        orientation="XZ",
        origin=["-feed_w100/2", "-sub_y/2", "0mm"],
        sizes=["sub_h", "feed_w100"],
        name="Port_Sheet",
    )
    hfss.lumped_port(
        assignment=port_sheet.name,
        integration_line=hfss.axis_directions.ZPos,
        impedance=100,
        name="Port_100Ohm",
        renormalize=True,
    )

    # 5) Hava kutusu (Airbox) + Radiation sinir kosulu
    airbox = mod.create_box(
        origin=["-sub_x/2 - air_pad", "-sub_y/2 - air_pad", "-air_pad"],
        sizes=["sub_x + 2*air_pad", "sub_y + 2*air_pad", "sub_h + 2*air_pad"],
        name="Airbox",
        material="vacuum",
    )
    airbox.display_wireframe = True
    hfss.assign_radiation_boundary_to_objects(airbox.name, name="Rad_Boundary")

    # 6) Cozum kurulumu (5.8 GHz adaptif mesh + 4.5-7.0 GHz tarama)
    # MaxPasses=18 ve MaxDeltaS=0.02 tek patch icin fazlasiyla yakinsar.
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

    # 7) Uzak alan (Far-Field) kuresi -> Kazanc ve E/H duzlem paternleri icin
    hfss.insert_infinite_sphere(
        phi_start=0,
        phi_stop=360,
        phi_step=10,
        theta_start=0,
        theta_stop=180,
        theta_step=5,
        name="FF_3D",
    )

    # S11 grafigini hazir olarak raporlara ekleyelim, acinca direkt gorunsun
    hfss.post.create_report(
        expressions="dB(S(Port_100Ohm,Port_100Ohm))",
        setup_sweep_name="Setup_5p8GHz : Sweep_4p5_to_7GHz",
        plot_name="S11_Return_Loss",
    )

    hfss.save_project()
    shutil.copy2(project_path, HFSS_DIR / project_path.name)
    print(f"[OK] Model kaydedildi: {project_path}")
    print(f"[OK] Repo yedegi guncellendi: {HFSS_DIR / project_path.name}")

    if run_solve:
        print("[..] HFSS cozumu baslatiliyor (Setup_5p8GHz)...")
        ok = hfss.analyze_setup("Setup_5p8GHz")
        if ok:
            work_s1p = HFSS_WORK_DIR / "stage1_single_patch_sim.s1p"
            repo_s1p = MEAS_DIR / "stage1_single_patch_sim.s1p"
            hfss.export_touchstone(
                setup="Setup_5p8GHz",
                sweep="Sweep_4p5_to_7GHz",
                output_file=str(work_s1p),
            )
            shutil.copy2(work_s1p, repo_s1p)
            print(f"[OK] Cozum tamamlandi, Touchstone kaydedildi: {repo_s1p}")
            print("Sonraki adim: S11 dip frekansi 5.80 GHz'den kayiksa once patch_L'yi")
            print("(~0.2 mm -> ~90 MHz kayar), sonra derinlik icin inset_y0'i ayarla.")
        else:
            print("[HATA] Cozum basarisiz oldu, HFSS Message Manager'i kontrol et.")

    if non_graphical:
        hfss.release_desktop(close_projects=True, close_desktop=True)
    else:
        # Arayuzu acik birakiyoruz ki geometriyi gozle kontrol edebilelim
        hfss.release_desktop(close_projects=False, close_desktop=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="5.8 GHz tek patch HFSS modelini PyAEDT ile olusturur."
    )
    parser.add_argument(
        "--solve",
        action="store_true",
        help="Modeli olusturduktan sonra hemen simulasyonu calistir ve .s1p disa aktar.",
    )
    parser.add_argument(
        "--non-graphical",
        action="store_true",
        help="HFSS arayuzunu acmadan arka planda calistir.",
    )
    parser.add_argument(
        "--commercial",
        action="store_true",
        help="AEDT Student yerine ticari/okul sunucu lisansli HFSS kullan.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    out_aedt = HFSS_WORK_DIR / "01_single_patch_5p8ghz.aedt"
    build_single_patch(
        project_path=out_aedt,
        student_version=not args.commercial,
        non_graphical=args.non_graphical,
        run_solve=args.solve,
    )
