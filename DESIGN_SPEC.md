# Proje 1A — 5.8 GHz 2×2 Mikroşerit Patch Anten Dizisi (Ansys HFSS → PCB → VNA)

## 1. Sistem Gereksinimleri ve Hedef Metrikler

| Parametre | Hedef Değer | Açıklama |
|---|---|---|
| Merkez Frekans ($f_0$) | **5.80 GHz** | ISM bandı (5.725 – 5.875 GHz), $\lambda_0 = 51.69\ \text{mm}$ |
| Geri Dönüş Kaybı ($S_{11}$) | **< -15 dB** (hedef < -20 dB) | 5.8 GHz'de 50 Ω empedans uyumu (VSWR < 1.43) |
| Bant Genişliği ($S_{11} < -10\ \text{dB}$) | **≥ 150 MHz** (~%2.6+) | ISM bandını kapsaması hedeflenir |
| Dizi Topolojisi | **2×2 Planar Dizi** | Kurumsal besleme ağı (Corporate Feed Network) |
| Hedef Kazanç (Realized Gain) | **~8 – 10 dBi** (FR-4) | Rogers RO4350B karşılaştırmasında ~11 – 12 dBi |
| Yan Lob Seviyesi (SLL) | **< -11 dB** | Eleman aralığı $d \approx 0.55\lambda_0\text{--}0.60\lambda_0$ |
| Laminat (Üretim) | **FR-4 (2 Katman, 1.6 mm veya 0.8 mm)** | $\varepsilon_r = 4.4$, $\tan\delta = 0.02$, bakır $t = 35\ \mu\text{m}$ (1 oz) |
| Konnektör | **50 Ω Edge-Launch SMA (Dişi)** | 1.6 mm FR-4 ile standart SMA doğrudan uyumlu |

---

## 2. Analitik Başlangıç Boyutları (5.8 GHz, FR-4, $\varepsilon_r = 4.4$)

> **Öneri:** Standart ucuz PCB üretimi ve piyasada kolay bulunan 1.6 mm edge-launch SMA konnektörleri için **`h = 1.6 mm FR-4`** (100 Ω inset beslemeli) çok pratiktir. Daha ince hat ve daha az besleme ışıması istenirse **`h = 0.8 mm FR-4`** seçilebilir.

### A. Tek Patch Elemanı
| Parametre | `h = 1.6 mm` (Önerilen) | `h = 0.8 mm` (Alternatif) |
|---|---|---|
| Patch Genişliği ($W$) | **15.73 mm** | **15.73 mm** |
| Patch Uzunluğu ($L$) | **11.74 mm** | **12.12 mm** |
| Etkin Dielektrik ($\varepsilon_{\text{eff}}$) | 3.841 | 4.040 |
| Kenar Saçaklanma ($\Delta L$) | 0.72 mm | 0.37 mm |
| 100 Ω için Başlangıç Inset Derinliği ($y_0$) | **~4.36 mm** *(HFSS'te ince ayar)* | **~4.50 mm** *(HFSS'te ince ayar)* |
| Inset Yarık Genişliği ($g$) | **0.5 – 0.7 mm** | **0.4 – 0.5 mm** |

### B. Mikroşerit Besleme Hatları (Kurumsal Ağ)
| Hat Empedansı ($Z_0$) | `h = 1.6 mm` Hat Genişliği | `h = 0.8 mm` Hat Genişliği | $\lambda_g / 4$ Uzunluğu | Kullanım Yeri |
|---|---|---|---|---|
| **50 Ω** | **3.08 mm** | **1.54 mm** | 7.08 mm | Ana SMA girişi & ara birleşim |
| **70.7 Ω** | **1.61 mm** | **0.80 mm** | 7.26 mm | $\lambda_g/4$ empedans dönüştürücü |
| **100 Ω** | **0.71 mm** | **0.36 mm** | 7.43 mm | İkili T-junction kolları & patch beslemesi |

### C. Dizi Yerleşimi (2×2)
- **Eleman Merkez Aralığı ($d_x, d_y$):** $0.55\lambda_0\text{--}0.60\lambda_0 \approx \mathbf{28.5\text{--}31.0\ \text{mm}}$ (besleme hatlarına rahat yer bırakmak için **30 mm** iyi bir başlangıçtır; grating lobe oluşturmaz).
- **Tahmini Toplam PCB Boyutu:** Yaklaşık **70 mm × 70 mm** (alt katman tam bakır GND düzlemi).
- **Köşe Kırmaları (Mitered Bends):** Tüm 90° dönüşler 45° pahlanarak (mitered) kapasitif süreksizlik azaltılır.

---

## 3. Adım Adım Ansys HFSS Tasarım Akışı

