# Raspberry Pi 4 — Headless (Ekransız / Klavyesiz) Kurulum ve Çalışma Rehberi

AeroScope-256, okul atölyesinde **hiçbir monitör, klavye veya fareye ihtiyaç duymadan (100% Headless)** çalışacak şekilde tasarlanmıştır.

---

## 1. Yazılım Mimarisi Nasıl Çalışır?

Raspberry Pi 4 açıldığında `systemd` servisi (`aeroscope256.service`) yaklaşık **15 saniye** içinde otomatik olarak başlar:

1. **C Paralel Sürücüsü (`dac_driver.c` → `libdac.so`):**
   - `/dev/gpiomem` üzerinden doğrudan BCM2711 `GPSET0` ve `GPCLR0` kayıtçılarına yazar.
   - 8-bit X (`GPIO 4..11`) + 8-bit Y (`GPIO 12,13,16..21`) = **16 bit aynı saat darbesinde eşzamanlı** güncellenir (`180 kHz – 500 kHz`).
2. **Fiziksel Buton & LED Kontrolcüsü (`button_controller.py`):**
   - `SW1` (`GPIO 22`): Modlar arası geçiş (3D Uçak → Yazı → Kalibrasyon → Görsel → Video)
   - `SW2` (`GPIO 23`): Oynat / Duraklat
   - `SW3` (`GPIO 24`): 5 saniyelik Kalibrasyon deseni
   - `D1` (`GPIO 25`): Aktif çizim LED'i | `D2` (`GPIO 26`): Sistem hazır LED'i
3. **Yerel Web Kontrol Paneli (`web_app.py`, Port `5000`):**
   - Telefon veya laptoptan `http://aeroscope.local:5000` adresini açarak canlı yazı yazabilir, PNG/JPG görsel veya MP4 video yükleyip anında osiloskoba gönderebilirsiniz.
   - **Wi-Fi olmasa bile** HAT üzerindeki 3 fiziksel butonla tüm demolar sorunsuz çalışır!

---

## 2. SD Kart Hazırlama (Raspberry Pi Imager — 5 Dakika)

1. Bilgisayarınızda **Raspberry Pi Imager** uygulamasını açın.
2. **Device:** `Raspberry Pi 4`
3. **Operating System:** `Raspberry Pi OS (other)` → **`Raspberry Pi OS Lite (64-bit)`** *(Masaüstü arayüzü olmadığı için çok hızlı açılır ve CPU'nun tamamı DAC zamanlamasına kalır!)*
4. **Edit Settings (Dişli Simgesi — ÇOK ÖNEMLİ):**
   - **Hostname:** `aeroscope` *(böylece IP ezberlemeden `aeroscope.local` ile bağlanırsınız)*
   - **Username / Password:** Örn. `pi` / kendi şifreniz
   - **Configure Wireless LAN:** Ev Wi-Fi'nizi *(veya okulda kullanacağınız telefonunuzun Kişisel Erişim Noktası SSID + şifresini)* girin. Country: `TR`.
   - **Services sekmesi:** **Enable SSH** (Use password authentication) işaretleyin.
5. SD karta yazdırın, RPi 4'e takın ve 5V USB-C gücü verin.

---

## 3. Tek Komutla Kurulum (SSH Üzerinden)

RPi 4 açıldıktan 30 saniye sonra bilgisayarınızdan PowerShell'i açıp bağlanın:

```powershell
ssh pi@aeroscope.local
```

Bağlandıktan sonra şu komutları yapıştırın:

```bash
sudo apt-get update && sudo apt-get install -y git
git clone https://github.com/ervinnasiri-99/AeroScope-256.git
cd AeroScope-256/software
bash install_rpi.sh
```

`install_rpi.sh` otomatik olarak:
- `gcc` ile `libdac.so` C sürücüsünü derler,
- `flask`, `numpy`, `Pillow`, `opencv`, `RPi.GPIO` paketlerini kurar,
- `aeroscope256.service` servisini kaydeder ve hemen başlatır!

---

## 4. Okul Atölyesinde Headless Kullanım

1. AeroScope-256 HAT'ı RPi 4'ün 40-pin GPIO'suna oturtun.
2. ADS-1022B problarını `CH1 PROB (X_OUT / GND)` ve `CH2 PROB (Y_OUT / GND)` pinlerine tutturun.
3. RPi 4'e bir **powerbank** veya 5V USB-C adaptör bağlayın.
4. ~15 saniye sonra LED'ler yanar ve **3D dönen uçak** otomatik olarak osiloskop ekranında belirir!
5. **Kontrol:**
   - **İnternetsiz:** Karttaki `SW1 / SW2 / SW3` butonlarına basarak mod değiştirin.
   - **Telefonla canlı kontrol:** Telefonunuzun internet paylaşımını (Hotspot) açın → RPi 4 otomatik bağlanır → Tarayıcıdan `http://aeroscope.local:5000` açıp hocanın adını anında osiloskoba yazdırın!

### Faydalı SSH Komutları (Sorun Giderme)
```bash
sudo systemctl status aeroscope256.service   # Servis durumunu gör
journalctl -u aeroscope256.service -f        # Canlı logları izle
sudo systemctl restart aeroscope256.service  # Yeniden başlat
sudo poweroff                                # Güvenli kapatma
```
