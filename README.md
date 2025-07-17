# Video Üzerine Kurumsal Logo/İçerik Ekleme Aracı

Bu uygulama, kamu kurumları için eğitim ve bilgilendirme videolarına otomatik olarak kurumsal logo, tarih ve özel başlıklar/metinler eklemek için geliştirilmiştir. Cumhurbaşkanlığı İletişim Başkanlığı kurumsal kimlik rehberine uygun olarak tasarlanmıştır.

## 🎯 Özellikler

- 🎬 **Video İşleme**: MP4, AVI, MOV formatlarını destekler
- 🏢 **Logo Ekleme**: PNG formatında şeffaf logoları destekler
- 📝 **Metin Ekleme**: Özelleştirilebilir başlık ve alt başlık
- 📅 **Tarih Ekleme**: Gerçek tarih seçici ile otomatik tarih ekleme
- 🎨 **Kurumsal Tasarım**: Cumhurbaşkanlığı kurumsal kimlik rehberine uygun
- ⚙️ **Esnek Konumlandırma**: Logo ve metinler için çeşitli konum seçenekleri
- 🔊 **Ses Koruma**: Orijinal video sesini korur
- 🖼️ **Önizleme**: Gerçek zamanlı önizleme paneli
- 📊 **İlerleme Takibi**: Video işleme sürecini takip etme
- 🔧 **Font Desteği**: Windows Arial fontu ile uyumlu metin oluşturma

## 🚀 Kurulum

### Gereksinimler
- Python 3.8 veya üzeri
- Windows 10/11 (Arial font desteği için)

### Adımlar
1. Projeyi klonlayın:
   ```bash
   git clone https://github.com/muhammedesat_demir/video-icerik-ekleme.git
   cd video-icerik-ekleme
   ```

2. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

## 💻 Kullanım

1. Uygulamayı çalıştırın:
   ```bash
   python video_overlay_tool.py
   ```

2. **Dosya Seçimi:**
   - Video dosyasını seçin (MP4, AVI, MOV)
   - Logo dosyasını seçin (PNG formatı önerilir)
   - Çıktı klasörünü belirleyin

3. **İçerik Ayarları:**
   - Başlık metni girin
   - Alt başlık metni girin (opsiyonel)
   - Tarih ekleme seçeneğini işaretleyin
   - Tarih seçici ile istediğiniz tarihi seçin

4. **Konumlandırma:**
   - Logo konumu: Sol Üst, Sağ Üst, Sol Alt, Sağ Alt
   - Metin konumu: Sol Üst, Sağ Üst, Sol Alt, Sağ Alt, Orta
   - Tarih konumu: Sol Üst, Sağ Üst, Sol Alt, Sağ Alt

5. **Boyut ve Şeffaflık:**
   - Logo boyutunu ayarlayın (%1-50)
   - Logo şeffaflığını ayarlayın (0-100%)
   - Font boyutunu ayarlayın (16-72px)

6. **Video Oluştur:**
   - "Video Oluştur" butonuna tıklayın
   - İşlem durumunu takip edin
   - Tamamlandığında çıktı klasöründe videoyu bulun

## 🛠️ Teknik Detaylar

### Kullanılan Teknolojiler
- **MoviePy**: Video işleme ve birleştirme
- **PIL (Pillow)**: Metin görüntü oluşturma
- **NumPy**: Array dönüşümleri
- **Tkinter**: Kullanıcı arayüzü
- **tkcalendar**: Tarih seçici

### Font Desteği
- Windows Arial fontu (`C:/Windows/Fonts/arial.ttf`)
- Fallback olarak sistem varsayılan fontu
- Türkçe karakter desteği

### Video Formatları
- **Giriş**: MP4, AVI, MOV, MKV
- **Çıkış**: MP4 (H.264 codec)
- **Ses**: AAC codec ile korunur

## 📁 Proje Yapısı

```
video-icerik-ekleme/
├── video_overlay_tool.py    # Ana uygulama
├── requirements.txt         # Python bağımlılıkları
├── README.md               # Bu dosya
├── assets/                 # Kurumsal varlıklar
├── image/                  # Örnek logolar
│   ├── flag_of_turkiye.png
│   └── logoo1.png
├── ornek_cikti/            # Çıktı videoları
└── ornek_video/            # Örnek videolar
```

## 🔧 Sorun Giderme

### Metin Görünmüyor
- Font dosyasının mevcut olduğundan emin olun
- Metin alanlarının dolu olduğunu kontrol edin
- Tarih checkbox'ının işaretli olduğunu kontrol edin

### Video İşleme Hatası
- MoviePy kütüphanesinin yüklü olduğundan emin olun
- Video dosyasının bozuk olmadığını kontrol edin
- Yeterli disk alanı olduğundan emin olun

### Logo Görünmüyor
- Logo dosyasının PNG formatında olduğunu kontrol edin
- Logo boyutunun çok küçük olmadığından emin olun
- Logo konumunun video dışında kalmadığını kontrol edin

## 📝 Lisans

Bu proje kamu kurumları için geliştirilmiştir. Cumhurbaşkanlığı İletişim Başkanlığı kurumsal kimlik rehberine uygun olarak tasarlanmıştır.

## 🤝 Katkıda Bulunma

1. Projeyi fork edin
2. Feature branch oluşturun (`git checkout -b feature/AmazingFeature`)
3. Değişikliklerinizi commit edin (`git commit -m 'Add some AmazingFeature'`)
4. Branch'inizi push edin (`git push origin feature/AmazingFeature`)
5. Pull Request oluşturun

## 📞 İletişim

Muhammed Esat Demir - [@muhammedesat_demir](https://github.com/muhammedesat_demir)

Proje Linki: [https://github.com/muhammedesat_demir/video-icerik-ekleme](https://github.com/muhammedesat_demir/video-icerik-ekleme) 