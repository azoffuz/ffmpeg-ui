import os
import sys
import subprocess
import threading
import time
import json
from datetime import datetime
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox

# --- Configuration & Styles ---
SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f:
                data = json.load(f)
                return data
        except: pass
    return {"appearance": "Dark", "color": "blue"}

def save_setting(key, value):
    data = load_settings()
    data[key] = value
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump(data, f)
    except: pass

# Apply initial settings
init_settings = load_settings()
try:
    ctk.set_appearance_mode(init_settings.get("appearance", "Dark"))
    ctk.set_default_color_theme(init_settings.get("color", "blue"))
except: pass

if getattr(sys, 'frozen', False):
    FILES_DIR = os.path.dirname(sys.executable)
else:
    FILES_DIR = os.path.dirname(os.path.abspath(__file__))

FFMPEG_EXE = os.path.join(FILES_DIR, "ffmpeg.exe")
FFPROBE_EXE = os.path.join(FILES_DIR, "ffprobe.exe")
HISTORY_FILE = os.path.join(FILES_DIR, "history.json")

# Fallback to system ffmpeg if not found locally
if not os.path.exists(FFMPEG_EXE):
    FFMPEG_EXE = "ffmpeg"
if not os.path.exists(FFPROBE_EXE):
    FFPROBE_EXE = "ffprobe"

class Icons:
    # Unicode indicators for simple icons
    DOWNLOAD = "⬇️"
    CONVERT = "🔄"
    COMPRESS = "📉"
    MERGE = "🔗"
    TRIM = "✂️"
    HISTORY = "📜"
    FOLDER = "📂"
    START = "🚀"
    INTRO = "🖼️"
    STOP = "🛑"
    OPEN = "👀"
    STOP = "🛑"
    OPEN = "👀"
    EDITOR = "✨"
    SETTINGS = "⚙️"

class Utils:
    @staticmethod
    def get_timestamp_filename(prefix="video", ext="mp4"):
        return f"{prefix}_{int(time.time())}.{ext}"
    
    @staticmethod
    def format_size(size_bytes):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} TB"

    @staticmethod
    def run_ffmpeg_command(cmd, update_callback=None, process_callback=None):
        """
        Runs ffmpeg command and yields output line by line.
        """
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            startupinfo=startupinfo,
            encoding="utf-8",
            errors="replace",
            universal_newlines=True
        )

        if process_callback:
            process_callback(process)

        while True:
            line = process.stderr.readline()
            if not line and process.poll() is not None:
                break
            if line and update_callback:
                update_callback(line.strip())
        
        if process.returncode != 0 and process.returncode != 1: # 1 is often just killed
            raise Exception("FFmpeg to'xtatildi yoki xatolik yuz berdi.")

    @staticmethod
    def get_video_res(path):
        try:
            cmd = [
                FFPROBE_EXE, "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=width,height", "-of", "csv=s=x:p=0",
                path
            ]
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            out = subprocess.check_output(cmd, startupinfo=startupinfo).decode().strip()
            if not out: return None
            return map(int, out.split("x"))
        except:
            return None

    @staticmethod
    def escape_ffmpeg_path(path):
        # Escape single quotes and backslashes for FFmpeg concat file
        path = path.replace('\\', '/')
        path = path.replace("'", "'\\''")
        return path

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AZOFFUZ FFMPEG UI")
        self.geometry("1100x750")
        self.minsize(900, 600)
        
        # Grid Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # UI Components
        self.sidebar_frame = None
        self.content_frame = None
        self.current_frame = None
        
        self.setup_sidebar()
        self.setup_content_area()
        
        # Start with Downloader
        self.select_frame("downloader")

    def setup_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(7, weight=1) # Spacer at bottom

        title = ctk.CTkLabel(self.sidebar_frame, text="AZOFFUZ\nFFMPEG UI", font=ctk.CTkFont(size=24, weight="bold"))
        title.grid(row=0, column=0, padx=20, pady=20)

        # Buttons
        self.btn_downloader = self.create_nav_btn(1, f"{Icons.DOWNLOAD}  Yuklovchi (M3U8)", "downloader")
        self.btn_converter = self.create_nav_btn(2, f"{Icons.CONVERT}  Konverter", "converter")
        self.btn_compressor = self.create_nav_btn(3, f"{Icons.COMPRESS}  Kompressor", "compressor")
        self.btn_merger = self.create_nav_btn(4, f"{Icons.MERGE}  Birlashtirish", "merger")
        self.btn_trimmer = self.create_nav_btn(5, f"{Icons.TRIM}  Qirqish (Trim)", "trimmer")
        self.btn_intro = self.create_nav_btn(6, f"{Icons.INTRO}  Intro/Thumbnail", "intro")
        self.btn_editor = self.create_nav_btn(7, f"{Icons.EDITOR}  Tahrirlash", "editor")
        self.btn_history = self.create_nav_btn(8, f"{Icons.HISTORY}  Tarix", "history")
        self.btn_settings = self.create_nav_btn(9, f"{Icons.SETTINGS}  Sozlamalar", "settings")
        
        # Status Label inside sidebar at bottom
        self.status_label = ctk.CTkLabel(self.sidebar_frame, text="Tayyor", text_color="gray", anchor="w", font=("Arial", 11))
        self.status_label.grid(row=10, column=0, padx=20, pady=10, sticky="ew")

    def create_nav_btn(self, row, text, name):
        btn = ctk.CTkButton(
            self.sidebar_frame, 
            corner_radius=10, 
            height=45, 
            border_spacing=12, 
            text=text,
            font=("Arial", 13, "bold"),
            fg_color="transparent", 
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            anchor="w",
            command=lambda: self.select_frame(name)
        )
        btn.grid(row=row, column=0, sticky="ew", padx=10, pady=2)
        return btn

    def setup_content_area(self):
        self.content_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

        # Initialize Logic Frames
        self.frames = {
            "downloader": DownloaderFrame(self.content_frame, self),
            "converter": ConverterFrame(self.content_frame, self),
            "compressor": CompressorFrame(self.content_frame, self),
            "merger": MergerFrame(self.content_frame, self),
            "trimmer": TrimmerFrame(self.content_frame, self),
            "intro": IntroFrame(self.content_frame, self),
            "editor": EditorFrame(self.content_frame, self),
            "history": HistoryFrame(self.content_frame, self),
            "settings": SettingsFrame(self.content_frame, self)
        }

    def select_frame(self, name):
        # Reset buttons
        btns = [
             self.btn_downloader, self.btn_converter, self.btn_compressor, 
             self.btn_merger, self.btn_trimmer, self.btn_intro, 
             self.btn_editor, self.btn_history, self.btn_settings
        ]
        for btn in btns:
            btn.configure(fg_color="transparent")
        
        # Highlight selected
        selected_btn = getattr(self, f"btn_{name}")
        selected_btn.configure(fg_color=("gray75", "gray25"))

        # Show frame
        if self.current_frame:
            self.current_frame.grid_forget()
        
        self.current_frame = self.frames[name]
        self.current_frame.grid(row=0, column=0, sticky="nsew")
        
        # Refresh history if selected
        if name == "history":
            self.frames["history"].refresh()

    def log(self, message):
        self.status_label.configure(text=message[:30] + "..." if len(message) > 30 else message)
        # Pass log to current frame if it has console
        if hasattr(self.current_frame, 'log_console'):
            self.current_frame.log_console(message)

