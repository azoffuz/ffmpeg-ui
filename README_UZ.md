# AZOFFUZ FFMPEG UI 🚀

**AZOFFUZ FFMPEG UI** — bu FFmpeg uchun Python (CustomTkinter) da yozilgan kuchli va zamonaviy grafik interfeys. Dastur orqali M3U8 videolarni yuklash, formatlarni o'zgartirish, hajmni kichraytirish, videolarni tahrirlash va boshqa ko'plab amallarni chiroyli qorong'u interfeysda bajarishingiz mumkin.

![Dastur skrinshoti](https://via.placeholder.com/800x450?text=AZOFFUZ+FFMPEG+UI)

## ✨ Imkoniyatlar

*   **📹 M3U8 Yuklovchi**: Oqimli videolarni (HSL/M3U8) to'g'ridan-to'g'ri MP4/MKV formatida yuklab olish. Vaqt bo'yicha qirqib olish imkoniyati mavjud.
*   **🔄 Konverter**: Video va audio formatlarini o'zgartirish (MP4, MKV, AVI, MP3, WAV, GIF).
*   **📉 Kompressor**: Video hajmini sifatni saqlagan holda CRF texnologiyasi yordamida kichraytirish.
*   **🔗 Birlashtirish (Merger)**: Bir nechta videolarni bitta faylga ulash.
*   **✂️ Qirqish (Trim)**: Videoning kerakli qismini kesib olish.
*   **🖼️ Intro/Rasm**: Video boshiga rasm (intro) qo'shish.
*   **✨ Tahrirlash (Kengaytirilgan)**:
    *   Tezlikni o'zgartirish (0.5x - 4.0x), ovoz bilan birga.
    *   Ovoz balandligini oshirish yoki pasaytirish (0% - 400%).
    *   Videoni aylantirish (90°, 180°).
    *   Watermark (Suv belgisi/Logo) qo'shish.
*   **⚙️ Sozlamalar**: Mavzularni (Tizim/Yorug'/Qorong'u) va ranglarni o'zgartirish.
*   **📜 Tarix**: Barcha bajarilgan ishlarni tarixda saqlash.

## 🛠️ O'rnatish

1.  **Python 3.10+ o'rnating**: [python.org](https://www.python.org/) saytidan yuklab oling.
2.  **Loyihani yuklab oling**:
    ```bash
    git clone https://github.com/azoffuz/azoffuz-ffmpeg-ui.git
    cd azoffuz-ffmpeg-ui
    ```
3.  **Kutubxonalarni o'rnating**:
    ```bash
    pip install -r requirements.txt
    ```
4.  **FFmpeg o'rnatish**:
    *   `ffmpeg.exe` va `ffprobe.exe` fayllarini loyiha papkasiga tashlang.
    *   YOKI FFmpeg kompyuteringizda o'rnatilganligiga ishonch hosil qiling.

## 🚀 Ishlatish

### 1-usul: Tezkor (Windows)
**`START_AZOFFUZ_UI.bat`** fayl ustiga ikki marta bosing. Bu avtomatik ravishda kutubxonalarni tekshiradi va dasturni ishga tushiradi.

### 2-usul: Komanda orqali
```bash
python main.py
```

## 📜 Litsenziya

Ushbu loyiha MIT litsenziyasi ostida tarqatiladi - batafsil [LICENSE](LICENSE) faylida.

---
**Muallif:** Azizbek (AZOFFUZ)
