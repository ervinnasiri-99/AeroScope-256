# AeroScope-256 — Sıfırdan Delikli Pertinaks (Perfboard) Lehimleme Rehberi

Hayatında hiç **delikli pertinaks (perfboard)** ile çalışmadıysan hiç endişelenme — bu rehber seni sıfırdan alıp tek seferde çalışan bir devreye ulaştırır!

---

## 1. Perfboard Nedir? Breadboard'dan Farkı Ne?

- **Breadboard'da** delikler içeriden birbirine metal raylarla bağlıdır; parçaları sadece takarsın.
- **Perfboard'da (delikli pertinaks)** her delik **tek başına bağımsızdır**, yanındaki deliğe bağlı DEĞİLDİR! Bağlantıları alttaki bakır halkalara lehim ve tel/bacak bükerek sen yaparsın.
- **İki yüzü vardır:**
  - **Üst Yüz (Mat / Yazısız):** Tüm elemanları (direnç, buton, LED, prob pinleri) bu yüzden deliklere sokarsın. *(İstisna: `J1` 40-pin RPi header'ı alt yüzden takılır!)*
  - **Alt Yüz (Parlak Bakır Halkalı):** Kartı ters çevirip lehimi bu yüzdeki bakır halkalara yaparsın.

---

## 2. Görsel Yerleştirme ve Lehim Haritaları (7×9 cm Perfboard)

### Üst Yüz — Eleman Yerleştirme Haritası (`A..V` × `1..28`)
![Perfboard Ust Yuz](perfboard_top.png)

### Alt Yüz — Lehim & Tel Köprü Haritası *(Kartı ters çevirdiğindeki birebir ayna görüntüsü!)*
![Perfboard Alt Yuz](perfboard_bottom.png)

---

## 3. İlk Kez Lehimleyecekler İçin 4 Altın Kural (%100 Jumper Kablolu)

1. **Her Bağlantıyı Yalıtımlı Jumper Kabloyla Yap (En Kolay Yöntem!):** Lehim köprüsü veya bacak bükme ile uğraşmana gerek yok — her düğüm arasını kısa **yalıtımlı jumper / zil teli** kesip uçlarını soyarak iki delik arasına lehimle! Yalıtımlı olduğu için teller üst üste geçse bile **asla kısa devre olmaz**! *(3D Simülatörde **Perfboard (3D)** butonuna basıp her bir jumper kablonun nereye gittiğini 360° döndürerek görebilirsin!)*
2. **Önce Isıt, Sonra Lehim Ver (2–3 Saniye Kuralı):** Havyanın ucunu aynı anda hem bakır halkaya hem eleman bacağına 2 saniye değdir, sonra lehim telini bacağa dokundur. Lehim parlak küçük bir **yanardağ konisi** gibi yayılmalı (mat top gibi duruyorsa "soğuk lehimdir", tekrar ısıt!).
3. **Kısadan Uzuna Doğru Lehimle:** Önce en alçak elemanları (dirençler) takıp lehimle, sonra butonlar, sonra LED'ler, en son uzun pin header'lar ve jumper kablolar!
4. **Gücü Vermeden Önce Multimetre BİP Testi:** Her şey bitince RPi 4'ü takmadan önce multimetreyi **kısa devre (bip/diyot)** moduna alıp `Pin 1 (3.3V)` / `Pin 2 (5V)` ile `GND` arasında bip sesi OLMADIĞINI doğrula!

---

## 4. Adım Adım 7 Aşamalı Montaj

1. **Multimetre ile MSB Direnç Seçimi (5 dk):** `10 kΩ` ve `20 kΩ` %1 direnç paketinden `10.00 kΩ` ve `20.00 kΩ`'a en yakın 6'şar tanesini ayır; bunları haritada `*` işaretli **`X5*, X6*, X7*` ve `Y5*, Y6*, Y7*`** yerlerine tak.
2. **Dirençleri Tak & Lehimle:** Haritadaki koordinatlara (`F2–I2` ... `F18–I18` dikey `20 kΩ`, `J4–J6` ... `K14–K16` yatay `10 kΩ`, `T20–T22` ve `T24–T26` `330 Ω`) tak. Alt tarafta `I`–`J`–`K` ve `Q`–`R`–`S` düğümlerini **direncin kendi bacağını bükerek** birleştir!
3. **LED'ler ve Butonlar:** `D1` ve `D2` LED'lerinin **uzun bacağı (+) Anot** `330 Ω` dirence, **kısa bacağı (−) Katot** `GND`'ye gider. `SW1/SW2/SW3` butonlarını `U` satırına yerleştir.
4. **Prob Pinleri (`CH1 PROB`, `CH2 PROB`):** 1×40 erkek header'dan 2'şer pin kırıp `I24–J24` (CH1) ve `Q24–R24` (CH2) deliklerine üstten takıp alttan lehimle.
5. **`J1` 2×20 Header (DİKKAT — ALT YÜZDEN!):** `J1` dişi soketi **alt yüzden (bakır halkalı taraftan)** `B3..C22` deliklerine geçirip **üst yüzden** lehimle! (Böylece RPi 4'e taktığında butonlar ve prob pinleri üstte açıkta kalır.)
6. **Ortak Şase (Yeşil GND Hattı):** Alt yüz haritasındaki yeşil çizgi boyunca tek damarlı bakır telle tüm `GND` noktalarını birleştir.
7. **Jumper Teller (`X0..X7` ve `Y0..Y7`):** Aşağıdaki pin tablosuna göre yalıtımlı ince jumper tellerle `J1` pinlerini direnç girişlerine lehimle.

---

## 5. Raspberry Pi 4 Fiziksel Pin Bağlantı Tablosu

| X-Ekseni (CH1) | BCM GPIO | RPi Fiziksel Pin | Perfboard Deliği | | Y-Ekseni (CH2) | BCM GPIO | RPi Fiziksel Pin | Perfboard Deliği |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `X0` (LSB) | GPIO 4 | **Pin 7** | `F4` | | `Y0` (LSB) | GPIO 12 | **Pin 32** | `N4` |
| `X1` | GPIO 5 | **Pin 29** | `F6` | | `Y1` | GPIO 13 | **Pin 33** | `N6` |
| `X2` | GPIO 6 | **Pin 31** | `F8` | | `Y2` | GPIO 16 | **Pin 36** | `N8` |
| `X3` | GPIO 7 | **Pin 26** | `F10` | | `Y3` | GPIO 17 | **Pin 11** | `N10` |
| `X4` | GPIO 8 | **Pin 24** | `F12` | | `Y4` | GPIO 18 | **Pin 12** | `N12` |
| `X5*` | GPIO 9 | **Pin 21** | `F14` | | `Y5*` | GPIO 19 | **Pin 35** | `N14` |
| `X6*` | GPIO 10 | **Pin 19** | `F16` | | `Y6*` | GPIO 20 | **Pin 38** | `N16` |
| `X7*` (MSB) | GPIO 11 | **Pin 23** | `F18` | | `Y7*` (MSB) | GPIO 21 | **Pin 40** | `N18` |

---

## 6. Evde Multimetre ile Doğrulama (Okula Gitmeden Önce!)

Web arayüzünden **Multimetre DC Testi** butonlarına basıp `X_OUT (I24)` ve `Y_OUT (Q24)` pinlerini `GND`'ye göre DC Volt (20V) kademesinde ölçün:
- `0%` → **0.00 V** | `25%` → **0.83 V** | `50%` → **1.65 V** | `75%` → **2.48 V** | `100%` → **3.29 V**
