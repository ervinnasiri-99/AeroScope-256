# AA TECH ADS-1022B — Okul Atölyesi Hızlı Kurulum Rehberi (5 Dakika)

Bu rehber, Aksu Uçak Bakım MTAL atölyesindeki **AA TECH ADS-1022B** dijital osiloskopta **AeroScope-256** görüntüsünü ilk seferde pürüzsüz almanız için adım adım hazırlanmıştır.

---

## 1. Prob Bağlantıları

1. Her iki osiloskop probunun üzerindeki anahtarı **`1X`** konumuna alın *(10X'te kalırsa voltaj 10 kat küçük görünür, sadece V/div ayarını 50 mV/div yapmanız gerekir)*.
2. **CH1 (Sarı Prob — X Ekseni):**
   - Kancayı karttaki **`X_OUT`** pinine takın.
   - Timsah klipsi **`GND`** pinine takın.
3. **CH2 (Mavi Prob — Y Ekseni):**
   - Kancayı karttaki **`Y_OUT`** pinine takın.
   - Timsah klipsi **`GND`** pinine takın *(CH1 GND bağlıysa ikincisi opsiyoneldir ama paraziti azaltır)*.

---

## 2. AA TECH ADS-1022B Ön Panel Ayarları

> **UYARI:** Kesinlikle **`AUTO`** tuşuna basmayın! `AUTO` tuşu X-Y modundan çıkarıp normal zaman eksenine döner.

1. **Kanalları Açın:**
   - `CH1` tuşuna basın → **Coupling: `DC`**, **Probe: `1X`**, **BW Limit: `OFF`**.
   - `CH1` **VOLTS/DIV** düğmesini **`500 mV/div`** (veya `1.00 V/div`) yapın.
   - `CH2` tuşuna basın → **Coupling: `DC`**, **Probe: `1X`**, **BW Limit: `OFF`**.
   - `CH2` **VOLTS/DIV** düğmesini `CH1` ile **birebir aynı** (`500 mV/div`) yapın.
2. **X-Y Moduna Geçin:**
   - Üst menüden **`DISPLAY`** tuşuna basın.
   - Sağdaki ekran tuşlarından **`Format`** → **`XY`** seçin.
3. **Nokta Modunu Açın (Çok Önemli!):**
   - Aynı `DISPLAY` menüsünde **`Type`** → **`Dots`** (Nokta) seçin.
   - *Neden?* Harfler ve ayrı şekiller arasında geri dönüş (retrace) çizgisi çıkmadan tertemiz görüntü verir!
   - **Persistence (İz Kalıcılığı):** `OFF` veya `1s` (video/3D uçak için `OFF`, sabit yazı için `1s` çok güzel durur).
4. **Hizalama (5 Saniye):**
   - Karttaki **3. butona (`Kalibrasyon`)** basın — ekranda kare + daire + artı işareti çıkacak.
   - `CH1 POSITION` ile görüntüyü yatayda ortalayın.
   - `CH2 POSITION` ile görüntüyü dikeyde ortalayın.
   - Kare tam kare, daire tam yuvarlak olduğunda ayar tamamdır!
5. **Zaman Tabanı (`HORIZONTAL`):**
   - `SEC/DIV` düğmesini **`1.00 ms/div`** veya **`2.50 ms/div`** konumuna getirin (bir yakalama penceresinde tüm karenin tamamı çizilsin).

---

## 3. Sorun Giderme (Okulda Hızlı Kontrol)

| Belirti | Sebep | Çözüm |
| :--- | :--- | :--- |
| Görüntü sadece yatay veya dikey tek çizgi | `CH1` veya `CH2` kapalı ya da prob çıkmış | İki kanalın da ışığının yandığını ve probun `1X` olduğunu kontrol et |
| Harfler birbirine çapraz çizgilerle bağlı | `DISPLAY → Type` ayarı `Vectors` kalmış | `DISPLAY → Type → Dots` seç |
| Görüntü çok küçük / köşede | `VOLTS/DIV` çok büyük veya `POSITION` kayık | `500 mV/div` yap, `CH1/CH2 POSITION` ile ortala |
| Kare basık / elips görünüyor | `CH1` ve `CH2` `VOLTS/DIV` değerleri farklı | İkisini de aynı değere (`500 mV/div`) getir |
| Görüntü titriyor veya yarım kalıyor | `SEC/DIV` çok hızlı (`10 µs` gibi) | `SEC/DIV`'i `1 ms` – `5 ms` aralığına büyüt |
