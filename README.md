# AeroScope-256 — Sıfır Entegreli R-2R Osiloskop Monitörü

**Aksu Uçak Bakım MTAL — 10. Sınıf Dijital Elektrik Atölyesi Projesi**

Hazır DAC entegresi kullanmadan, yalnızca **%1 metal film dirençlerle (çift 8-bit R-2R merdiveni)** kurulan ve **Raspberry Pi 4 HAT** olarak çalışan, **AA TECH ADS-1022B** dijital osiloskopta **yazı, 3D dönen uçak, görsel (PNG/JPG) ve video (MP4)** gösterebilen vektör monitör projesi.

---

## Klasör Yapısı

- `software/` — C `/dev/gpiomem` paralel DAC sürücüsü, vektör motoru, PNG/MP4 dönüştürücü, fiziksel buton kontrolcüsü ve canlı ADS-1022B simülatörlü Web arayüzü.
- `hardware/BOM.md` — Eksiksiz malzeme listesi ve tahmini TL bütçesi.
- `hardware/PERFBOARD_GUIDE.md` — Delikli pertinaks (perfboard) montaj şeması, RPi 4 fiziksel pin tablosu ve multimetre doğrulama adımları.
- `hardware/kicad/AeroScope256_HAT.kicad_pcb` — 65×56 mm 2 katmanlı THT Raspberry Pi 4 HAT PCB tasarımı.
- `hardware/gerbers/AeroScope256_HAT_Gerbers.zip` — Elektromall / SpiFab / Utronix'e doğrudan yüklenebilir Gerber + Drill ZIP paketi.
- `hardware/PCB_SIPARIS_REHBERI.md` — Antalya'ya en ucuz PCB sipariş rehberi (2026 gümrük kurallarına göre).
- `docs/OSILOSKOP_AYARLARI.md` — AA TECH ADS-1022B ön panel ayar rehberi.
- `docs/PROJE_RAPORU_TASLAGI.md` — Hocaya teslim edilecek teknik proje raporu taslağı.

---

## Hızlı Başlangıç

### 1. Evde Windows PC'de Simülatörü Çalıştırma (Osiloskop Gerekmez!)
```powershell
cd d:\DijitalProje\software
py -3 -m pip install -r requirements.txt
py -3 web_app.py
```
Tarayıcıdan `http://localhost:5000` adresini aç — AA TECH ADS-1022B canlı X-Y simülatöründe yazı, 3D uçak, görsel ve videoyu anında test edebilirsin!

### 2. Raspberry Pi 4'te Kurulum (Tek Komut)
`software/` klasörünü RPi 4'e kopyalayıp çalıştır:
```bash
cd software
bash install_rpi.sh
```
Kurulumdan sonra RPi 4 her fişe takıldığında otomatik başlar ve telefonundan `http://<rpi-ip>:5000` adresinden kontrol edilir.