# --- Base Frame with Common Logic ---
class BaseToolFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.is_running = False
        self.current_process = None
        self.last_output_dir = None
        
        # Main Grid Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(10, weight=1) # Console at bottom

    def register_process(self, p):
        self.current_process = p

    def stop_process(self):
        if self.current_process and self.is_running:
            self.log_console("🛑 Jarayon to'xtatilmoqda...")
            self.current_process.kill()
            self.is_running = False

    def open_output_folder(self):
        path = self.last_output_dir
        if not path:
             # Try getting from entry if exists
             if hasattr(self, 'out_folder'):
                 path = self.out_folder.get().strip()
        
        if path and os.path.exists(path):
             os.startfile(path)
        else:
             messagebox.showinfo("Info", "Papka topilmadi")

    def create_action_buttons(self, row, start_cmd):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.grid(row=row, column=0, sticky="ew", pady=20)
        
        self.btn_start = ctk.CTkButton(frame, text=f"{Icons.START} Boshlash", height=40, font=("Arial", 14, "bold"), command=start_cmd)
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.btn_stop = ctk.CTkButton(frame, text=f"{Icons.STOP} To'xtatish", height=40, fg_color="#ef4444", hover_color="#dc2626", command=self.stop_process, state="disabled")
        self.btn_stop.pack(side="left", padx=5)
        
        self.btn_open = ctk.CTkButton(frame, text=f"{Icons.OPEN} Papkani ochish", height=40, fg_color="#10b981", hover_color="#059669", command=self.open_output_folder)
        self.btn_open.pack(side="left", padx=(5, 0))

    def create_header(self, title):
        lbl = ctk.CTkLabel(self, text=title, font=ctk.CTkFont(size=20, weight="bold"))
        lbl.grid(row=0, column=0, sticky="w", pady=(0, 20))

    def create_file_input(self, row, label_text, is_folder=False, variable=None):
        frame = ctk.CTkFrame(self)
        frame.grid(row=row, column=0, sticky="ew", pady=(0, 10))
        
        lbl = ctk.CTkLabel(frame, text=label_text, width=100, anchor="w")
        lbl.pack(side="left", padx=10)
        
        entry = ctk.CTkEntry(frame)
        entry.pack(side="left", fill="x", expand=True, padx=10)
        if variable:
            entry.configure(textvariable=variable)
            
        cmd = lambda: self.browse_action(entry, is_folder)
        btn = ctk.CTkButton(frame, text=Icons.FOLDER, width=40, command=cmd)
        btn.pack(side="right", padx=10)
        return entry

    def create_output_options(self, row, default_suffix="_output"):
        frame = ctk.CTkFrame(self)
        frame.grid(row=row, column=0, sticky="ew", pady=(10, 0))
        
        # Folder
        ctk.CTkLabel(frame, text="Saqlash joyi:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.out_folder = ctk.CTkEntry(frame, placeholder_text="Fayl yoniga (Default)")
        self.out_folder.grid(row=0, column=1, sticky="ew", padx=5)
        
        btn = ctk.CTkButton(frame, text=Icons.FOLDER, width=30, command=self.browse_out_folder)
        btn.grid(row=0, column=2, padx=10)

        # Suffix
        ctk.CTkLabel(frame, text="Qo'shimcha nom:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.out_suffix = ctk.CTkEntry(frame)
        self.out_suffix.insert(0, default_suffix)
        self.out_suffix.grid(row=1, column=1, sticky="ew", padx=5)
        
        frame.grid_columnconfigure(1, weight=1)

    def browse_out_folder(self):
        d = filedialog.askdirectory()
        if d:
            self.out_folder.delete(0, "end")
            self.out_folder.insert(0, d)

    def get_output_path(self, input_path, ext=None):
        directory = self.out_folder.get().strip()
        suffix = self.out_suffix.get().strip()
        
        if not directory:
            directory = os.path.dirname(input_path)
        
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        if not ext:
            ext = os.path.splitext(input_path)[1][1:]
            
        return os.path.join(directory, f"{base_name}{suffix}.{ext}")

    def browse_action(self, entry, is_folder):
        if is_folder:
            path = filedialog.askdirectory()
        else:
            path = filedialog.askopenfilename()
        if path:
            entry.delete(0, "end")
            entry.insert(0, path)

    def create_console(self, row=10):
        self.console = ctk.CTkTextbox(self, height=150, font=("Consolas", 12))
        self.console.grid(row=row, column=0, sticky="nsew", pady=(20, 0))

    def log_console(self, msg):
        if hasattr(self, 'console'):
            ts = datetime.now().strftime('%H:%M:%S')
            self.console.insert("end", f"[{ts}] {msg}\n")
            self.console.see("end")

    def run_process_async(self, target, *args):
        if self.is_running:
            messagebox.showwarning("Jarayon", "Jarayon allaqachon ishlayapti!")
            return
        
        self.is_running = True
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.app.log("Ishlanmoqda...")
        thread = threading.Thread(target=self._wrapper, args=(target, args))
        thread.start()

    def _wrapper(self, target, args):
        try:
            target(*args)
            self.log_console("✅ Muvaffaqiyatli yakunlandi!")
            messagebox.showinfo("Bajarildi", "Amaliyot muvaffaqiyatli yakunlandi!")
        except Exception as e:
            if "to'xtatildi" in str(e):
                 self.log_console("⚠️ Jarayon foydalanuvchi tomonidan to'xtatildi.")
            else:
                 self.log_console(f"❌ XATO: {str(e)}")
                 messagebox.showerror("Xatolik", str(e))
        finally:
            self.is_running = False
            self.current_process = None
            self.btn_start.configure(state="normal")
            self.btn_stop.configure(state="disabled")
            self.app.log("Tayyor")

    def save_history(self, name, path, info=""):
        try:
            data = []
            if os.path.exists(HISTORY_FILE):
                with open(HISTORY_FILE, "r") as f:
                    data = json.load(f)
            data.append({
                "type": self.__class__.__name__,
                "name": name,
                "path": path,
                "info": info,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            with open(HISTORY_FILE, "w") as f:
                json.dump(data, f, indent=2)
        except:
            pass

# --- Modules ---

class DownloaderFrame(BaseToolFrame):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.create_header("📹 M3U8 & Video Yuklovchi")
        
        # URL
        self.url = tk.StringVar()
        url_frame = ctk.CTkFrame(self)
        url_frame.grid(row=1, column=0, sticky="ew", pady=10)
        ctk.CTkLabel(url_frame, text="URL Link:").pack(side="left", padx=10)
        ctk.CTkEntry(url_frame, textvariable=self.url, placeholder_text="http://...m3u8").pack(side="left", fill="x", expand=True, padx=10)
        ctk.CTkButton(url_frame, text="Paste", width=50, command=self.paste_url).pack(side="right", padx=10)

        # Config
        conf_frame = ctk.CTkFrame(self)
        conf_frame.grid(row=2, column=0, sticky="ew", pady=10)
        
        self.fname = ctk.CTkEntry(conf_frame, placeholder_text="Fayl nomi")
        self.fname.pack(side="left", fill="x", expand=True, padx=10, pady=10)
        
        self.fmt = ctk.CTkOptionMenu(conf_frame, values=["mp4", "mkv", "ts", "mp3"])
        self.fmt.pack(side="left", padx=10)

        # Trim (NEW)
        trim_frame = ctk.CTkFrame(self)
        trim_frame.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(trim_frame, text="Qirqish (ixtiyoriy):").pack(side="left", padx=10)
        self.d_start = ctk.CTkEntry(trim_frame, placeholder_text="00:00:00", width=80)
        self.d_start.pack(side="left", padx=5)
        ctk.CTkLabel(trim_frame, text="dan").pack(side="left")
        self.d_end = ctk.CTkEntry(trim_frame, placeholder_text="End", width=80)
        self.d_end.pack(side="left", padx=5)
        ctk.CTkLabel(trim_frame, text="gacha").pack(side="left")

        # Output Folder
        self.out_dir = self.create_file_input(3, "Saqlash joyi:", is_folder=True)
        self.out_dir.insert(0, os.getcwd())

        self.create_action_buttons(4, self.start)
        
        self.create_console()

    def paste_url(self):
        try:
            self.url.set(self.clipboard_get())
        except: pass

    def start(self):
        url = self.url.get().strip()
        if not url: return messagebox.showerror("Xato", "URL kiritilmadi")
        self.run_process_async(self.download_task, url)

    def download_task(self, url):
        fname = self.fname.get().strip() or f"down_{int(time.time())}"
        ext = self.fmt.get()
        out_path = os.path.join(self.out_dir.get(), f"{fname}.{ext}")
        
        self.log_console(f"Yuklanmoqda: {url} -> {out_path}")
        
        # Trim args
        ds = self.d_start.get().strip()
        de = self.d_end.get().strip()
        trim_args = []
        if ds: trim_args.extend(["-ss", ds])
        if de and de.lower() != "end": trim_args.extend(["-to", de])
        
        cmd = [FFMPEG_EXE, "-y"]
        if trim_args: cmd.extend(trim_args)
        cmd.extend(["-i", url, "-c", "copy"])
        cmd.append(out_path)
        
        self.last_output_dir = os.path.dirname(out_path)
        Utils.run_ffmpeg_command(cmd, self.log_console, self.register_process)
        self.save_history(fname, out_path, url)

class ConverterFrame(BaseToolFrame):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.create_header("🔄 Video/Audio Konverter")
        
        self.input_file = self.create_file_input(1, "Video fayl:")
        
        opts_frame = ctk.CTkFrame(self)
        opts_frame.grid(row=2, column=0, sticky="ew", pady=10)
        
        ctk.CTkLabel(opts_frame, text="Format:").pack(side="left", padx=10)
        self.fmt = ctk.CTkOptionMenu(opts_frame, values=["mp4", "mp3", "avi", "mkv", "webm", "wav", "gif"])
        self.fmt.pack(side="left", padx=10)
        
        ctk.CTkLabel(opts_frame, text="Preset (Sifat):").pack(side="left", padx=10)
        self.speed = ctk.CTkOptionMenu(opts_frame, values=["medium", "fast", "slow", "veryfast"])
        self.speed.pack(side="left", padx=10)

        self.speed = ctk.CTkOptionMenu(opts_frame, values=["medium", "fast", "slow", "veryfast"])
        self.speed.pack(side="left", padx=10)

        self.create_output_options(3, "_conv")

        self.create_action_buttons(4, self.start)
        
        self.create_console()

    def start(self):
        inp = self.input_file.get().strip()
        if not inp or not os.path.exists(inp): return messagebox.showerror("Xato", "Fayl topilmadi")
        self.run_process_async(self.convert_task, inp)

    def convert_task(self, inp):
        ext = self.fmt.get()
        out_path = self.get_output_path(inp, ext)
        out_name = os.path.basename(out_path)
        
        cmd = [FFMPEG_EXE, "-y", "-i", inp]
        
        # Audio logic
        if ext in ["mp3", "wav"]:
            cmd.extend(["-vn", "-acodec", "libmp3lame" if ext == "mp3" else "pcm_s16le"])
            if ext == "mp3": cmd.extend(["-q:a", "2"])
        else:
            # Video logic
            cmd.extend(["-c:v", "libx264", "-preset", self.speed.get(), "-c:a", "aac"])
            
        cmd.append(out_path)
        
        self.log_console(f"Konvertatsiya: {inp} -> {ext}")
        self.last_output_dir = os.path.dirname(out_path)
        Utils.run_ffmpeg_command(cmd, self.log_console, self.register_process)
        self.save_history(out_name, out_path, "Conversion")

class CompressorFrame(BaseToolFrame):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.create_header("📉 Video Hajmini Kichraytirish")
        
        self.input_file = self.create_file_input(1, "Video fayl:")
        
        opts_frame = ctk.CTkFrame(self)
        opts_frame.grid(row=2, column=0, sticky="ew", pady=10)
        
        ctk.CTkLabel(opts_frame, text="CRF (Sifat/Hajm) [18-35]:").pack(side="left", padx=10)
        # Higher CRF = Lower Quality/Lower Size. 23 is default, 28 is compressed.
        self.crf = ctk.CTkSlider(opts_frame, from_=18, to=40, number_of_steps=22)
        self.crf.set(28)
        self.crf.pack(side="left", fill="x", expand=True, padx=10)
        
        self.lbl_crf = ctk.CTkLabel(opts_frame, text="28 (Yaxshi)")
        self.lbl_crf.pack(side="left", padx=10)
        
        self.crf.configure(command=lambda v: self.lbl_crf.configure(text=f"{int(v)}"))

        self.lbl_crf = ctk.CTkLabel(opts_frame, text="28 (Yaxshi)")
        self.lbl_crf.pack(side="left", padx=10)
        
        self.crf.configure(command=lambda v: self.lbl_crf.configure(text=f"{int(v)}"))

        self.create_output_options(3, "_compressed")

        self.create_action_buttons(4, self.start)
        self.create_console()

    def start(self):
        inp = self.input_file.get()
        if not inp: return
        self.run_process_async(self.compress_task, inp)

    def compress_task(self, inp):
        crf_val = int(self.crf.get())
        out_path = self.get_output_path(inp)
        out_name = os.path.basename(out_path)
        
        cmd = [FFMPEG_EXE, "-y", "-i", inp, "-vcodec", "libx264", "-crf", str(crf_val), out_path]
        
        self.log_console(f"Kichraytirilmoqda (CRF {crf_val})...")
        self.last_output_dir = os.path.dirname(out_path)
        Utils.run_ffmpeg_command(cmd, self.log_console, self.register_process)
        self.save_history(out_name, out_path, f"Compressed CRF {crf_val}")

class MergerFrame(BaseToolFrame):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.create_header("🔗 Videolarni Birlashtirish")
        
        self.files_list = ctk.CTkTextbox(self, height=100)
        self.files_list.grid(row=1, column=0, sticky="ew", pady=10)
        self.files_list.insert("0.0", "Fayllarni bu yerga yo'lini yozing yoki pastdagi tugmani bosing...")
        
        btn_add = ctk.CTkButton(self, text="➕ Fayllar Qo'shish", command=self.add_files)
        btn_add.grid(row=2, column=0, pady=5)
        
        self.selected_files = []

        self.selected_files = []

        self.create_output_options(3, "_merged")

        self.create_action_buttons(4, self.start)
        self.create_console()

    def add_files(self):
        files = filedialog.askopenfilenames(filetypes=[("Videos", "*.mp4 *.mkv *.avi *.ts")])
        if files:
            self.selected_files.extend(files)
            self.refresh_list()

    def refresh_list(self):
        self.files_list.delete("0.0", "end")
        for f in self.selected_files:
            self.files_list.insert("end", f"{f}\n")

    def start(self):
        if len(self.selected_files) < 2:
            return messagebox.showerror("Xato", "Kamida 2 ta fayl kerak!")
        self.run_process_async(self.merge_task)

    def merge_task(self):
        list_file = "merge_list.txt"
        with open(list_file, "w", encoding="utf-8") as f:
            for v in self.selected_files:
                f.write(f"file '{Utils.escape_ffmpeg_path(v)}'\n")
        
        # Use first file to determine path
        ref_file = self.selected_files[0]
        out_name = f"merged_{int(time.time())}.mp4"
        
        # Custom output
        d = self.out_folder.get().strip() or os.path.dirname(ref_file)
        s = self.out_suffix.get().strip() or "_merged"
        out_name = f"merged_{int(time.time())}{s}.mp4"
        out_path = os.path.join(d, out_name)
        
        cmd = [FFMPEG_EXE, "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", out_path]
        
        self.log_console("Birlashtirilmoqda...")
        self.last_output_dir = os.path.dirname(out_path)
        try:
             Utils.run_ffmpeg_command(cmd, self.log_console, self.register_process)
        finally:
             if os.path.exists(list_file): os.remove(list_file)
             
        self.selected_files = []
        self.refresh_list()
        self.save_history(out_name, out_path, "Merge")

class TrimmerFrame(BaseToolFrame):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.create_header("✂️ Video Qirqish (Trim)")
        
        self.input_file = self.create_file_input(1, "Video fayl:")
        
        time_frame = ctk.CTkFrame(self)
        time_frame.grid(row=2, column=0, sticky="ew", pady=10)
        
        ctk.CTkLabel(time_frame, text="Boshlanish (00:00:00):").pack(side="left", padx=10)
        self.start_t = ctk.CTkEntry(time_frame, placeholder_text="00:00:00", width=80)
        self.start_t.pack(side="left", padx=10)
        
        ctk.CTkLabel(time_frame, text="Tugash (00:00:10):").pack(side="left", padx=10)
        self.end_t = ctk.CTkEntry(time_frame, placeholder_text="00:00:10", width=80)
        self.end_t.pack(side="left", padx=10)

        ctk.CTkLabel(time_frame, text="Tugash (00:00:10):").pack(side="left", padx=10)
        self.end_t = ctk.CTkEntry(time_frame, placeholder_text="00:00:10", width=80)
        self.end_t.pack(side="left", padx=10)

        self.create_output_options(3, "_trim")

        self.create_action_buttons(4, self.start)
        self.create_console()

    def start(self):
        inp = self.input_file.get()
        if not inp: return
        self.run_process_async(self.trim_task, inp)

    def trim_task(self, inp):
        st = self.start_t.get().strip()
        en = self.end_t.get().strip()
        
        # Simple validation could go here
        
        # Simple validation could go here
        
        out_path = self.get_output_path(inp, ext="mp4")
        out_name = os.path.basename(out_path)
        
        cmd = [FFMPEG_EXE, "-y", "-i", inp]
        if st: cmd.extend(["-ss", st])
        if en: cmd.extend(["-to", en])
        cmd.extend(["-c", "copy", out_path])
        
        self.log_console(f"Qirqilmoqda {st}-{en}...")
        self.last_output_dir = os.path.dirname(out_path)
        Utils.run_ffmpeg_command(cmd, self.log_console, self.register_process)
        self.save_history(out_name, out_path, f"Trim {st}-{en}")

class IntroFrame(BaseToolFrame):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.create_header(f"{Icons.INTRO} Intro / Thumbnail Qo'shish")
        
        self.video_file = self.create_file_input(1, "Video fayl:")
        self.image_file = self.create_file_input(2, "Rasm fayl:")
        
        conf_frame = ctk.CTkFrame(self)
        conf_frame.grid(row=3, column=0, sticky="ew", pady=10)
        
        ctk.CTkLabel(conf_frame, text="Davomiylik (sekund):").pack(side="left", padx=10)
        self.duration = ctk.CTkEntry(conf_frame, placeholder_text="3", width=60)
        self.duration.insert(0, "3")
        self.duration.pack(side="left", padx=10)
        
        self.duration.insert(0, "3")
        self.duration.pack(side="left", padx=10)
        
        self.create_output_options(4, "_intro")

        self.create_action_buttons(5, self.start)
        
        self.create_console()

    def start(self):
        vid = self.video_file.get().strip()
        img = self.image_file.get().strip()
        dur = self.duration.get().strip()
        
        if not vid or not img: return messagebox.showerror("Xato", "Video va Rasm tanlang!")
        if not os.path.exists(vid) or not os.path.exists(img): return messagebox.showerror("Xato", "Fayl topilmadi!")
        
        self.run_process_async(self.intro_task, vid, img, dur)

    def intro_task(self, vid, img, dur):
        self.log_console("Video tahlil qilinmoqda...")
        res = Utils.get_video_res(vid)
        if not res: raise Exception("Video o'lchamini aniqlab bo'lmadi")
        w, h = res
        
        # 1. Create Intro Video
        ts = int(time.time())
        temp_intro = os.path.join(os.path.dirname(vid), f"temp_intro_{ts}.mp4")
        list_file = os.path.join(os.path.dirname(vid), f"list_{ts}.txt")
        
        out_path = self.get_output_path(vid)
        out_name = os.path.basename(out_path)
        
        # 1. Create Intro Video
        # Scale image to fit video dimensions with black bars if needed
        vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1"
        
        cmd_intro = [
            FFMPEG_EXE, "-y", "-loop", "1", "-i", img,
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-vf", vf, "-t", dur,
            "-c:v", "libx264", "-c:a", "aac", "-pix_fmt", "yuv420p", "-shortest",
            temp_intro
        ]
        
        self.log_console(f"Intro yaratilmoqda ({dur}s, {w}x{h})...")
        self.last_output_dir = os.path.dirname(out_path)
        Utils.run_ffmpeg_command(cmd_intro, self.log_console, self.register_process)
        
        # 2. Concat
        with open(list_file, "w", encoding="utf-8") as f:
            f.write(f"file '{Utils.escape_ffmpeg_path(temp_intro)}'\n")
            f.write(f"file '{Utils.escape_ffmpeg_path(vid)}'\n")
            
        cmd_concat = [FFMPEG_EXE, "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", out_path]
        
        self.log_console("Birlashtirilmoqda...")
        try:
            Utils.run_ffmpeg_command(cmd_concat, self.log_console, self.register_process)
        except Exception as e:
            if "to'xtatildi" in str(e): raise e
            self.log_console("⚠️ Direct copy failed, re-encoding...")
            cmd_concat = [FFMPEG_EXE, "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c:v", "libx264", "-c:a", "aac", out_path]
            Utils.run_ffmpeg_command(cmd_concat, self.log_console, self.register_process)
            
        # Cleanup
        if os.path.exists(temp_intro): os.remove(temp_intro)
        if os.path.exists(list_file): os.remove(list_file)
        
        self.save_history(out_name, out_path, "Intro Added")
        self.save_history(out_name, out_path, "Intro Added")

class EditorFrame(BaseToolFrame):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.create_header(f"{Icons.EDITOR} Video Tahrirlash (Effects)")
        
        self.input_file = self.create_file_input(1, "Video fayl:")

        # --- Effects Controls ---
        effects_frame = ctk.CTkFrame(self)
        effects_frame.grid(row=2, column=0, sticky="ew", pady=10)
        
        # 1. Tezlik
        ctk.CTkLabel(effects_frame, text="Tezlik:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.speed_var = ctk.CTkOptionMenu(effects_frame, values=["0.5x", "1.0x (Normal)", "1.5x", "2.0x", "4.0x"])
        self.speed_var.set("1.0x (Normal)")
        self.speed_var.grid(row=0, column=1, padx=10, pady=5)
        
        # 2. Ovoz balandligi
        ctk.CTkLabel(effects_frame, text="Ovoz:").grid(row=0, column=2, padx=10, pady=5, sticky="w")
        self.volume_var = ctk.CTkSlider(effects_frame, from_=0, to=400, number_of_steps=40) # 0% to 200%
        self.volume_var.set(100)
        self.volume_var.grid(row=0, column=3, padx=10, pady=5)
        self.lbl_vol = ctk.CTkLabel(effects_frame, text="100%")
        self.lbl_vol.grid(row=0, column=4, padx=5)
        self.volume_var.configure(command=lambda v: self.lbl_vol.configure(text=f"{int(v)}%"))

        # 3. Aylantirish
        ctk.CTkLabel(effects_frame, text="Aylantirish:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.rotate_var = ctk.CTkOptionMenu(effects_frame, values=["Yo'q", "90 O'ngga", "180", "90 Chapga"])
        self.rotate_var.set("Yo'q")
        self.rotate_var.grid(row=1, column=1, padx=10, pady=5)

        # 4. Watermark
        wm_frame = ctk.CTkFrame(self)
        wm_frame.grid(row=3, column=0, sticky="ew", pady=5)
        self.wm_path = self.create_file_input(0, "Suv belgisi (Rasm, ixtiyoriy):", variable=None)
        # Move wm entry directly into grid instead of create_file_input logic which assumes self grid
        # Re-implementing simplified file input for this inner frame to fit layout
        for widget in wm_frame.winfo_children(): widget.destroy() # Clear
        
        ctk.CTkLabel(wm_frame, text="Watermark (Rasm):").pack(side="left", padx=10)
        self.wm_entry = ctk.CTkEntry(wm_frame, placeholder_text="Logo joylash...")
        self.wm_entry.pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkButton(wm_frame, text=Icons.FOLDER, width=30, command=lambda: self.browse_action(self.wm_entry, False)).pack(side="left", padx=5)
        
        self.wm_pos = ctk.CTkOptionMenu(wm_frame, values=["Top-Left", "Top-Right", "Bottom-Left", "Bottom-Right", "Center"])
        self.wm_pos.pack(side="left", padx=10)

        self.create_output_options(4, "_edit")
        self.create_action_buttons(5, self.start)
        self.create_console()

    def start(self):
        inp = self.input_file.get().strip()
        if not inp: return messagebox.showerror("Xato", "Video tanlang!")
        self.run_process_async(self.process_task, inp)

    def process_task(self, inp):
        # Options
        speed_str = self.speed_var.get()
        speed = float(speed_str.split("x")[0])
        vol = int(self.volume_var.get())
        rot = self.rotate_var.get()
        wm = self.wm_entry.get().strip()
        wm_pos = self.wm_pos.get()

        out_path = self.get_output_path(inp)
        out_name = os.path.basename(out_path)

        # Build Filter Graph
        filter_complex = []
        
        # 1. Speed (Video PTS + Audio Tempo)
        # PTS: setpts=PTS/SPEED
        # Audio: atempo=SPEED. Note: atempo only supports 0.5 to 2.0. Chain for more.
        if speed != 1.0:
            filter_complex.append(f"[0:v]setpts=PTS/{speed}[v_speed]")
            # Audio atempo logic simplification (support standard range or simple chaining)
            # For 4x, need atempo=2.0,atempo=2.0
            atempo_filter = ""
            s = speed
            while s > 2.0:
                atempo_filter += "atempo=2.0,"
                s /= 2.0
            while s < 0.5:
                atempo_filter += "atempo=0.5,"
                s /= 0.5
            atempo_filter += f"atempo={s}"
            filter_complex.append(f"[0:a]{atempo_filter}[a_speed]")
            
            last_v = "[v_speed]"
            last_a = "[a_speed]"
        else:
            last_v = "[0:v]"
            last_a = "[0:a]"

        # 2. Volume
        if vol != 100:
            filter_complex.append(f"{last_a}volume={vol/100}[a_vol]")
            last_a = "[a_vol]"

        # 3. Rotate (Transpose)
        # 0 = 90CounterCLockwise and Vertical Flip (default) - not what we want usually.
        # 1 = 90Clockwise
        # 2 = 90CounterClockwise
        # 3 = 90Clockwise and Vertical Flip
        # Use simple transpose names if possible
        transpose_map = {
            "90 O'ngga": "clock", 
            "90 Chapga": "cclock", 
            "180": "clock,transpose=clock" # 180 = 2x 90 CW
        }
        if rot in transpose_map:
            val = transpose_map[rot]
            filter_complex.append(f"{last_v}transpose={val}[v_rot]")
            last_v = "[v_rot]"

        # 4. Watermark (Overlay)
        if wm and os.path.exists(wm):
            # We need to load image as input 1
            # Filter: [main][watermark]overlay=x:y
            # Logic: Input 1 is watermark.
            # Pos calculations:
            # TL: 10:10, TR: W-w-10:10, BL: 10:H-h-10, BR: W-w-10:H-h-10, C: (W-w)/2:(H-h)/2
            pos_map = {
                "Top-Left": "10:10",
                "Top-Right": "main_w-overlay_w-10:10",
                "Bottom-Left": "10:main_h-overlay_h-10",
                "Bottom-Right": "main_w-overlay_w-10:main_h-overlay_h-10",
                "Center": "(main_w-overlay_w)/2:(main_h-overlay_h)/2"
            }
            p = pos_map.get(wm_pos, "10:10")
            
            # Use 'movie' filter or second input? Second input is cleaner for complex filters usually
            # But here we are constructing a single string.
            # Let's assume we pass -i wm and refer to it as [1:v]
            # Need to combine with last_v
            
            # IMPORTANT: If last_v is a stream name, use it.
            filter_complex.append(f"{last_v}[1:v]overlay={p}[v_wm]")
            last_v = "[v_wm]"

        # Assemble Command
        cmd = [FFMPEG_EXE, "-y", "-i", inp]
        if wm and os.path.exists(wm):
            cmd.extend(["-i", wm])
            
        if filter_complex:
            cmd.extend(["-filter_complex", ";".join(filter_complex)])
            # Map the final labels
            # If we touched video, map it. If not, default mapping applies but we want to be safe.
            # If we only changed audio, video might be [0:v].
            # Easier strategy: Always output to [v_out] and [a_out] if touching anything?
            
            # Let's explicitly map the last known labels
            cmd.extend(["-map", last_v.replace("[","").replace("]",""), "-map", last_a.replace("[","").replace("]","")])
        else:
            # No effects, copy (but wait, user might just want to re-encode essentially)
            cmd.extend(["-c", "copy"])

        # Codecs (if filters used, copy won't work)
        if filter_complex:
             cmd.extend(["-c:v", "libx264", "-c:a", "aac"])
        
        cmd.append(out_path)

        self.log_console(f"Tahrirlanmoqda...\nTezlik: {speed}x | Ovoz: {vol}% | Burish: {rot}")
        self.last_output_dir = os.path.dirname(out_path)
        Utils.run_ffmpeg_command(cmd, self.log_console, self.register_process)
        self.save_history(out_name, out_path, "Edited")

class HistoryFrame(BaseToolFrame):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.create_header("📜 Tarix")
        
        self.txt = ctk.CTkTextbox(self, font=("Consolas", 12))
        self.txt.grid(row=1, column=0, sticky="nsew", pady=10)
        
        ctk.CTkButton(self, text="Tozalash", fg_color="#ef4444", command=self.clear_history).grid(row=2, column=0)
        
        self.grid_rowconfigure(1, weight=1)

    def refresh(self):
        self.txt.delete("0.0", "end")
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r") as f:
                    data = json.load(f)
                    for item in reversed(data):
                        self.txt.insert("end", f"📅 {item['date']} | {item['type']}\n📂 {item['name']}\nPATH: {item['path']}\nINFO: {item['info']}\n" + "-"*50 + "\n")
            except: pass

    def clear_history(self):
        if os.path.exists(HISTORY_FILE): os.remove(HISTORY_FILE)
        self.refresh()

class SettingsFrame(BaseToolFrame):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.create_header(f"{Icons.SETTINGS} Dastur Sozlamalari")
        
        # Appearance
        frame_app = ctk.CTkFrame(self)
        frame_app.grid(row=1, column=0, sticky="nsew", pady=10)
        
        ctk.CTkLabel(frame_app, text="Mavzu (Theme):", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(20, 10))
        
        self.theme_var = ctk.StringVar(value=ctk.get_appearance_mode())
        
        r1 = ctk.CTkRadioButton(frame_app, text="Tizim (System)", variable=self.theme_var, value="System", command=self.change_theme)
        r2 = ctk.CTkRadioButton(frame_app, text="Yorug' (Light)", variable=self.theme_var, value="Light", command=self.change_theme)
        r3 = ctk.CTkRadioButton(frame_app, text="Qorong'u (Dark)", variable=self.theme_var, value="Dark", command=self.change_theme)
        
        r1.pack(anchor="w", padx=40, pady=5)
        r2.pack(anchor="w", padx=40, pady=5)
        r3.pack(anchor="w", padx=40, pady=5)
        
        # Color Theme - Requires restart usually for full effect in CTk, but we can try set_default
        ctk.CTkLabel(frame_app, text="Ranglar (Color):", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(20, 10))
        
        color_frame = ctk.CTkFrame(frame_app, fg_color="transparent")
        color_frame.pack(anchor="w", padx=40, pady=5)
        
        self.btn_blue = ctk.CTkButton(color_frame, text="Ko'k (Blue)", fg_color="#3B8ED0", width=120, command=lambda: self.change_color("blue"))
        self.btn_blue.pack(side="left", padx=5)
        
        self.btn_green = ctk.CTkButton(color_frame, text="Yashil (Green)", fg_color="#2CC985", width=120, command=lambda: self.change_color("green"))
        self.btn_green.pack(side="left", padx=5)
        
        self.btn_dark = ctk.CTkButton(color_frame, text="To'q (Dark-Blue)", fg_color="#1F6AA5", width=120, command=lambda: self.change_color("dark-blue"))
        self.btn_dark.pack(side="left", padx=5)

        ctk.CTkLabel(frame_app, text="* Rang o'zgarishi uchun dasturni qayta ishga tushiring", text_color="gray").pack(anchor="w", padx=40, pady=(5, 20))
        
        # Info
        frame_info = ctk.CTkFrame(self)
        frame_info.grid(row=2, column=0, sticky="ew", pady=20)
        ctk.CTkLabel(frame_info, text="AZOFFUZ FFMPEG UI v1.0", font=("Arial", 16, "bold")).pack(pady=10)
        ctk.CTkLabel(frame_info, text="Created by: AZOFFUZ").pack()
        ctk.CTkLabel(frame_info, text="Uses FFmpeg").pack(pady=(0, 10))

    def change_theme(self):
        mode = self.theme_var.get()
        ctk.set_appearance_mode(mode)
        save_setting("appearance", mode)

    def change_color(self, color):
        save_setting("color", color)
        messagebox.showinfo("Sozlamalar", "Rang o'zgarishi uchun dasturni qayta ishga tushiring!")

if __name__ == "__main__":
    app = App()
    app.mainloop()
