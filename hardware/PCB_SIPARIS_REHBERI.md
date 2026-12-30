# AeroScope-256 — Antalya'ya En Ucuz PCB Sipariş Rehberi (2026)

> **ÖNEMLİ (2026 Gümrük Uyarısı):** Şubat 2026'da Türkiye'de 30 Euro bireysel gümrük muafiyeti kaldırıldığı için JLCPCB veya PCBWay'den doğrudan Çin'den bireysel sipariş vermek gümrükte müşavirlik/ardiye masrafı (~7.500 TL+) doğurmaktadır. Bu yüzden gümrük ve KDV'yi kendisi halleden **yerli PCB aracılarını** kullanın.

---

## 1. Hazır Gerber Dosyası

Sipariş vereceğiniz dosya:
- `hardware/gerbers/AeroScope256_HAT_Gerbers.zip`
- **Kart Boyutu:** `65 mm × 56 mm` (Standart Raspberry Pi HAT — tüm firmalarda en ucuz `≤100×100 mm` tarifesine girer!)

---

## 2. Antalya'ya En Ucuz 3 Yerli Seçenek

| Firma | Adet & Boyut | Tahmini Toplam (Antalya Teslim) | Süre | Not |
| :--- | :---: | :---: | :---: | :--- |
| **Elektromall** (`elektromall.com.tr/pcb-fiyat-hesaplama`) | 5 adet, 65×56 mm, 2 katman | **~750 – 850 TL** (\$10 + KDV + yurt içi kargo) | 10–20 gün | En ucuz seçenek; havale/EFT'de %3 indirim |
| **SpiFab** (`spifab.com/pcb-fiyat`) | 5 adet, 65×56 mm, 2 katman | **~1.180 TL** (her şey dahil + e-Fatura) | 2–3 hafta | Perşembe 23:59 toplu çıkış, iade garantili |
| **Utronix** (`u-tronix.com/pcb-siparis-ver`) | 10 adet, 65×56 mm, 2 katman | **~1.150 – 1.350 TL** (\$14.90 + KDV/kargo) | **7–12 iş günü** | En hızlı teslimat |

---

## 3. Sipariş Formunda Seçilecek Ayarlar

Gerber ZIP dosyasını yükledikten sonra aşağıdaki ayarları aynen seçin (hepsi en ucuz standart seçeneklerdir):

- **Katman Sayısı (Layers):** `2`
- **Boyut (Dimensions):** `65 mm × 56 mm`
- **Adet (Quantity):** `5`
- **Kalınlık (PCB Thickness):** `1.6 mm`
- **Malzeme (Material):** `FR-4`
- **Bakır Kalınlığı (Copper Weight):** `1 oz`
- **Yüzey Kaplama (Surface Finish):** `HASL (with lead)` *(en ucuz)*
- **Lehim Maskesi Rengi (Solder Mask):** `Yeşil (Green)` *(en ucuz ve en hızlı; isterseniz siyah/mavi de aynı fiyata gelebilir)*
- **Serigrafi Rengi (Silkscreen):** `Beyaz (White)`
- **Panelize / Stencil:** `Hayır (Tekli kart, Stencil yok — tamamen THT!)`
