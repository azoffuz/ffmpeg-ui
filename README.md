# AZOFFUZ FFMPEG UI 🚀

**AZOFFUZ FFMPEG UI** is a powerful and modern GUI wrapper for FFmpeg, built with Python (CustomTkinter). It allows you to download M3U8 streams, convert videos, compress files, edit media, and more—all within a beautiful dark-themed interface.

![App Screenshot](https://via.placeholder.com/800x450?text=AZOFFUZ+FFMPEG+UI)

## ✨ Features

*   **📹 M3U8 Downloader**: Download streaming videos (HSL/M3U8) directly to MP4/MKV. Supports trimming by time range.
*   **🔄 Converter**: Convert video and audio between formats (MP4, MKV, AVI, MP3, WAV, GIF).
*   **📉 Compressor**: Reduce video file size using CRF technology without significant quality loss.
*   **🔗 Merger**: Join multiple video files into one seamless file.
*   **✂️ Trimmer**: Cut specific parts of a video with millisecond precision.
*   **🖼️ Intro/Thumbnail**: Add a static image intro or thumbnail to the beginning of your video.
*   **✨ Advanced Editor**:
    *   Change Playback Speed (0.5x - 4.0x) with audio sync.
    *   Boost or reduce Volume (0% - 400%).
    *   Rotate videos (90°, 180°).
    *   Add Watermarks/Logos to any corner.
*   **⚙️ Settings**: Customize Themes (System/Light/Dark) and Accent Colors.
*   **📜 History**: Automatically saves logs of all your operations.

## 🛠️ Installation

1.  **Install Python 3.10+**: Download from [python.org](https://www.python.org/).
2.  **Clone the Repository**:
    ```bash
    git clone https://github.com/azoffuz/azoffuz-ffmpeg-ui.git
    cd azoffuz-ffmpeg-ui
    ```
3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
4.  **FFmpeg Setup**:
    *   Place `ffmpeg.exe` and `ffprobe.exe` in the project folder.
    *   OR ensure FFmpeg is added to your system PATH.

## 🚀 Usage

### Option 1: Quick Start (Windows)
Double-click on **`START_AZOFFUZ_UI.bat`**. This will automatically check requirements and launch the app in the background.

### Option 2: Command Line
```bash
python main.py
```

## 📂 Project Structure

*   `main.py`: Core application code.
*   `requirements.txt`: Python libraries.
*   `ffmpeg.exe` / `ffprobe.exe`: FFmpeg binaries (not included in repo, must be added).
*   `history.json`: Log of user actions (auto-generated).

## 🤝 Contributing

Contributions are welcome! Please fork the repository and submit a Pull Request.

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
**Created by:** Azizbek (AZOFFUZ)