### Aşama 1: Tek Patch Doğrulaması (Gün 1–2)
1. **Model:** `FR4_epoxy` ($\varepsilon_r=4.4, \tan\delta=0.02$), alt yüzey `PerfectE` veya `Copper` (35 µm) GND, üst yüzey patch + 100 Ω inset besleme hattı.
2. **Hava Kutusu (Airbox):** Tüm yönlerde en az $\lambda_0/4 \approx 13\ \text{mm}$ boşluk (güvenli değer **15 mm**), dış yüzeylere `Radiation` (veya PML) sınırı.
3. **Uyarma:** Lumped Port (100 Ω) veya Wave Port (genişlik $\ge 5W_{\text{line}}$, yükseklik $\ge 5h$).
4. **Çözüm Kurulumu:** `Solution Frequency = 5.8 GHz`, `Max Passes = 20`, `Max Delta S = 0.02`, Interpolating Sweep `4.5 – 7.0 GHz`.
5. **Optimizasyon:** Önce $L$ ile rezonans frekansını tam `5.80 GHz`'e çek, sonra $y_0$ ile $S_{11}$'i `-20 dB` altına indir.

### Aşama 2: 2×1 Dizi + T-Junction Besleme Ağı (Gün 3–4)
1. İki özdeş patch'i `d = 30 mm` merkez aralığıyla yerleştir.
2. İki `100 Ω` kolu simetrik T-junction'da birleştir (`100 || 100 = 50 Ω`), ardından `50 Ω` ana hatta bağla.
3. $S_{11}$, kazanç artışı (~+2.5 ile +3 dB) ve E/H-düzlemi simetrisini doğrula.

### Aşama 3: 2×2 Kurumsal Beslemeli Dizi + 3D SMA Modeli (Gün 5–7)
1. İki adet 2×1 alt diziyi birleştir: Her 2×1 alt dizi `50 Ω` → `70.7 Ω` ($\lambda_g/4 \approx 7.26\ \text{mm}$) dönüştürücü → `100 Ω` → ana T-junction'da birleşim (`100 || 100 = 50 Ω`) → Edge-Launch SMA.
   - *Dikkat:* Karşılıklı satırlar 180° ters bakıyorsa (inverted orientation) kollardan birine $\lambda_g/2$ faz gecikmesi eklenmeli; tüm patch'ler **aynı yöne** bakarsa fazlar doğal olarak eşittir (ek faz kaydırma gerekmez, sadece simetri korunur).
2. 3D Edge-Launch SMA konnektörünü (veya üretici STEP modelini) ekleyip `Wave Port` ile koaksiyel-mikroşerit geçişini doğrula.

### Aşama 4: Mühendislik Analizleri (Portföyü Farklılaştıran Kısım)
1. **Parametrik $\varepsilon_r$ Taraması (`4.2, 4.4, 4.6`):** FR-4 üretim toleransının rezonans frekansını nasıl kaydırdığını tek grafikte göster.
2. **FR-4 vs. Rogers RO4350B (`0.762 mm`, $\varepsilon_r=3.48, \tan\delta=0.0037$) Karşılaştırması:** Aynı 2×2 mimaride kazanç ve radyasyon verimliliği farkını tablolaştır (maliyet vs. performans analizi).

### Aşama 5: PCB Üretimi & VNA Doğrulaması
1. HFSS'ten üst bakır geometrisini **DXF** olarak dışa aktar → Altium Designer / KiCad'e al → Alt katmana kesintisiz GND, SMA ayak izi, montaj delikleri ve silkscreen ekle.
2. Gerber + Drill dosyalarını üret (2 katmanlı 1.6 mm FR-4, ENIG veya HASL — RF'de **ENIG** tercih edilir, lehim maskesini patch ve RF hatlarının üstünden kaldırmak / soldermask opening kaybı azaltır).
3. Okul laboratuvarında VNA'yı **SOLT** kalibrasyonuyla (4.5 – 7.0 GHz) kalibre edip $S_{11}$ (`.s1p` Touchstone dosyası) ölç.
4. Python (`scikit-rf` veya `matplotlib`) ile **HFSS $S_{11}$ vs. VNA $S_{11}$** tek grafikte üst üste çiz!

---

## 4. LinkedIn & GitHub Teslimat Listesi
- [ ] `hfss/` — Tek patch + 2×2 dizi HFSS projesi ve özet rapor
- [ ] `pcb/` — Altium/KiCad dosyaları, Gerber/ODB++, 3D render
- [ ] `measurements/` — VNA `.s1p` dosyası + Python *Simülasyon vs. Ölçüm* grafiği
- [ ] `docs/Case_Study_5.8GHz_Patch_Array.pdf` — 3 sayfalık temiz teknik özet (LinkedIn *Featured*)
