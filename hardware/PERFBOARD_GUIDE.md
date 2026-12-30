# AeroScope-256 — Delikli Pertinaks (Perfboard) Montaj Rehberi

Bu rehber, büyük breadboard kullanmadan doğrudan **7×9 cm delikli pertinaks (perfboard)** üzerine sıfır entegreli çift 8-bit R-2R DAC prototipini temiz ve hatasız lehimlemenizi sağlar.

---

## 1. Lehimlemeden Önce: Multimetre ile Direnç Eşleştirme (5 Dakika)

8-bit R-2R DAC'ın en yüksek 3 biti (**Bit 7 MSB, Bit 6, Bit 5**) çıkış geriliminin %87,5'ini belirler. Standart %1 direnç paketinden multimetrenin **Ω (20k / 200k)** kademesiyle en yakın değerleri ayırın:

1. `10 kΩ` dirençleri ölçün → `10.00 kΩ` değerine en yakın 6 tanesini **X ve Y'nin MSB (Bit 7, 6, 5)** arasına ayırın.
2. `20 kΩ` dirençleri ölçün → `20.00 kΩ` değerine en yakın 6 tanesini **X ve Y'nin Bit 7, 6, 5** bacaklarına ayırın.
3. Kalanları alt bitlere (`Bit 4 → Bit 0`) sırayla yerleştirin.

> Bu 5 dakikalık seçim sayesinde %1'lik ucuz dirençlerle neredeyse **%0,2 hassasiyetli** bir DAC elde edersiniz!

---

## 2. Tek Kanal 8-Bit R-2R Merdiven Şeması

Her iki kanal (X ve Y) birebir aynı şemadır:

```text
GND ──[20k]──┬──[10k]──┬──[10k]──┬──[10k]──┬──[10k]──┬──[10k]──┬──[10k]──┬──[10k]──┬──> ÇIKIŞ (X_OUT / Y_OUT)
             │         │         │         │         │         │         │         │
           [20k]     [20k]     [20k]     [20k]     [20k]     [20k]     [20k]     [20k]      ├──[100pF]── GND
             │         │         │         │         │         │         │         │        (opsiyonel filtre)
            b0        b1        b2        b3        b4        b5        b6        b7
           (LSB)                                                                 (MSB)
```

- **Toplam direnç (tek kanal):** 7 adet `10 kΩ` (yatay omurga) + 9 adet `20 kΩ` (8 bit bacağı + 1 adet b0→GND sonlandırma).
- **Çıkış gerilimi:** $V_{\text{out}} = 3.3\text{ V} \times \frac{\text{Değer}}{256}$ (`0 V` ile `3.287 V` arası).

---

## 3. Raspberry Pi 4 Fiziksel Pin Bağlantı Tablosu

**DİKKAT:** Raspberry Pi 4'te `BCM` numarası ile **fiziksel pin numarası** farklıdır! Lehimlerken aşağıdaki **Fiziksel Pin** sütununu takip edin:

### X-Ekseni (CH1) — 8-Bit
| Bit | Ağırlık | BCM GPIO | RPi Fiziksel Pin |
| :---: | :---: | :---: | :---: |
| `X0` (LSB) | $1/256$ | GPIO 4 | **Pin 7** |
| `X1` | $1/128$ | GPIO 5 | **Pin 29** |
| `X2` | $1/64$ | GPIO 6 | **Pin 31** |
| `X3` | $1/32$ | GPIO 7 | **Pin 26** |
| `X4` | $1/16$ | GPIO 8 | **Pin 24** |
| `X5` | $1/8$ | GPIO 9 | **Pin 21** |
| `X6` | $1/4$ | GPIO 10 | **Pin 19** |
| `X7` (MSB) | $1/2$ | GPIO 11 | **Pin 23** |

### Y-Ekseni (CH2) — 8-Bit
| Bit | Ağırlık | BCM GPIO | RPi Fiziksel Pin |
| :---: | :---: | :---: | :---: |
| `Y0` (LSB) | $1/256$ | GPIO 12 | **Pin 32** |
| `Y1` | $1/128$ | GPIO 13 | **Pin 33** |
| `Y2` | $1/64$ | GPIO 16 | **Pin 36** |
| `Y3` | $1/32$ | GPIO 17 | **Pin 11** |
| `Y4` | $1/16$ | GPIO 18 | **Pin 12** |
| `Y5` | $1/8$ | GPIO 19 | **Pin 35** |
| `Y6` | $1/4$ | GPIO 20 | **Pin 38** |
| `Y7` (MSB) | $1/2$ | GPIO 21 | **Pin 40** |

### Butonlar, LED'ler ve Şase (GND)
| Fonksiyon | BCM GPIO | RPi Fiziksel Pin | Bağlantı |
| :--- | :---: | :---: | :--- |
| `SW1` (Sonraki Mod) | GPIO 22 | **Pin 15** | Butonun bir ucu Pin 15, diğer ucu `GND` |
| `SW2` (Oynat/Duraklat) | GPIO 23 | **Pin 16** | Butonun bir ucu Pin 16, diğer ucu `GND` |
| `SW3` (Kalibrasyon) | GPIO 24 | **Pin 18** | Butonun bir ucu Pin 18, diğer ucu `GND` |
| `D1` (Aktif LED) | GPIO 25 | **Pin 22** | Pin 22 → `330 Ω` → LED Anot (+), Katot (−) → `GND` |
| `D2` (Hazır LED) | GPIO 26 | **Pin 37** | Pin 37 → `330 Ω` → LED Anot (+), Katot (−) → `GND` |
| **Ortak Şase (GND)** | — | **Pin 6, 9, 14, 20, 25, 30, 34, 39** | En az 2–3 GND pinini kalın bir bakır telle birleştirin |

---

## 4. Evde Osiloskop Olmadan Multimetre ile Doğrulama

Okula gitmeden önce devrenin %100 çalıştığını evde bir multimetreyle test edebilirsiniz:

1. RPi 4'ü açın ve Web arayüzünden **4. Multimetre R-2R Test Modu** bölümüne gidin.
2. Multimetreyi **DC Volt (20V)** kademesine alın; siyah probu `GND`'ye, kırmızı probu sırayla `X_OUT` ve `Y_OUT` pinlerine değdirin.
3. Ekrandaki butonlara basıp değerleri kontrol edin:
   - `0%` → **0.00 V** (±0.02 V)
   - `25%` → **0.83 V** (±0.03 V)
   - `50%` → **1.65 V** (±0.03 V)
   - `75%` → **2.48 V** (±0.03 V)
   - `100%` → **3.29 V** (±0.05 V)

Bu 5 basamak doğruysa devreniz okulda **AA TECH ADS-1022B**'ye bağlandığı an ilk denemede çalışacaktır!
