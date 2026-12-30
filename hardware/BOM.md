# AeroScope-256 — Malzeme Listesi (BOM) ve Net Maliyet Tablosu (2026)

**Devre Tipi:** Sıfır Entegreli (0-IC) Çift Kanal 8-bit R-2R DAC Raspberry Pi 4 HAT  
**Montaj:** `J1` (2×20 uzun bacaklı dişi header) **ALT yüzde (`B.Cu`)**, tüm diğer elemanlar **ÜST yüzde (`F.Cu`)** — RPi 4 ile sandviç olmaz!  
**Osiloskop Bağlantısı:** Mevcut kancalı ADS-1022B probları doğrudan `J2_X` (CH1) ve `J2_Y` (CH2) pinlerine takılır (BNC konnektör gerekmez).

---

## 1. Elektronik Malzemeler (Direnc.net / Robotistan — Tek Sepet)

| Ref | Malzeme | Değer / Özellik | Devredeki Adet | Önerilen Alım (Yedek + MSB Eşleştirme) | Yaklaşık Tutar (TL) |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `RX_R0..6`, `RY_R0..6` | Metal Film Direnç (1/4W, **%1**, Mavi) | **10 kΩ** (`R`) | 14 | 50 adet | ~30 TL |
| `RX_2R0..7`, `RX_T`, `RY_2R0..7`, `RY_T` | Metal Film Direnç (1/4W, **%1**, Mavi) | **20 kΩ** (`2R`) | 18 | 50 adet | ~30 TL |
| `RL1`, `RL2` | Karbon/Metal Film Direnç (1/4W) | **330 Ω** | 2 | 5 adet | ~5 TL |
| `CX1`, `CY1` | *(Opsiyonel)* Seramik Disk Kapasitör (50V) | **100 pF** (`101`) | 0–2 | 5 adet | ~10 TL |
| `SW1..SW3` | Tactile Push Buton (THT, 6×6 mm) | 4.3–5 mm yükseklik | 3 | 5 adet | ~10 TL |
| `D1`, `D2` | 3 mm LED (1 Kırmızı/Yeşil, 1 Mavi) | Standart THT | 2 | 4 adet | ~10 TL |
| `J1` | **2×20 (40-pin) Uzun Bacaklı / Yükseltici Dişi Header** | **11 mm gövde** (Direnc.net: ~55 TL) | 1 | 2 adet (1 perfboard + 1 PCB) | ~110 TL |
| `J2_X`, `J2_Y` | 1×40 Erkek Pin Header (2.54 mm) | 2'şer pin kırıp takılır | 4 pin | 1 şerit (40'lı) | ~10 TL |
| Montaj | **M2.5 × 11 mm Pirinç Yükseltici + Vida/Somun** | 4 köşe HAT sabitleme | 4 | 4'lü set | ~40 TL |
| Prototip | **7×9 cm Delikli Pertinaks (Perfboard)** | 2.54 mm aralıklı (ilk prototip) | 1 | 1 adet | ~45 TL |
| Kargo | Yurt içi kargo (Direnc.net / Robotistan → Antalya) | Tek seferde tüm malzemeler | 1 | 1 | ~100 TL |

### Elektronik Malzeme Ara Toplamı: **~400 TL** *(1 adet 2×20 header alırsanız ~345 TL)*

---

## 2. PCB Baskı Maliyeti (Antalya Teslim — Gümrük & KDV Dahil)

| Firma | Adet & Boyut | Toplam Tutar | Süre |
| :--- | :---: | :---: | :---: |
| **Elektromall** *(En Ucuz)* | 5 adet, 65×56 mm, 2 katman | **~750 – 850 TL** | 10–20 gün |
| **SpiFab** | 5 adet, 65×56 mm, 2 katman | **~1.180 TL** | 2–3 hafta |
| **Utronix** *(En Hızlı)* | 10 adet, 65×56 mm, 2 katman | **~1.150 – 1.350 TL** | 7–12 iş günü |

---

## 3. Genel Toplam Özeti

- **Sadece Perfboard ile Başlangıç (Hemen):** **~350 – 400 TL**
- **5 Adet Endüstriyel PCB Dahil Tam Proje (Elektromall):** **~1.150 – 1.250 TL**
  - *(2 kişi bölüşürseniz kişi başı **~600 TL**, 3 kişi bölüşürseniz kişi başı **~400 TL**!)*

> **Not:** `CX1` ve `CY1` (100 pF) yuvalarını ilk testte **boş bırakın** (1.2 MHz keskin köşe performansı). Yalnızca ekranda anahtarlama paraziti görürseniz takın.
