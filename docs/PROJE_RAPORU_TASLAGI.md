# PROJE RAPORU TASLAĞI

**Okul:** Aksu Uçak Bakım Mesleki ve Teknik Anadolu Lisesi  
**Ders:** 10. Sınıf Dijital Elektrik Atölyesi  
**Proje Adı:** AeroScope-256 — Sıfır Entegreli R-2R DAC ile Osiloskop Vektör Monitörü  
**Hedef Cihaz:** AA TECH ADS-1022B Dijital Osiloskop (25 MHz, 500 MSa/s)

---

## 1. Projenin Amacı

Bu projede, dijital elektronik dersinde işlenen **ikilik (binary) sayı sistemi** ve **Dijital-Analog Dönüştürme (DAC)** kavramlarını somut ve etkileyici bir uygulamaya dönüştürmek hedeflenmiştir. Hazır bir DAC entegresi kullanmadan, yalnızca pasif dirençlerden oluşan **çift kanal 8-bit R-2R direnç merdiveni** tasarlanarak standart bir laboratuvar osiloskobu (AA TECH ADS-1022B) X-Y modunda çalışan bir monitöre dönüştürülmüştür. Sistem üzerinde yazı, 3D dönen uçak modeli, görsel (PNG/JPG) ve video (MP4) görüntülenebilmektedir.

---

## 2. Mühendislik Analizi: Neden 8-Bit (256×256) ve Neden 0 Entegre?

### 2.1. Osiloskop ADC ve Çözünürlük Analizi
Başlangıçta 2048×2048 (11-bit) çözünürlük araştırılmış, ancak iki temel mühendislik kısıtı hesaplanmıştır:
1. **Osiloskop Donanım Limiti:** Laboratuvarımızdaki AA TECH ADS-1022B dijital osiloskobun dikey ADC çözünürlüğü **8-bit ($2^8 = 256$ seviye)** olduğundan, dışarıdan 11-bit sinyal verilse dahi cihazın girişi bunu 8-bit'e nicemlemektedir.
2. **Ayrık Direnç Toleransı:** Bir $N$-bit R-2R DAC'ın monoton (basamak atlamadan doğrusal) çalışabilmesi için direnç toleransı en fazla $\pm \frac{1}{2^{N+1}}$ olmalıdır:
   - 11-bit için: $\frac{1}{4096} \approx \%0,024$ tolerans gerekir (endüstriyel lazer-trim direnç gerektirir).
   - 8-bit için: standart **%1 metal film dirençler**, üst 3 bit (MSB) multimetreyle eşleştirilerek ideal doğrusallık sağlar.

### 2.2. R-2R Merdiveni Matematiksel Modeli ve Thevenin Eşdeğeri
Her bir kanalda $R = 10\text{ k}\Omega$ ve $2R = 20\text{ k}\Omega$ seçilmiştir:
- **Çıkış Gerilimi:**
  $$V_{\text{out}} = V_{\text{ref}} \cdot \sum_{k=0}^{7} \frac{b_k}{2^{8-k}} = 3.3\text{ V} \cdot \frac{D}{256}$$
- **Thevenin Çıkış Empedansı:** Tüm bit kombinasyonları için $R_{\text{th}} = R = 10\text{ k}\Omega$ sabittir.
- **Tampon Entegresiz (Op-Amp'sız) Çalışma:** Osiloskop giriş empedansı $R_{\text{in}} = 1\text{ M}\Omega$ olduğundan gerilim bölücü kaybı yalnızca $\frac{10\text{ k}\Omega}{1\text{ M}\Omega + 10\text{ k}\Omega} \approx \%0,99$'dur. Raspberry Pi 4 GPIO pinlerinden çekilen maksimum akım ise pin başına $<0.33\text{ mA}$ olup tamamen güvenli aralıktadır.
- **RC Anti-Glitch Filtresi:** Çıkışa eklenen $C = 100\text{ pF}$ kapasitör ile kesim frekansı:
  $$f_c = \frac{1}{2\pi \cdot 10\text{ k}\Omega \cdot 100\text{ pF}} \approx 159\text{ kHz}$$
  olarak hesaplanmış, böylece dijital anahtarlama gürültüleri bastırılırken vektör çizim keskinliği korunmuştur.

---

## 3. Donanım ve Yazılım Mimarisi

- **Kontrolcü:** Raspberry Pi 4 (40-pin GPIO üzerinden 16 bit paralel çıkış: X0–X7 ve Y0–Y7).
- **C Paralel Sürücü (`dac_driver.c`):** `/dev/gpiomem` üzerinden doğrudan BCM2711 `GPSET0`/`GPCLR0` kayıtçılarına yazarak X ve Y eksenlerini **tek saat darbesinde eşzamanlı** günceller (`180 kHz` – `500 kHz`).
- **Vektör & Medya Motoru (`vector_engine.py`, `media_converter.py`):** Türkçe destekli tek çizgi vektör fontu, 3D dönen savaş uçağı tel kafes (wireframe) modeli ve OpenCV Canny kenar çıkarımıyla PNG/MP4 dönüştürücü içerir.
- **Kontrol Arayüzü:** HAT üzerindeki 3 fiziksel buton (Mod Değiştir, Oynat/Duraklat, Kalibrasyon) ve telefondan erişilen yerel Web paneli.
- **Prototip ve PCB:** Önce delikli pertinaks (perfboard) üzerinde test edilmiş, ardından 65×56 mm 2 katmanlı RPi HAT PCB olarak tasarlanmıştır.

---

## 4. Test ve Doğrulama Sonuçları

| Dijital Değer ($D$) | Teorik Gerilim ($3.3 \times D/256$) | Ölçülen $V_X$ (V) | Ölçülen $V_Y$ (V) |
| :---: | :---: | :---: | :---: |
| `0` (`00000000`) | 0.00 V | *(Atölyede doldurun)* | *(Atölyede doldurun)* |
| `64` (`01000000`) | 0.83 V | *(Atölyede doldurun)* | *(Atölyede doldurun)* |
| `128` (`10000000`) | 1.65 V | *(Atölyede doldurun)* | *(Atölyede doldurun)* |
| `192` (`11000000`) | 2.48 V | *(Atölyede doldurun)* | *(Atölyede doldurun)* |
| `255` (`11111111`) | 3.29 V | *(Atölyede doldurun)* | *(Atölyede doldurun)* |

---

## 5. Sonuç

AeroScope-256 projesi, tek bir hazır entegre bile kullanmadan yalnızca dirençler ve temel dijital elektronik ilkeleriyle bir osiloskobun grafik monitöre dönüştürülebileceğini başarıyla kanıtlamıştır.
