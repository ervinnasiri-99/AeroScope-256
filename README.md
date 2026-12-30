# AeroScope-256 — Sıfır Entegreli R-2R Osiloskop Vektör Monitörü

**Aksu Uçak Bakım Mesleki ve Teknik Anadolu Lisesi — 10. Sınıf Dijital Elektrik Atölyesi Projesi**

Hazır DAC entegresi, op-amp veya shift register kullanmadan, yalnızca **%1 mavi metal film dirençlerle (çift kanal 8-bit R-2R merdiveni)** kurulan ve **Raspberry Pi 4 HAT (65×56 mm)** olarak çalışan; **AA TECH ADS-1022B** dijital osiloskopta **yazı, 3D dönen savaş uçağı, görsel (PNG/JPG) ve video (MP4)** görüntüleyebilen vektör monitör projesi.

- **Windows 3D PCB & Osiloskop Simülatörü (Tek Dosya `.exe`):** [AeroScope256.exe (v1.0.0 Release)](https://github.com/ervinnasiri-99/AeroScope-256/releases/tag/v1.0.0)
- **KiCad DRC Sonucu:** **0 Hata, 0 Kopuk Pin** (`kicad-cli pcb drc`)
- **Ngspice-46 Doğrulaması:** MSB `01111111 → 10000000` geçişi `1.6243 V → 1.6301 V` monotonik, 5 ns kaymada yalnızca `44 mV` mikro sıçrama.

| 3D İzometrik Görünüm (Üst Yüz) | Ön Yüz (Renk Kodlu Dirençler) | Alt Yüz (RPi 4 40-Pin Soket + Pinout) |
| :---: | :---: | :---: |
| ![3D Iso](hardware/kicad/AeroScope256_HAT_3d_iso.png) | ![Top](hardware/kicad/AeroScope256_HAT_3d.png) | ![Back](hardware/kicad/AeroScope256_HAT_3d_back.png) |

---

## İçindekiler

1. [Hızlı Başlangıç (PC Simülatörü & RPi 4)](#1-hızlı-başlangıç)
2. [Malzeme Listesi (BOM) ve Net Maliyet Tablosu (2026)](#2-malzeme-listesi-bom-ve-net-maliyet-tablosu-2026)
3. [Delikli Pertinaks (Perfboard) Montaj ve Pin Tablosu](#3-delikli-pertinaks-perfboard-montaj-ve-pin-tablosu)
4. [Antalya'ya En Ucuz PCB Sipariş Rehberi (2026)](#4-antalyaya-en-ucuz-pcb-sipariş-rehberi-2026)
5. [Raspberry Pi 4 Headless (Ekransız) Kurulum Rehberi](#5-raspberry-pi-4-headless-ekransız-kurulum-rehberi)
6. [AA TECH ADS-1022B Atölye Ayar Rehberi (5 Dakika)](#6-aa-tech-ads-1022b-atölye-ayar-rehberi-5-dakika)
7. [Teknik Proje Raporu Taslağı (Mühendislik Analizi)](#7-teknik-proje-raporu-taslağı-mühendislik-analizi)

---

## 1. Hızlı Başlangıç

### Windows PC'de 3D Simülatörü Çalıştırma (Osiloskop Gerekmez)
- **En kolay yol:** [v1.0.0 Release sayfasından](https://github.com/ervinnasiri-99/AeroScope-256/releases/tag/v1.0.0) **`AeroScope256.exe`** dosyasını indirip çift tıklayın (%100 internetsiz çalışır).
- **Kaynak koddan çalıştırma:**
  ```powershell
  cd software
  py -3 -m pip install -r requirements.txt
  py -3 desktop_app.py
  ```

### Klasör Yapısı
- `software/` — C `/dev/gpiomem` paralel DAC sürücüsü (`dac_driver.c`), vektör motoru (`vector_engine.py`), PNG/MP4 dönüştürücü (`media_converter.py`), buton/LED kontrolcüsü (`button_controller.py`) ve 3D PCB + ADS-1022B simülatörlü Web/Masaüstü uygulaması.
- `hardware/kicad/` — 65×56 mm KiCad 10.0 PCB (`AeroScope256_HAT.kicad_pcb`), renk kodlu 3D `.wrl` direnç modelleri, elemanlı 3D `.glb` ve `.step` modelleri, 3D PNG render'ları.
- `hardware/gerbers/AeroScope256_HAT_Gerbers.zip` — Doğrudan Elektromall / SpiFab / Utronix'e yüklenebilir resmi KiCad Gerber + Drill paketi.

---

## 2. Malzeme Listesi (BOM) ve Net Maliyet Tablosu (2026)

- **Montaj Notu:** `J1` (2×20 uzun bacaklı dişi header) kartın **ALT yüzüne (`B.Cu`) aşağıya bakacak şekilde**, tüm diğer elemanlar **ÜST yüze (`F.Cu`)** takılır — RPi 4 ile sandviç olmaz!
- **Osiloskop Bağlantısı:** Mevcut kancalı ADS-1022B probları doğrudan `CH1 PROB (X_OUT/GND)` ve `CH2 PROB (Y_OUT/GND)` pinlerine takılır (BNC konnektör gerekmez).

| Ref | Malzeme | Değer / Özellik | Devredeki Adet | Önerilen Alım (Yedek + MSB Eşleştirme) | Yaklaşık Tutar (TL) |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `RX_R0..6`, `RY_R0..6` | Metal Film Direnç (1/4W, **%1**, Mavi) | **10 kΩ** (`R`) | 14 | 50 adet | ~30 TL |
| `RX_2R0..7`, `RX_T`, `RY_2R0..7`, `RY_T` | Metal Film Direnç (1/4W, **%1**, Mavi) | **20 kΩ** (`2R`) | 18 | 50 adet | ~30 TL |
| `RL1`, `RL2` | Karbon/Metal Film Direnç (1/4W) | **330 Ω** | 2 | 5 adet | ~5 TL |
| `CX1`, `CY1` | *(Opsiyonel)* Seramik Disk Kapasitör (50V) | **100 pF** (`101`) | 0–2 | 5 adet | ~10 TL |
| `SW1..SW3` | Tactile Push Buton (THT, 6×6 mm) | 4.3–5 mm yükseklik | 3 | 5 adet | ~10 TL |
| `D1`, `D2` | 3 mm LED (1 Kırmızı/Yeşil, 1 Mavi) | Standart THT | 2 | 4 adet | ~10 TL |
| `J1` | **2×20 (40-pin) Uzun Bacaklı / Yükseltici Dişi Header** | **11 mm gövde** (Direnc.net ~55 TL) | 1 | 2 adet (1 perfboard + 1 PCB) | ~110 TL |
| `J2_X`, `J2_Y` | 1×40 Erkek Pin Header (2.54 mm) | 2'şer pin kırıp takılır | 4 pin | 1 şerit (40'lı) | ~10 TL |
| Montaj | **M2.5 × 11 mm Pirinç Yükseltici + Vida/Somun** | 4 köşe HAT sabitleme | 4 | 4'lü set | ~40 TL |
| Prototip | **7×9 cm Delikli Pertinaks (Perfboard)** | 2.54 mm aralıklı (ilk prototip) | 1 | 1 adet | ~45 TL |
| Kargo | Yurt içi kargo (Direnc.net / Robotistan → Antalya) | Tek seferde tüm malzemeler | 1 | 1 | ~100 TL |

### Toplam Maliyet Özeti
- **Sadece Perfboard + Tüm Elektronik Parçalar:** **~350 – 400 TL**
- **5 Adet Endüstriyel PCB Dahil Tam Proje (Elektromall):** **~1.150 – 1.250 TL** *(2–3 arkadaş bölüşürseniz kişi başı **~400 – 600 TL**!)*

> **Not:** `CX1` ve `CY1` (`100 pF`) yuvalarını ilk testte **boş bırakın** (1.2 MHz keskin köşe performansı). Yalnızca ekranda anahtarlama paraziti görürseniz takın.

---

## 3. Delikli Pertinaks (Perfboard) Montaj ve Pin Tablosu

> **Hayatında ilk kez perfboard kullanacaksan:** Breadboard'dan farklı olarak perfboard'da delikler birbirine içeriden bağlı DEĞİLDİR. Elemanları **üst (yazısız) yüzden** takar, kartı ters çevirip **alt (bakır halkalı) yüzde** direnç bacaklarını yana bükerek lehimlersin. *(Tek istisna: `J1` 40-pin RPi header'ı alt yüzden takılıp üstten lehimlenir!)*

### 3.1. Görsel Perfboard Haritaları (7×9 cm — Amiral Battı Koordinatlı)

| Üst Yüz (Eleman Yerleştirme Haritası) | Alt Yüz (Lehim & Tel Köprü — Ayna Görüntüsü) |
| :---: | :---: |
| ![Perfboard Top](hardware/perfboard_top.png) | ![Perfboard Bottom](hardware/perfboard_bottom.png) |

### 3.2. İlk Kez Lehimleyecekler İçin 4 Altın Kural (%100 Jumper Kablolu)
1. **Her Bağlantıyı Yalıtımlı Jumper Kabloyla Yap:** Lehim köprüsü veya bacak bükme derdi yok — tüm bağlantıları kısa yalıtımlı jumper kablolarla yap, teller üst üste geçse bile kısa devre olmaz! *(3D Simülatörde **`Perfboard (3D)`** sekmesinden tüm kabloları 360° görebilirsin.)*
2. **2–3 Saniye Kuralı:** Havyayı hem bakır halkaya hem bacağa 2 sn değdir, sonra lehimi ver; parlak küçük koni gibi olmalı (mat top = soğuk lehim).
3. **Kısadan Uzuna Sırayla:** Önce dirençler → sonra butonlar & LED'ler (`uzun bacak = +`) → en son pin header'lar, alt yüzden `J1` ve jumper kablolar!
4. **Güç Vermeden Multimetre BİP Testi:** RPi 4'ü takmadan önce `3.3V / 5V` ile `GND` arasında kısa devre (bip) olmadığını mutlaka kontrol et!

### 3.3. Lehimlemeden Önce: Multimetre ile MSB Direnç Eşleştirme (5 Dakika)
8-bit R-2R DAC'ın üst 3 biti (**Bit 7, Bit 6, Bit 5**) çıkış geriliminin %87,5'ini belirler. Monte Carlo stres testimizde eşleştirmesiz %1 dirençlerde monotoniklik %78,8 iken, üst 3 biti multimetreyle `%0,2` civarına eşleştirince **monotoniklik %100,0** (Max DNL = `0.43 LSB`) çıkmaktadır:
1. `10 kΩ` dirençlerden `10.00 kΩ`'a en yakın 6 tanesini **X ve Y'nin MSB (Bit 7, 6, 5)** arasına ayırın.
2. `20 kΩ` dirençlerden `20.00 kΩ`'a en yakın 6 tanesini **X ve Y'nin Bit 7, 6, 5** bacaklarına ayırın.

### 3.2. Tek Kanal 8-Bit R-2R Merdiven Şeması
```text
GND ──[20k]──┬──[10k]──┬──[10k]──┬──[10k]──┬──[10k]──┬──[10k]──┬──[10k]──┬──[10k]──┬──> ÇIKIŞ (X_OUT / Y_OUT)
             │         │         │         │         │         │         │         │
           [20k]     [20k]     [20k]     [20k]     [20k]     [20k]     [20k]     [20k]      ├──[100pF]── GND
             │         │         │         │         │         │         │         │        (opsiyonel filtre)
            b0        b1        b2        b3        b4        b5        b6        b7
           (LSB)                                                                 (MSB)
```

### 3.3. Raspberry Pi 4 Fiziksel Pin Bağlantı Tablosu

| X-Ekseni (CH1) | BCM GPIO | Fiziksel Pin | | Y-Ekseni (CH2) | BCM GPIO | Fiziksel Pin |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `X0` (LSB) | GPIO 4 | **Pin 7** | | `Y0` (LSB) | GPIO 12 | **Pin 32** |
| `X1` | GPIO 5 | **Pin 29** | | `Y1` | GPIO 13 | **Pin 33** |
| `X2` | GPIO 6 | **Pin 31** | | `Y2` | GPIO 16 | **Pin 36** |
| `X3` | GPIO 7 | **Pin 26** | | `Y3` | GPIO 17 | **Pin 11** |
| `X4` | GPIO 8 | **Pin 24** | | `Y4` | GPIO 18 | **Pin 12** |
| `X5` | GPIO 9 | **Pin 21** | | `Y5` | GPIO 19 | **Pin 35** |
| `X6` | GPIO 10 | **Pin 19** | | `Y6` | GPIO 20 | **Pin 38** |
| `X7` (MSB) | GPIO 11 | **Pin 23** | | `Y7` (MSB) | GPIO 21 | **Pin 40** |

| Buton / LED / GND | BCM GPIO | Fiziksel Pin | Bağlantı |
| :--- | :---: | :---: | :--- |
| `SW1` (Sonraki Mod) | GPIO 22 | **Pin 15** | Pin 15 ↔ Buton ↔ `GND` |
| `SW2` (Oynat/Duraklat) | GPIO 23 | **Pin 16** | Pin 16 ↔ Buton ↔ `GND` |
| `SW3` (Kalibrasyon) | GPIO 24 | **Pin 18** | Pin 18 ↔ Buton ↔ `GND` |
| `D1` (Aktif LED) | GPIO 25 | **Pin 22** | Pin 22 → `330 Ω` → LED(+) / LED(−) → `GND` |
| `D2` (Hazır LED) | GPIO 26 | **Pin 37** | Pin 37 → `330 Ω` → LED(+) / LED(−) → `GND` |
| **Ortak Şase (GND)** | — | **Pin 6, 9, 14, 20, 25, 30, 34, 39** | Kalın ortak şase hattı |

### 3.4. Evde Osiloskop Olmadan Multimetre Doğrulaması
Web arayüzündeki **Multimetre DC Testi** butonlarına basıp `X_OUT` ve `Y_OUT` pinlerini DC Volt (20V) kademesinde ölçün:
- `0%` → **0.00 V** | `25%` → **0.83 V** | `50%` → **1.65 V** | `75%` → **2.48 V** | `100%` → **3.29 V**

---

## 4. Antalya'ya En Ucuz PCB Sipariş Rehberi (2026)

> **2026 Gümrük Uyarısı:** Şubat 2026'da 30 Euro bireysel gümrük muafiyeti kaldırıldığı için JLCPCB/PCBWay'den doğrudan bireysel sipariş vermek ~7.500 TL+ müşavirlik/ardiye masrafı doğurur. Gümrük & KDV dahil yerli aracıları kullanın.

- **Yüklenecek Dosya:** `hardware/gerbers/AeroScope256_HAT_Gerbers.zip`
- **Sipariş Ayarları:** `2 Katman`, `65 × 56 mm`, `5 Adet`, `1.6 mm FR-4`, `1 oz`, `HASL`, `Yeşil Maske`, `Beyaz Serigrafi`, `Stencil: Hayır`

| Firma | Adet & Boyut | Toplam (Antalya Teslim) | Süre |
| :--- | :---: | :---: | :---: |
| **Elektromall** (`elektromall.com.tr/pcb-fiyat-hesaplama`) | 5 adet, 65×56 mm | **~750 – 850 TL** *(En ucuz)* | 10–20 gün |
| **SpiFab** (`spifab.com/pcb-fiyat`) | 5 adet, 65×56 mm | **~1.180 TL** *(Her şey dahil)* | 2–3 hafta |
| **Utronix** (`u-tronix.com/pcb-siparis-ver`) | 10 adet, 65×56 mm | **~1.150 – 1.350 TL** | **7–12 iş günü** *(En hızlı)* |

---

## 5. Raspberry Pi 4 Headless (Ekransız) Kurulum Rehberi

Okulda **hiç monitör, klavye veya fareye ihtiyaç duymadan** çalışır:

1. **Raspberry Pi Imager** ile SD karta **Raspberry Pi OS Lite (64-bit)** yazdırın.
2. Dişli ayarlarından (**Edit Settings**):
   - **Hostname:** `aeroscope`
   - **SSH:** Açık (parolalı giriş)
   - **Wi-Fi:** Ev Wi-Fi'si (veya okulda açacağınız telefon Hotspot SSID + şifresi), Ülke: `TR`
3. RPi 4'ü güç verip açın, 30 saniye sonra PC'den SSH ile bağlanıp tek seferde kurun:
   ```bash
   ssh pi@aeroscope.local
   sudo apt-get update && sudo apt-get install -y git
   git clone https://github.com/ervinnasiri-99/AeroScope-256.git
   cd AeroScope-256/software
   bash install_rpi.sh
   ```
4. **Okulda Kullanım:** Powerbank / 5V USB-C takın → ~15 saniyede `aeroscope256.service` otomatik başlar ve **3D dönen uçak** ekranda belirir!
   - **İnternetsiz:** Karttaki `SW1 / SW2 / SW3` butonlarıyla mod değiştirin.
   - **Telefonla canlı kontrol:** Telefon Hotspot'unu açıp tarayıcıdan `http://aeroscope.local:5000` adresine girin; anında yazı, PNG veya MP4 gönderin!

---

## 6. AA TECH ADS-1022B Atölye Ayar Rehberi (5 Dakika)

> **UYARI:** Kesinlikle **`AUTO`** tuşuna basmayın! (`AUTO` X-Y modundan çıkar.)

1. **Problar:** Her iki probu **`1X`** konumuna alın. `CH1` (Sarı) → `X_OUT / GND`, `CH2` (Mavi) → `Y_OUT / GND`.
2. **Kanallar:** `CH1` ve `CH2` → **Coupling: `DC`**, **Probe: `1X`**, **BW Limit: `OFF`**, **VOLTS/DIV: `500 mV/div`** (her iki kanal birebir aynı!).
3. **X-Y & Nokta Modu:** **`DISPLAY`** → **`Format: XY`** → **`Type: Dots`** *(harfler arası geçiş çizgisini yok eder!)* → `Persistence: OFF` veya `1s`.
4. **Hizalama:** Karttaki `SW3 (Kalibrasyon)` butonuna basıp `CH1/CH2 POSITION` düğmeleriyle kare ve daireyi ortalayın.
5. **Zaman Tabanı:** `SEC/DIV` → **`1.00 ms/div`** veya **`2.50 ms/div`**.

---

## 7. Teknik Proje Raporu Taslağı (Mühendislik Analizi)

### Neden 2048×2048 (11-Bit) Yerine 8-Bit (256×256) ve 0 Entegre?
1. **Osiloskop ADC Limiti:** AA TECH ADS-1022B'nin dahili dikey ADC çözünürlüğü **8-bit ($2^8 = 256$ seviye)** olduğundan 11-bit sinyal verilse dahi giriş 8-bit'e nicemlenir.
2. **Ayrık Direnç Fiziği:** Bir $N$-bit R-2R merdiveninin monoton çalışması için direnç toleransı $\pm \frac{1}{2^{N+1}}$ değerinden iyi olmalıdır (11-bit için `%0,024` gerekirken 8-bit için MSB eşleştirilmiş `%1` metal film dirençler idealdir).
3. **Op-Amp'sız (0-IC) Thevenin Tasarımı:**
   - Çıkış Gerilimi: $V_{\text{out}} = 3.3\text{ V} \cdot \frac{D}{256}$ (`0 V – 3.29 V`)
   - Thevenin Çıkış Empedansı: $R_{\text{th}} = R = 10\text{ k}\Omega$ (tüm bit kombinasyonlarında sabit)
   - ADS-1022B `1 MΩ` giriş empedansıyla yükleme kaybı yalnızca `%0,99`; RPi 4 GPIO akımı pin başına `<0.33 mA` (tamamen güvenli).
   - `100 pF` opsiyonel kapasitörsüz (`18 pF` prob kapasitansıyla) yerleşme süresi `0.83 µs` → `~1.2 MHz`'e kadar keskin vektör çizimi.

### Test ve Doğrulama Tablosu (Atölye Ölçüm Formu)

| Dijital Değer ($D$) | İkilik (Binary) | Teorik ($3.3 \times D/256$) | Ölçülen $V_X$ (V) | Ölçülen $V_Y$ (V) |
| :---: | :---: | :---: | :---: | :---: |
| `0` | `00000000` | 0.00 V | | |
| `64` | `01000000` | 0.83 V | | |
| `128` | `10000000` | 1.65 V | | |
| `192` | `11000000` | 2.48 V | | |
| `255` | `11111111` | 3.29 V | | |
