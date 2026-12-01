<div align="center">

# 5.8 GHz 2×2 Mikroşerit Yama Anten Dizisi

**Ansys HFSS ile tasarlanmış, FR-4 dielektrik toleransına dayanıklı 5.8 GHz ISM bandı 2×2 kurumsal beslemeli mikroşerit yama anten dizisi ve üretime hazır 2 katmanlı RF PCB paketi.**

[English](README.md) · [Türkçe](README.tr.md)

![Ansys HFSS](https://img.shields.io/badge/Ansys-HFSS-FFB71B?style=flat-square)
![KiCad](https://img.shields.io/badge/KiCad-9-314CB0?style=flat-square&logo=kicad&logoColor=white)
![Bant](https://img.shields.io/badge/Bant-5.8%20GHz%20ISM-007ACC?style=flat-square)
![Durum](https://img.shields.io/badge/Durum-%C3%9Cretime%20Haz%C4%B1r%20%2F%20VNA%20%C3%96ncesi-brightgreen?style=flat-square)
[![Lisans](https://img.shields.io/badge/Lisans-MIT%20%2F%20CERN--OHL--P%20v2-blue?style=flat-square)](LICENSE)

<br />

<img src="pcb/fab_jlcpcb/Proje1A_3D_Top.png" alt="5.8 GHz 2x2 Yama Anten Dizisi 3B Üst Görünüm" width="760" />

</div>

---

<details>
<summary><b>İçindekiler</b></summary>

- [Genel Bakış](#genel-bakış)
- [Temel Teknik Özellikler ve Aşamalı HFSS Sonuçları](#temel-teknik-özellikler-ve-aşamalı-hfss-sonuçları)
- [Kurumsal Besleme Mimarisi](#kurumsal-besleme-mimarisi)
- [Öne Çıkan RF Tasarım Kararları](#öne-çıkan-rf-tasarım-kararları)
- [Simülasyon ve Analiz (Ansys HFSS)](#simülasyon-ve-analiz-ansys-hfss)
- [Donanım Tasarımı (2 Katmanlı RF PCB)](#donanım-tasarımı-2-katmanlı-rf-pcb)
- [Depo Yapısı](#depo-yapısı)
- [Kurulum ve Yeniden Üretim](#kurulum-ve-yeniden-üretim)
- [Donanım Durumu ve VNA Ölçüm Planı](#donanım-durumu-ve-vna-ölçüm-planı)
- [Yapay Zekâ Destekli İş Akışı Şeffaflığı](#yapay-zekâ-destekli-iş-akışı-şeffaflığı)
- [Lisans](#lisans)
- [İletişim](#i̇letişim)

</details>

## Genel Bakış

Bu depo, **5.8 GHz ISM bandı (5.725–5.875 GHz) 2×2 düzlemsel mikroşerit yama anten dizisinin** uçtan uca elektromanyetik tasarımını, parametrik tolerans analizini ve 2 katmanlı PCB üretim paketini içerir.

Anten dizisi dört aşamalı **Ansys HFSS** akışıyla geliştirilmiştir: tekli `100 Ω` inset beslemeli yama antenden simetrik `50 Ω → 70.7 Ω λg/4 → 100 Ω` kurumsal beslemeli 2×2 diziye geçiş, ardından **FR-4 dielektrik sabiti tolerans taraması** ($\varepsilon_r = 4.2, 4.4, 4.6$) ve sayısal **FR-4 vs. Rogers RO4350B** altlık karşılaştırması yapılmıştır. Nihai tasarım, üretime hazır `68 × 68 mm` 2 katmanlı FR-4 PCB (`ENIG` kaplama, üst RF penceresinde lehim maskesi açık, `50 Ω` kenar montaj SMA) olarak hazırlanmıştır.

## Temel Teknik Özellikler ve Aşamalı HFSS Sonuçları

| Aşama / Analiz | Mimari ve Doğrulanmış HFSS Performansı | Dosya |
| :--- | :--- | :--- |
| **Aşama 1 — Tekli Yama Anten** | `1.6 mm` FR-4 ($\varepsilon_r = 4.4, \tan\delta = 0.02$), `100 Ω` inset besleme ($W = 15.73\ \text{mm}$, $L = 11.38\ \text{mm}$, $y_0 = 3.10\ \text{mm}$): **$f_0 = 5.820\ \text{GHz}$**, **$S_{11} = -26.36\ \text{dB}$** (`-21.70 dB` @ 5.80 GHz), **210 MHz** `-10 dB` bant genişliği (`5.72–5.93 GHz`) | [`hfss/01_single_patch_5p8ghz.aedt`](hfss/01_single_patch_5p8ghz.aedt) |
| **Aşama 2 — 2×1 Alt Dizi** | Simetrik `100 Ω \|\| 100 Ω → 50 Ω` T-bağlantısıyla birleştirilen iki inset beslemeli yama (`d = 30 mm`, $0.58\lambda_0$): **$f_0 = 5.810\ \text{GHz}$**, **$S_{11} = -14.34\ \text{dB}$** (`-14.29 dB` @ 5.80 GHz), **210 MHz** `-10 dB` bant genişliği (`5.70–5.91 GHz`) | [`hfss/02_array_2x1_5p8ghz.aedt`](hfss/02_array_2x1_5p8ghz.aedt) |
| **Aşama 3 — 2×2 Kurumsal Dizi** | Simetrik 4 elemanlı düzlemsel dizi (`50 Ω` SMA → `70.7 Ω λg/4` empedans dönüştürücüler → `100 Ω` inset kollar), aynı yönlü eş-fazlı uyarım: **$S_{11} = -12.77\ \text{dB}$ @ 5.80 GHz** (`-15.15 dB` @ 5.70 GHz), tüm 5.8 GHz ISM bandında geniş bant uyumu | [`hfss/03_array_2x2_5p8ghz_v2.aedt`](hfss/03_array_2x2_5p8ghz_v2.aedt) |
| **Aşama 4A — FR-4 $\varepsilon_r$ Toleransı** | Gerçekçi FR-4 üretim dağılımında parametrik tarama ($\varepsilon_r = 4.2, 4.4, 4.6$): **Tüm köşelerde 5.80 GHz'de $S_{11} < -10\ \text{dB}$** (`-15.23 dB`, `-12.77 dB`, `-10.56 dB`) | [`measurements/`](measurements/) |
| **Aşama 4B — FR-4 vs. Rogers RO4350B** | `0.762 mm` **Rogers RO4350B** ($\varepsilon_r = 3.48, \tan\delta = 0.0037$) ile altlık karşılaştırması: daha yüksek $Q$ / daha dar `-10 dB` bant genişliği (**90 MHz** @ `5.89 GHz`, `-12.35 dB`) vs. daha kayıplı ancak geniş bantlı FR-4 | [`hfss/04_array_2x2_ro4350b.aedt`](hfss/04_array_2x2_ro4350b.aedt) |
| **Aşama 5 — 2 Katmanlı RF PCB** | `68 × 68 mm` `1.6 mm` FR-4 (`ENIG`), kesintisiz `B.Cu` tam GND düzlemi, yama ve besleme ağı üzerinde lehim maskesiz `F.Mask` RF penceresi, 4× `M3` köşe montaj deliği, `50 Ω` kenar SMA, JLCPCB Gerber ve delik dosyaları | [`pcb/5p8ghz_2x2_patch_array.kicad_pcb`](pcb/5p8ghz_2x2_patch_array.kicad_pcb) |

## Kurumsal Besleme Mimarisi

```mermaid
flowchart LR
    SMA["50 Ω Kenar Montaj SMA"] --> T1["50 Ω → 100 Ω || 100 Ω Bölücü"]
    T1 --> QW1["70.7 Ω λg/4 Dönüştürücü (Üst)"]
    T1 --> QW2["70.7 Ω λg/4 Dönüştürücü (Alt)"]
    QW1 --> P1["Yama 1 (100 Ω Inset)"]
    QW1 --> P2["Yama 2 (100 Ω Inset)"]
    QW2 --> P3["Yama 3 (100 Ω Inset)"]
    QW2 --> P4["Yama 4 (100 Ω Inset)"]
```

## Öne Çıkan RF Tasarım Kararları

1. **Aynı Yönlü Kurumsal Besleme Topolojisi:** Dört yama elemanının tamamı aynı polarizasyon yönünde yerleştirilerek eşit uzunluktaki simetrik kollarla **eş-fazlı** uyarım sağlanmış; kayıplı $\lambda_g/2$ kıvrımlı faz tersleyici hat gereksinimi ortadan kaldırılmıştır.
2. **Tolerans Odaklı FR-4 Tasarımı ($\varepsilon_r \in [4.2, 4.6]$):** Gerçek FR-4 üretiminde bant dışına kayabilecek çok dar bir nominal rezonans yerine, tüm $\pm 0.2$ dielektrik sabiti aralığında **5.80 GHz'de $S_{11} < -10.5\ \text{dB}$** koruyan tasarım hedeflenmiştir.
3. **Lehim Maskesiz Üst RF Penceresi (`F.Mask` Açıklığı):** Standart LPI lehim maskesi 5.8 GHz'de kontrolsüz dielektrik yükleme ($\varepsilon_r \approx 3.5\text{--}4.0$, yüksek $\tan\delta$) ekler. Işıyan yamalar ve mikroşerit hatlar üzerinde `F.Mask` açılarak **ENIG** kaplama ile üretim sonrası rezonansın HFSS modeline yakın kalması sağlanmıştır.
4. **Sayısal FR-4 vs. Rogers RO4350B Karşılaştırması:** İki altlığın birlikte modellenmesi, `1.6 mm` FR-4'ün düşük prototip maliyeti ve geniş empedans bant genişliği sunduğunu; `0.762 mm` RO4350B'nin ise dielektrik kaybını ciddi biçimde düşürürken ($\tan\delta = 0.0037$ vs. $0.02$) daha sıkı üretim toleransı gerektiren `90 MHz` dar rezonans verdiğini göstermektedir.

## Simülasyon ve Analiz (Ansys HFSS)

### Aşamalı $S_{11}$ Geri Dönüş Kaybı Doğrulaması

| Aşama 1 — Tekli Yama (`5.82 GHz`, `-26.36 dB`) | Aşama 2 — 2×1 Alt Dizi (`5.81 GHz`, `-14.34 dB`) |
| :---: | :---: |
| <img src="measurements/stage1_single_patch_s11.png" alt="Tekli Yama S11" width="420" /> | <img src="measurements/stage2_2x1_array_s11.png" alt="2x1 Alt Dizi S11" width="420" /> |

| Aşama 3 — 2×2 Kurumsal Dizi (FR-4 `1.6 mm`) | Aşama 4A — FR-4 $\varepsilon_r$ Toleransı (`4.2 / 4.4 / 4.6`) |
| :---: | :---: |
| <img src="measurements/stage3_2x2_array_s11.png" alt="2x2 Kurumsal Dizi S11" width="420" /> | <img src="measurements/stage4_fr4_er_tolerance.png" alt="FR-4 Er Toleransı" width="420" /> |

| Aşama 4B — Rogers RO4350B (`0.762 mm`) | FR-4 vs. Rogers RO4350B Karşılaştırması |
| :---: | :---: |
| <img src="measurements/stage4_ro4350b_2x2_s11.png" alt="Rogers RO4350B 2x2 S11" width="420" /> | <img src="measurements/stage4_fr4_vs_rogers_s11.png" alt="FR-4 vs Rogers Karşılaştırması" width="420" /> |

### Özet: Hedef vs. Simülasyon Performansı (Nihai 2×2 FR-4 Dizi)

| Metrik | Hedef | Simülasyon (HFSS) | Durum |
| :--- | :---: | :---: | :---: |
| Çalışma Bandı | 5.725–5.875 GHz (ISM) | Tüm ISM bandı kapsandı | Geçti |
| $S_{11}$ @ 5.80 GHz (Nominal $\varepsilon_r = 4.4$) | < -10 dB | -12.77 dB | Geçti |
| $S_{11}$ @ 5.80 GHz En Kötü Köşe ($\varepsilon_r = 4.6$) | < -10 dB | -10.56 dB | Geçti |
| $S_{11}$ @ 5.80 GHz En İyi Köşe ($\varepsilon_r = 4.2$) | < -10 dB | -15.23 dB | Geçti |

## Donanım Tasarımı (2 Katmanlı RF PCB)

### PCB Yerleşimi ve 3B Görseller

| 3B Üst Görünüm (ENIG + Lehim Maskesiz RF Penceresi) | 3B Alt Görünüm (Kesintisiz Tam GND Düzlemi) |
| :---: | :---: |
| <img src="pcb/fab_jlcpcb/Proje1A_3D_Top.png" alt="PCB 3B Üst" width="420" /> | <img src="pcb/fab_jlcpcb/Proje1A_3D_Bottom.png" alt="PCB 3B Alt" width="420" /> |

<p align="center">
  <img src="pcb/pcb_layout_preview.png" alt="Açıklamalı 2 Katmanlı PCB Yerleşim Önizlemesi" width="680" />
</p>

### Üretim Özellikleri

| Özellik | Değer |
| :--- | :--- |
| EDA Aracı | KiCad 9 |
| Kart Boyutları | `68 × 68 mm` |
| Katman Yapısı | 2 Katman (`F.Cu` RF Yamalar ve Besleme / `B.Cu` Kesintisiz Tam GND) |
| Altlık ve Yüzey Kaplama | `1.6 mm` FR-4, **ENIG** kaplama, RF penceresi üzerinde `F.Mask` açık |
| RF Konnektör | `50 Ω` kenar montaj SMA |
| Üretim Paketi | [`pcb/fab_jlcpcb/gerbers/`](pcb/fab_jlcpcb/gerbers/) |

## Depo Yapısı

```text
5.8ghz-2x2-patch-array/
├── DESIGN_SPEC.md                          # Analitik boyutlar, katman yapısı ve 5 aşamalı tasarım planı
├── README.md                               # İngilizce dokümantasyon
├── README.tr.md                            # Türkçe dokümantasyon
├── hfss/
│   ├── 01_single_patch_5p8ghz.aedt         # Aşama 1: Tekli 100 Ω inset beslemeli yama (FR-4 1.6 mm)
│   ├── 02_array_2x1_5p8ghz.aedt            # Aşama 2: 2×1 alt dizi + simetrik T-bağlantısı
│   ├── 03_array_2x2_5p8ghz_v2.aedt         # Aşama 3: Nihai 2×2 kurumsal beslemeli düzlemsel dizi (FR-4)
│   └── 04_array_2x2_ro4350b.aedt           # Aşama 4: Rogers RO4350B (0.762 mm) karşılaştırma modeli
├── measurements/
│   ├── *.s1p                               # HFSS Touchstone S1P çıktıları (Aşama 1–4 ve εr taramaları)
│   └── *.png                               # S11 grafikleri ve tolerans/altlık karşılaştırmaları
├── pcb/
│   ├── 5p8ghz_2x2_patch_array.kicad_pcb    # KiCad 9 2 katmanlı 68×68 mm RF PCB
│   ├── 2x2_patch_array_{top_copper,board_outline}.dxf
│   ├── pcb_layout_preview.png              # Açıklamalı 2B yerleşim önizlemesi
│   └── fab_jlcpcb/                         # Üretim Gerber'ları, PTH/NPTH delik dosyaları, 3B Üst/Alt PNG
└── scripts/                                # PyAEDT parametrik HFSS tarama ve grafik betikleri
```

## Kurulum ve Yeniden Üretim

- **Ansys HFSS:** Geometri, sınır koşulları, portlar ve çözüm ayarlarını incelemek için `hfss/` altındaki `.aedt` dosyalarını Ansys Electronics Desktop (HFSS) ile açabilirsiniz.
- **PyAEDT Betikleri:** `scripts/` altındaki parametrik betikler `pyaedt`, `numpy` ve `matplotlib` kurulu bir Python 3.12+ ortamında çalıştırılabilir.
- **KiCad 9 PCB:** [`pcb/5p8ghz_2x2_patch_array.kicad_pcb`](pcb/5p8ghz_2x2_patch_array.kicad_pcb) dosyasını KiCad 9'da açabilir veya [`pcb/fab_jlcpcb/gerbers/`](pcb/fab_jlcpcb/gerbers/) klasörünü doğrudan JLCPCB'ye yükleyebilirsiniz (`2 katman`, `1.6 mm FR-4`, `ENIG`).

## Donanım Durumu ve VNA Ölçüm Planı

> **Durum: Tasarım ve HFSS Doğrulaması Tamamlandı — PCB Üretimi ve VNA Ölçümü Planlanıyor**
>
> Laboratuvar Vektör Ağ Analizörü (VNA) üzerinde planlanan fiziksel doğrulama adımları:
> - [ ] `2 katmanlı 1.6 mm FR-4` (`ENIG`) kartın üretilmesi ve `50 Ω` kenar SMA konnektörün lehimlenmesi.
> - [ ] SMA referans düzleminde `4.5 – 7.0 GHz` 1-port SOLT kalibrasyonu.
> - [ ] Ölçülen `.s1p` dosyasının `measurements/` altına eklenerek HFSS nominal ve $\varepsilon_r \in [4.2, 4.6]$ eğrileriyle üst üste çizdirilmesi.
> - [ ] Montajlı kart fotoğrafları ve ölçüm-simülasyon kıyaslamasının bu depoya eklenmesi.

## Yapay Zekâ Destekli İş Akışı Şeffaflığı

Bu proje, tüm elektromanyetik mimari, empedans uyumu, altlık seçimi ve PCB yerleşim kararları insan kontrolünde tutularak **Google Antigravity** ile **minimal ve hedef odaklı yapay zekâ desteği** kullanımını test etmektedir:

- **Manuel Çekirdek Mühendislik:** Anten topolojisi, analitik mikroşerit/inset boyutlandırma, kurumsal besleme mimarisi, altlık seçim kriterleri ve KiCad üretim hazırlığı.
- **Minimal Yapay Zekâ Kapsamı:** PyAEDT parametrik tarama/grafik betikleri (`scripts/stage*.py`, `scripts/solve_and_inspect.py`) ve üretim öncesi yapısal kontrol listeleri — tüm elektromanyetik sonuçlar **Ansys HFSS** tarafından deterministik olarak çözülmüştür.

## Lisans

- **Donanım / PCB / HFSS Modelleri (`pcb/`, `hfss/`):** **CERN Open Hardware Licence Version 2 — Permissive (CERN-OHL-P v2)** ile lisanslanmıştır. Bkz. [LICENSE-HARDWARE](LICENSE-HARDWARE).
- **Betikler ve Dokümantasyon (`scripts/`):** **MIT Lisansı** ile lisanslanmıştır. Bkz. [LICENSE](LICENSE).

## İletişim

**Burak Yağız Güllü** — [LinkedIn](https://www.linkedin.com/in/gulluburakyagiz/) · [GitHub](https://github.com/burakygzgll) · `gulluburakyagiz@gmail.com`
