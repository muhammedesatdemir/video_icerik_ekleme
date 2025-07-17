#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Video Üzerine Kurumsal Logo/İçerik Ekleme Aracı
Cumhurbaşkanlığı İletişim Başkanlığı
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter import font as tkfont
import os
import threading
from datetime import datetime, timedelta
from PIL import Image, ImageTk, ImageDraw, ImageFont
import numpy as np
import requests
from io import BytesIO
from tkcalendar import Calendar

# MoviePy importları (video işleme için)
try:
    from moviepy.editor import VideoFileClip, ImageClip, TextClip, CompositeVideoClip
    from moviepy.video.fx.resize import resize
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False
    print("MoviePy kütüphanesi bulunamadı. Lütfen 'pip install moviepy' komutunu çalıştırın.")

class VideoOverlayTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Üzerine Kurumsal Logo/İçerik Ekleme Aracı")
        self.root.geometry("1000x800")
        self.root.resizable(True, True)
        
        # Kurumsal renk paleti (eggplant-900, eggplant-100, eggplant-200, red-DEFAULT)
        self.colors = {
            'eggplant_900': '#1a0b2e',      # Ana arka plan
            'eggplant_100': '#f3f4f6',      # Açık metin
            'eggplant_200': '#e5e7eb',      # Orta ton metin
            'red_default': '#dc2626',       # Ana aksiyon butonları
            'white': '#ffffff',
            'gray_800': '#1f2937'
        }
        
        # Değişkenler
        self.video_path = tk.StringVar()
        self.logo_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.title_text = tk.StringVar()
        self.subtitle_text = tk.StringVar()
        self.include_date = tk.BooleanVar(value=True)
        self.selected_date = tk.StringVar(value=datetime.now().strftime("%d.%m.%Y"))
        
        # Logo ayarları
        self.logo_position = tk.StringVar(value="Sağ Alt")
        self.logo_size = tk.DoubleVar(value=10.0)  # Video genişliğinin yüzdesi
        self.logo_opacity = tk.DoubleVar(value=1.0)
        
        # Metin ayarları
        self.text_position = tk.StringVar(value="Sol Üst")
        self.font_size = tk.IntVar(value=36)  # Daha büyük font
        self.text_color = tk.StringVar(value="#ffffff")  # Beyaz renk
        
        # Tarih ayarları
        self.date_position = tk.StringVar(value="Sağ Alt")
        
        self.setup_ui()
        self.load_logos()
    
    def setup_ui(self):
        """Ana kullanıcı arayüzünü kurar"""
        # Ana arka plan rengi
        self.root.configure(bg=self.colors['eggplant_900'])
        
        # Ana frame
        main_frame = tk.Frame(self.root, bg=self.colors['eggplant_900'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header bölümü
        self.create_header(main_frame)
        
        # İçerik bölümü
        content_frame = tk.Frame(main_frame, bg=self.colors['eggplant_900'])
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(20, 0))
        
        # Sol panel - Dosya seçimi ve ayarlar
        left_panel = tk.Frame(content_frame, bg=self.colors['eggplant_900'])
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Sol panel için scrollable frame
        left_canvas = tk.Canvas(left_panel, bg=self.colors['eggplant_900'], highlightthickness=0)
        left_scrollbar = tk.Scrollbar(left_panel, orient="vertical", command=left_canvas.yview)
        left_scrollable_frame = tk.Frame(left_canvas, bg=self.colors['eggplant_900'])
        
        left_scrollable_frame.bind(
            "<Configure>",
            lambda e: left_canvas.configure(scrollregion=left_canvas.bbox("all"))
        )
        
        left_canvas.create_window((0, 0), window=left_scrollable_frame, anchor="nw")
        left_canvas.configure(yscrollcommand=left_scrollbar.set)
        
        left_canvas.pack(side="left", fill="both", expand=True)
        left_scrollbar.pack(side="right", fill="y")
        
        # Sağ panel - Önizleme ve durum
        right_panel = tk.Frame(content_frame, bg=self.colors['eggplant_900'])
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        self.create_file_selection(left_scrollable_frame)
        self.create_content_settings(left_scrollable_frame)
        self.create_position_settings(left_scrollable_frame)
        self.create_output_settings(left_scrollable_frame)
        self.create_action_buttons(left_scrollable_frame)
        self.create_preview_panel(right_panel)
        self.create_status_panel(right_panel)
    
    def create_header(self, parent):
        """Header bölümünü oluşturur"""
        header_frame = tk.Frame(parent, bg=self.colors['eggplant_900'], height=100)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # Logo alanları (placeholder)
        logo_frame = tk.Frame(header_frame, bg=self.colors['eggplant_900'])
        logo_frame.pack(side=tk.LEFT, padx=20)
        
        # İletişim Başkanlığı logosu için placeholder
        self.iletisim_logo_label = tk.Label(logo_frame, text="İletişim Başkanlığı", 
                                          bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                                          font=('Arial', 12, 'bold'))
        self.iletisim_logo_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # Cumhurbaşkanlığı logosu için placeholder
        self.cumhurbaskanligi_logo_label = tk.Label(logo_frame, text="Cumhurbaşkanlığı", 
                                                  bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                                                  font=('Arial', 12, 'bold'))
        self.cumhurbaskanligi_logo_label.pack(side=tk.LEFT)
        
        # Uygulama başlığı
        title_frame = tk.Frame(header_frame, bg=self.colors['eggplant_900'])
        title_frame.pack(side=tk.RIGHT, padx=20)
        
        title_label = tk.Label(title_frame, text="Video Üzerine Kurumsal Logo/İçerik Ekleme Aracı",
                              bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                              font=('Arial', 16, 'bold'))
        title_label.pack()
    
    def create_file_selection(self, parent):
        """Dosya seçimi bölümünü oluşturur"""
        file_frame = tk.LabelFrame(parent, text="Dosya Seçimi", 
                                 bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                                 font=('Arial', 12, 'bold'))
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Video dosyası seçimi
        video_frame = tk.Frame(file_frame, bg=self.colors['eggplant_900'])
        video_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(video_frame, text="Video Dosyası:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        video_select_frame = tk.Frame(video_frame, bg=self.colors['eggplant_900'])
        video_select_frame.pack(fill=tk.X, pady=(5, 0))
        
        tk.Entry(video_select_frame, textvariable=self.video_path, state='readonly',
                bg=self.colors['gray_800'], fg=self.colors['eggplant_100'],
                font=('Arial', 9)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        tk.Button(video_select_frame, text="Gözat", command=self.select_video_file,
                 bg=self.colors['red_default'], fg=self.colors['white'],
                 font=('Arial', 9, 'bold'), relief=tk.FLAT, padx=15).pack(side=tk.RIGHT)
        
        # Logo dosyası seçimi
        logo_frame = tk.Frame(file_frame, bg=self.colors['eggplant_900'])
        logo_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(logo_frame, text="Logo Dosyası:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        logo_select_frame = tk.Frame(logo_frame, bg=self.colors['eggplant_900'])
        logo_select_frame.pack(fill=tk.X, pady=(5, 0))
        
        tk.Entry(logo_select_frame, textvariable=self.logo_path, state='readonly',
                bg=self.colors['gray_800'], fg=self.colors['eggplant_100'],
                font=('Arial', 9)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        tk.Button(logo_select_frame, text="Gözat", command=self.select_logo_file,
                 bg=self.colors['red_default'], fg=self.colors['white'],
                 font=('Arial', 9, 'bold'), relief=tk.FLAT, padx=15).pack(side=tk.RIGHT)
    
    def create_content_settings(self, parent):
        """İçerik ayarları bölümünü oluşturur"""
        content_frame = tk.LabelFrame(parent, text="İçerik Ayarları", 
                                    bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                                    font=('Arial', 12, 'bold'))
        content_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Başlık metni
        title_frame = tk.Frame(content_frame, bg=self.colors['eggplant_900'])
        title_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(title_frame, text="Başlık:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        title_entry = tk.Entry(title_frame, textvariable=self.title_text,
                bg=self.colors['gray_800'], fg=self.colors['eggplant_100'],
                font=('Arial', 10))
        title_entry.pack(fill=tk.X, pady=(5, 0))
        title_entry.bind('<KeyRelease>', self.update_preview)
        
        # Alt başlık metni
        subtitle_frame = tk.Frame(content_frame, bg=self.colors['eggplant_900'])
        subtitle_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(subtitle_frame, text="Alt Başlık:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        subtitle_entry = tk.Entry(subtitle_frame, textvariable=self.subtitle_text,
                bg=self.colors['gray_800'], fg=self.colors['eggplant_100'],
                font=('Arial', 10))
        subtitle_entry.pack(fill=tk.X, pady=(5, 0))
        subtitle_entry.bind('<KeyRelease>', self.update_preview)
        
        # Tarih ayarları
        date_frame = tk.Frame(content_frame, bg=self.colors['eggplant_900'])
        date_frame.pack(fill=tk.X, padx=10, pady=5)
        
        date_check = tk.Checkbutton(date_frame, text="Tarih Ekle", variable=self.include_date,
                      bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                      selectcolor=self.colors['gray_800'],
                      font=('Arial', 10), command=self.update_preview)
        date_check.pack(anchor=tk.W)
        
        # Tarih seçimi
        date_select_frame = tk.Frame(date_frame, bg=self.colors['eggplant_900'])
        date_select_frame.pack(fill=tk.X, pady=(5, 0))
        
        tk.Label(date_select_frame, text="Tarih Seç:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(side=tk.LEFT)
        
        # Tarih seçimi için değişken
        self.selected_date = tk.StringVar(value=datetime.now().strftime("%d.%m.%Y"))
        
        # Tarih giriş alanı
        date_entry = tk.Entry(date_select_frame, textvariable=self.selected_date,
                             bg=self.colors['gray_800'], fg=self.colors['eggplant_100'],
                             font=('Arial', 10), width=12)
        date_entry.pack(side=tk.LEFT, padx=(10, 5))
        
        # Tarih seçici butonu
        date_button = tk.Button(date_select_frame, text="📅", command=self.show_calendar,
                               bg=self.colors['red_default'], fg=self.colors['white'],
                               font=('Arial', 10, 'bold'), relief=tk.FLAT, width=3)
        date_button.pack(side=tk.LEFT)
        
        # Tarih giriş alanına tıklandığında da takvim açılsın
        date_entry.bind('<Button-1>', self.show_calendar)
    
    def create_position_settings(self, parent):
        """Konumlandırma ayarları bölümünü oluşturur"""
        position_frame = tk.LabelFrame(parent, text="Konumlandırma Ayarları", 
                                     bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                                     font=('Arial', 12, 'bold'))
        position_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Logo konumlandırma
        logo_pos_frame = tk.Frame(position_frame, bg=self.colors['eggplant_900'])
        logo_pos_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(logo_pos_frame, text="Logo Konumu:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        logo_positions = ["Sol Üst", "Sağ Üst", "Sol Alt", "Sağ Alt"]
        logo_pos_combo = ttk.Combobox(logo_pos_frame, textvariable=self.logo_position, 
                                     values=logo_positions, state='readonly', width=15)
        logo_pos_combo.pack(anchor=tk.W, pady=(5, 0))
        logo_pos_combo.bind('<<ComboboxSelected>>', self.update_preview)
        
        # Logo boyut ayarı
        logo_size_frame = tk.Frame(position_frame, bg=self.colors['eggplant_900'])
        logo_size_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(logo_size_frame, text="Logo Boyutu (%):", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        logo_size_scale = tk.Scale(logo_size_frame, from_=1, to=50, orient=tk.HORIZONTAL,
                                 variable=self.logo_size, bg=self.colors['eggplant_900'],
                                 fg=self.colors['eggplant_100'], highlightbackground=self.colors['eggplant_900'],
                                 command=self.update_preview)
        logo_size_scale.pack(fill=tk.X, pady=(5, 0))
        
        # Logo şeffaflık ayarı
        logo_opacity_frame = tk.Frame(position_frame, bg=self.colors['eggplant_900'])
        logo_opacity_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(logo_opacity_frame, text="Logo Şeffaflık:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        logo_opacity_scale = tk.Scale(logo_opacity_frame, from_=0.1, to=1.0, resolution=0.1, orient=tk.HORIZONTAL,
                                    variable=self.logo_opacity, bg=self.colors['eggplant_900'],
                                    fg=self.colors['eggplant_100'], highlightbackground=self.colors['eggplant_900'],
                                    command=self.update_preview)
        logo_opacity_scale.pack(fill=tk.X, pady=(5, 0))
        
        # Metin konumlandırma
        text_pos_frame = tk.Frame(position_frame, bg=self.colors['eggplant_900'])
        text_pos_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(text_pos_frame, text="Metin Konumu:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        text_positions = ["Sol Üst", "Sağ Üst", "Sol Alt", "Sağ Alt", "Orta"]
        text_pos_combo = ttk.Combobox(text_pos_frame, textvariable=self.text_position, 
                                     values=text_positions, state='readonly', width=15)
        text_pos_combo.pack(anchor=tk.W, pady=(5, 0))
        text_pos_combo.bind('<<ComboboxSelected>>', self.update_preview)
        
        # Tarih konumlandırma
        date_pos_frame = tk.Frame(position_frame, bg=self.colors['eggplant_900'])
        date_pos_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(date_pos_frame, text="Tarih Konumu:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        # Tarih konumu için yeni değişken
        self.date_position = tk.StringVar(value="Sağ Alt")
        
        date_positions = ["Sol Üst", "Sağ Üst", "Sol Alt", "Sağ Alt"]
        date_pos_combo = ttk.Combobox(date_pos_frame, textvariable=self.date_position, 
                                     values=date_positions, state='readonly', width=15)
        date_pos_combo.pack(anchor=tk.W, pady=(5, 0))
        date_pos_combo.bind('<<ComboboxSelected>>', self.update_preview)
        
        # Font boyutu ayarı
        font_size_frame = tk.Frame(position_frame, bg=self.colors['eggplant_900'])
        font_size_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(font_size_frame, text="Font Boyutu:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        font_size_scale = tk.Scale(font_size_frame, from_=12, to=72, orient=tk.HORIZONTAL,
                                 variable=self.font_size, bg=self.colors['eggplant_900'],
                                 fg=self.colors['eggplant_100'], highlightbackground=self.colors['eggplant_900'],
                                 command=self.update_preview)
        font_size_scale.pack(fill=tk.X, pady=(5, 0))
    
    def create_output_settings(self, parent):
        """Çıktı ayarları bölümünü oluşturur"""
        output_frame = tk.LabelFrame(parent, text="Çıktı Ayarları", 
                                   bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                                   font=('Arial', 12, 'bold'))
        output_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Çıktı klasörü seçimi
        output_select_frame = tk.Frame(output_frame, bg=self.colors['eggplant_900'])
        output_select_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(output_select_frame, text="Çıktı Klasörü:", 
                bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                font=('Arial', 10)).pack(anchor=tk.W)
        
        output_buttons_frame = tk.Frame(output_select_frame, bg=self.colors['eggplant_900'])
        output_buttons_frame.pack(fill=tk.X, pady=(5, 0))
        
        tk.Entry(output_buttons_frame, textvariable=self.output_path, state='readonly',
                bg=self.colors['gray_800'], fg=self.colors['eggplant_100'],
                font=('Arial', 9)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        tk.Button(output_buttons_frame, text="Klasör Seç", command=self.select_output_folder,
                 bg=self.colors['red_default'], fg=self.colors['white'],
                 font=('Arial', 9, 'bold'), relief=tk.FLAT, padx=15).pack(side=tk.RIGHT)
    
    def create_action_buttons(self, parent):
        """Aksiyon butonları bölümünü oluşturur"""
        action_frame = tk.Frame(parent, bg=self.colors['eggplant_900'])
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Video Oluştur butonu
        self.create_video_btn = tk.Button(action_frame, text="Video Oluştur", 
                                        command=self.start_video_processing,
                                        bg=self.colors['red_default'], fg=self.colors['white'],
                                        font=('Arial', 14, 'bold'), relief=tk.FLAT,
                                        padx=30, pady=10)
        self.create_video_btn.pack(pady=10)
        
        # İlerleme çubuğu
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(action_frame, variable=self.progress_var, 
                                           maximum=100, length=300)
        self.progress_bar.pack(pady=(10, 0))
    
    def create_preview_panel(self, parent):
        """Önizleme paneli bölümünü oluşturur"""
        preview_frame = tk.LabelFrame(parent, text="Önizleme", 
                                    bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                                    font=('Arial', 12, 'bold'))
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Önizleme canvas
        self.preview_canvas = tk.Canvas(preview_frame, width=400, height=300,
                                      bg=self.colors['gray_800'], highlightthickness=0)
        self.preview_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Önizleme bilgileri
        self.preview_info = tk.Label(preview_frame, text="Video ve logo seçin",
                                   bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                                   font=('Arial', 10))
        self.preview_info.pack(pady=(0, 10))
    
    def create_status_panel(self, parent):
        """Durum paneli bölümünü oluşturur"""
        status_frame = tk.LabelFrame(parent, text="İşlem Durumu", 
                                   bg=self.colors['eggplant_900'], fg=self.colors['eggplant_100'],
                                   font=('Arial', 12, 'bold'))
        status_frame.pack(fill=tk.BOTH, expand=True)
        
        # Durum metni
        self.status_text = tk.Text(status_frame, height=10, width=40,
                                 bg=self.colors['gray_800'], fg=self.colors['eggplant_100'],
                                 font=('Arial', 10), wrap=tk.WORD)
        self.status_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(status_frame, command=self.status_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.status_text.config(yscrollcommand=scrollbar.set)
        
        # Başlangıç mesajı
        self.update_status("Uygulama hazır. Video ve logo dosyalarını seçin.")
    
    def load_logos(self):
        """Kurumsal logoları yükler"""
        # Bu fonksiyon daha sonra gerçek logo dosyalarını yükleyecek
        # Şimdilik placeholder olarak bırakıyoruz
        pass
    
    def select_video_file(self):
        """Video dosyası seçimi"""
        file_path = filedialog.askopenfilename(
            title="Video Dosyası Seç",
            filetypes=[
                ("Video dosyaları", "*.mp4 *.avi *.mov *.mkv"),
                ("MP4 dosyaları", "*.mp4"),
                ("AVI dosyaları", "*.avi"),
                ("MOV dosyaları", "*.mov"),
                ("Tüm dosyalar", "*.*")
            ]
        )
        if file_path:
            self.video_path.set(file_path)
            self.update_status(f"Video dosyası seçildi: {os.path.basename(file_path)}")
            self.update_preview()
    
    def select_logo_file(self):
        """Logo dosyası seçimi"""
        file_path = filedialog.askopenfilename(
            title="Logo Dosyası Seç",
            filetypes=[
                ("PNG dosyaları", "*.png"),
                ("JPG dosyaları", "*.jpg *.jpeg"),
                ("Tüm dosyalar", "*.*")
            ]
        )
        if file_path:
            self.logo_path.set(file_path)
            self.update_status(f"Logo dosyası seçildi: {os.path.basename(file_path)}")
            self.update_preview()
    
    def select_output_folder(self):
        """Çıktı klasörü seçimi"""
        folder_path = filedialog.askdirectory(title="Çıktı Klasörü Seç")
        if folder_path:
            self.output_path.set(folder_path)
            self.update_status(f"Çıktı klasörü seçildi: {folder_path}")
    
    def show_calendar(self, event=None):
        """Takvim penceresini gösterir"""
        # Takvim penceresi oluştur
        calendar_window = tk.Toplevel(self.root)
        calendar_window.title("Tarih Seç")
        calendar_window.geometry("300x250")
        calendar_window.configure(bg=self.colors['eggplant_900'])
        calendar_window.resizable(False, False)
        
        # Pencereyi merkeze yerleştir
        calendar_window.transient(self.root)
        calendar_window.grab_set()
        
        # Takvim widget'ı
        cal = Calendar(calendar_window, 
                      selectmode='day',
                      date_pattern='dd.mm.yyyy',
                      background=self.colors['eggplant_900'],
                      foreground=self.colors['eggplant_100'],
                      headersbackground=self.colors['red_default'],
                      headersforeground=self.colors['white'],
                      selectbackground=self.colors['red_default'],
                      selectforeground=self.colors['white'],
                      normalbackground=self.colors['gray_800'],
                      normalforeground=self.colors['eggplant_100'],
                      weekendbackground=self.colors['gray_800'],
                      weekendforeground=self.colors['eggplant_100'],
                      othermonthbackground=self.colors['eggplant_900'],
                      othermonthforeground=self.colors['eggplant_200'])
        
        cal.pack(padx=10, pady=10)
        
        # Seçim butonu
        def select_date():
            selected_date = cal.get_date()
            self.selected_date.set(selected_date)
            self.update_preview()
            calendar_window.destroy()
        
        select_button = tk.Button(calendar_window, text="Seç", command=select_date,
                                bg=self.colors['red_default'], fg=self.colors['white'],
                                font=('Arial', 10, 'bold'), relief=tk.FLAT,
                                padx=20, pady=5)
        select_button.pack(pady=10)
        
        # İptal butonu
        cancel_button = tk.Button(calendar_window, text="İptal", command=calendar_window.destroy,
                                bg=self.colors['gray_800'], fg=self.colors['eggplant_100'],
                                font=('Arial', 10), relief=tk.FLAT,
                                padx=20, pady=5)
        cancel_button.pack(pady=(0, 10))
    
    def update_preview(self, event=None):
        """Önizleme panelini günceller"""
        try:
            # Canvas'ı temizle
            self.preview_canvas.delete("all")
            
            # Video bilgisi
            video_info = ""
            if self.video_path.get():
                video_info += f"Video: {os.path.basename(self.video_path.get())}\n"
            
            # Logo bilgisi
            if self.logo_path.get():
                video_info += f"Logo: {os.path.basename(self.logo_path.get())}\n"
            
            # Metin bilgisi
            if self.title_text.get():
                video_info += f"Başlık: {self.title_text.get()}\n"
            
            if self.subtitle_text.get():
                video_info += f"Alt Başlık: {self.subtitle_text.get()}\n"
            
            # Tarih bilgisi
            if self.include_date.get():
                date_text = self.selected_date.get()
                video_info += f"Tarih: {date_text}\n"
            
            # Konumlandırma bilgisi
            video_info += f"Logo Konumu: {self.logo_position.get()}\n"
            video_info += f"Metin Konumu: {self.text_position.get()}\n"
            video_info += f"Tarih Konumu: {self.date_position.get()}\n"
            video_info += f"Logo Boyutu: %{self.logo_size.get()}\n"
            video_info += f"Logo Şeffaflık: {self.logo_opacity.get():.1f}"
            
            # Önizleme bilgisini güncelle
            self.preview_info.config(text=video_info)
            
            # Basit bir video frame önizlemesi çiz
            canvas_width = self.preview_canvas.winfo_width()
            canvas_height = self.preview_canvas.winfo_height()
            
            if canvas_width > 1 and canvas_height > 1:
                # Video frame'i temsil eden dikdörtgen
                self.preview_canvas.create_rectangle(10, 10, canvas_width-10, canvas_height-10, 
                                                   outline=self.colors['eggplant_100'], width=2)
                
                # Logo pozisyonu gösterimi
                logo_size = int(canvas_width * 0.15)
                if self.logo_position.get() == "Sol Üst":
                    self.preview_canvas.create_rectangle(20, 20, 20+logo_size, 20+logo_size//2, 
                                                       fill=self.colors['red_default'], outline=self.colors['white'])
                elif self.logo_position.get() == "Sağ Üst":
                    self.preview_canvas.create_rectangle(canvas_width-20-logo_size, 20, canvas_width-20, 20+logo_size//2, 
                                                       fill=self.colors['red_default'], outline=self.colors['white'])
                elif self.logo_position.get() == "Sol Alt":
                    self.preview_canvas.create_rectangle(20, canvas_height-20-logo_size//2, 20+logo_size, canvas_height-20, 
                                                       fill=self.colors['red_default'], outline=self.colors['white'])
                elif self.logo_position.get() == "Sağ Alt":
                    self.preview_canvas.create_rectangle(canvas_width-20-logo_size, canvas_height-20-logo_size//2, canvas_width-20, canvas_height-20, 
                                                       fill=self.colors['red_default'], outline=self.colors['white'])
                
                # Metin pozisyonu gösterimi
                if self.title_text.get() or self.subtitle_text.get():
                    text_x, text_y = 20, 20
                    if self.text_position.get() == "Sağ Üst":
                        text_x = canvas_width - 150
                    elif self.text_position.get() == "Sol Alt":
                        text_y = canvas_height - 60
                    elif self.text_position.get() == "Sağ Alt":
                        text_x = canvas_width - 150
                        text_y = canvas_height - 60
                    elif self.text_position.get() == "Orta":
                        text_x = canvas_width // 2 - 75
                        text_y = canvas_height // 2 - 30
                    
                    self.preview_canvas.create_text(text_x, text_y, text="Metin", 
                                                  fill=self.colors['eggplant_100'], font=('Arial', 12, 'bold'))
                
                # Tarih gösterimi
                if self.include_date.get():
                    date_x, date_y = canvas_width-50, canvas_height-20
                    if self.date_position.get() == "Sol Üst":
                        date_x, date_y = 50, 20
                    elif self.date_position.get() == "Sağ Üst":
                        date_x, date_y = canvas_width-50, 20
                    elif self.date_position.get() == "Sol Alt":
                        date_x, date_y = 50, canvas_height-20
                    elif self.date_position.get() == "Sağ Alt":
                        date_x, date_y = canvas_width-50, canvas_height-20
                    
                    self.preview_canvas.create_text(date_x, date_y, text="Tarih", 
                                                  fill=self.colors['eggplant_100'], font=('Arial', 10))
        
        except Exception as e:
            self.update_status(f"Önizleme güncelleme hatası: {str(e)}")
    
    def update_status(self, message):
        """Durum mesajını günceller"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.status_text.see(tk.END)
        self.root.update_idletasks()
    
    def start_video_processing(self):
        """Video işleme sürecini başlatır"""
        if not self.video_path.get():
            messagebox.showerror("Hata", "Lütfen bir video dosyası seçin.")
            return
        
        if not self.logo_path.get():
            messagebox.showerror("Hata", "Lütfen bir logo dosyası seçin.")
            return
        
        if not self.output_path.get():
            messagebox.showerror("Hata", "Lütfen bir çıktı klasörü seçin.")
            return
        
        if not MOVIEPY_AVAILABLE:
            messagebox.showerror("Hata", "MoviePy kütüphanesi bulunamadı. Lütfen 'pip install moviepy' komutunu çalıştırın.")
            return
        
        # İşlemi ayrı bir thread'de başlat
        self.create_video_btn.config(state=tk.DISABLED)
        self.progress_var.set(0)
        
        thread = threading.Thread(target=self.process_video)
        thread.daemon = True
        thread.start()
    
    def process_video(self):
        """Video işleme fonksiyonu"""
        try:
            self.update_status("Video işleme başlatılıyor...")
            self.progress_var.set(10)
            
            # Video dosyasını yükle
            self.update_status("Video dosyası yükleniyor...")
            video = VideoFileClip(self.video_path.get())
            self.progress_var.set(30)
            
            # Overlay listesi
            overlays = []
            
            # Logo overlay
            if self.logo_path.get():
                self.update_status("Logo ekleniyor...")
                logo_clip = self.create_logo_overlay(video)
                if logo_clip:
                    overlays.append(logo_clip)
                self.progress_var.set(50)
            
            # Metin overlay
            if self.title_text.get().strip() or self.subtitle_text.get().strip():
                self.update_status(f"Metin ekleniyor... Başlık: '{self.title_text.get()}', Alt başlık: '{self.subtitle_text.get()}'")
                text_clips = self.create_text_overlays(video)
                self.update_status(f"Oluşturulan metin clip sayısı: {len(text_clips)}")
                
                # Geçerli clip'leri kontrol et ve ekle
                valid_text_clips = []
                for i, clip in enumerate(text_clips):
                    if clip and clip.w > 0 and clip.h > 0:
                        valid_text_clips.append(clip)
                        self.update_status(f"Geçerli metin clip {i+1} eklendi: {clip.size}")
                    else:
                        self.update_status(f"Geçersiz metin clip {i+1} atlandı")
                
                overlays.extend(valid_text_clips)
                self.progress_var.set(70)
            
            # Tarih overlay
            if self.include_date.get() and self.selected_date.get().strip():
                self.update_status(f"Tarih ekleniyor... Seçilen tarih: '{self.selected_date.get()}'")
                date_clip = self.create_date_overlay(video)
                if date_clip and date_clip.w > 0 and date_clip.h > 0:
                    overlays.append(date_clip)
                    self.update_status(f"Tarih clip başarıyla eklendi: {date_clip.size}")
                else:
                    self.update_status("Tarih clip geçersiz, eklenmedi!")
                self.progress_var.set(85)
            
            # Tüm overlay'leri birleştir
            if overlays:
                final_video = CompositeVideoClip([video] + overlays)
            else:
                final_video = video
            
            # Video kaydet
            self.update_status("Video kaydediliyor...")
            output_filename = f"processed_video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
            output_path = os.path.join(self.output_path.get(), output_filename)
            
            final_video.write_videofile(output_path, codec='libx264', audio_codec='aac')
            
            self.progress_var.set(100)
            self.update_status(f"Video başarıyla oluşturuldu: {output_filename}")
            
            # Temizlik
            video.close()
            final_video.close()
            for overlay in overlays:
                overlay.close()
            
        except Exception as e:
            self.update_status(f"Hata oluştu: {str(e)}")
            messagebox.showerror("Hata", f"Video işleme sırasında hata oluştu:\n{str(e)}")
        
        finally:
            self.create_video_btn.config(state=tk.NORMAL)
    
    def create_logo_overlay(self, video):
        """Logo overlay oluşturur"""
        try:
            self.update_status(f"Logo dosyası yükleniyor: {self.logo_path.get()}")
            
            # Logo dosyasını yükle
            logo = ImageClip(self.logo_path.get())
            self.update_status(f"Logo yüklendi. Orijinal boyut: {logo.w}x{logo.h}")
            
            # Logo boyutunu ayarla
            video_width = video.w
            logo_width = int(video_width * (self.logo_size.get() / 100))
            self.update_status(f"Video genişliği: {video_width}, Logo genişliği: {logo_width}")
            
            # Logo boyutunu ayarla
            logo_height = int(logo_width * logo.h / logo.w)
            logo = logo.resize((logo_width, logo_height))
            self.update_status(f"Logo yeniden boyutlandırıldı: {logo.w}x{logo.h}")
            
            # Logo konumunu ayarla
            position = self.get_position_coordinates(self.logo_position.get(), video, logo)
            self.update_status(f"Logo konumu: {position}")
            logo = logo.set_position(position)
            
            # Logo şeffaflığını ayarla
            if self.logo_opacity.get() < 1.0:
                logo = logo.set_opacity(self.logo_opacity.get())
                self.update_status(f"Logo şeffaflığı: {self.logo_opacity.get()}")
            
            # Video süresine ayarla
            logo = logo.set_duration(video.duration)
            self.update_status("Logo clip başarıyla oluşturuldu")
            
            return logo
            
        except Exception as e:
            self.update_status(f"Logo overlay hatası: {str(e)}")
            import traceback
            self.update_status(f"Logo hata detayı: {traceback.format_exc()}")
            return None
    
    def create_text_overlays(self, video):
        """Başlık ve alt başlık metinlerini PIL ile oluşturur"""
        text_clips = []
        try:
            W, H = video.w, video.h
            fontsize = self.font_size.get()

            def create_text_image(text, fontsize):
                # Font dosyası yolu - Windows için
                font_path = "C:/Windows/Fonts/arial.ttf"  # Windows gerçek font yolu
                
                try:
                    font = ImageFont.truetype(font_path, fontsize)
                    self.update_status(f"Font yüklendi: {font_path}")
                except Exception as e:
                    self.update_status(f"Font yükleme hatası: {e}")
                    # Eğer arial.ttf bulunamazsa, varsayılan font kullan
                    try:
                        font = ImageFont.load_default()
                        self.update_status("Varsayılan font kullanılıyor")
                    except:
                        font = None
                        self.update_status("Font bulunamadı, metin oluşturulamayabilir")
                
                # Metin boyutunu hesapla
                dummy_img = Image.new("RGB", (W, H), color=0)
                draw = ImageDraw.Draw(dummy_img)
                
                if font:
                    text_size = draw.textbbox((0, 0), text, font=font)
                    width = text_size[2] - text_size[0] + 20
                    height = text_size[3] - text_size[1] + 20
                else:
                    # Font yoksa tahmini boyut
                    width = len(text) * fontsize + 20
                    height = fontsize + 20
                
                # Metin görüntüsü oluştur
                img = Image.new("RGB", (width, height), (0, 0, 0))
                draw = ImageDraw.Draw(img)
                
                if font:
                    draw.text((10, 10), text, font=font, fill=(255, 255, 255))
                else:
                    draw.text((10, 10), text, fill=(255, 255, 255))
                
                return img

            # Başlık
            title = self.title_text.get().strip()
            if title:
                self.update_status(f"Başlık PIL ile oluşturuluyor: '{title}'")
                img = create_text_image(title, fontsize)
                clip = ImageClip(np.array(img)).set_duration(video.duration)
                clip = clip.set_position(self.get_text_position_coordinates(self.text_position.get(), video, clip))
                text_clips.append(clip)
                self.update_status(f"Başlık clip oluşturuldu: {clip.size}")

            # Alt başlık
            subtitle = self.subtitle_text.get().strip()
            if subtitle:
                self.update_status(f"Alt başlık PIL ile oluşturuluyor: '{subtitle}'")
                img = create_text_image(subtitle, max(16, fontsize - 12))
                clip = ImageClip(np.array(img)).set_duration(video.duration)
                pos = self.get_text_position_coordinates(self.text_position.get(), video, clip)
                # Alt başlığı biraz alta kaydır
                pos = (pos[0], pos[1] + 60)
                clip = clip.set_position(pos)
                text_clips.append(clip)
                self.update_status(f"Alt başlık clip oluşturuldu: {clip.size}")

        except Exception as e:
            self.update_status(f"create_text_overlays (PIL) hatası: {e}")
            import traceback
            self.update_status(traceback.format_exc())

        return text_clips
    
    def create_date_overlay(self, video):
        """Tarih metnini PIL ile oluşturur"""
        try:
            date_text = self.selected_date.get().strip()
            if not date_text:
                self.update_status("Tarih boş, overlay oluşturulmayacak.")
                return None

            self.update_status(f"Tarih PIL ile oluşturuluyor: '{date_text}'")
            
            # Font dosyası yolu - Windows için
            font_path = "C:/Windows/Fonts/arial.ttf"  # Windows gerçek font yolu
            
            try:
                font = ImageFont.truetype(font_path, max(20, self.font_size.get() - 8))
                self.update_status(f"Tarih font yüklendi: {font_path}")
            except Exception as e:
                self.update_status(f"Tarih font yükleme hatası: {e}")
                # Eğer arial.ttf bulunamazsa, varsayılan font kullan
                try:
                    font = ImageFont.load_default()
                    self.update_status("Tarih için varsayılan font kullanılıyor")
                except:
                    font = None
                    self.update_status("Tarih font bulunamadı")

            W, H = video.w, video.h

            # Metin boyutunu hesapla
            dummy = Image.new("RGB", (W, H), color=0)
            draw = ImageDraw.Draw(dummy)
            
            if font:
                text_size = draw.textbbox((0, 0), date_text, font=font)
                width = text_size[2] - text_size[0] + 20
                height = text_size[3] - text_size[1] + 20
            else:
                # Font yoksa tahmini boyut
                width = len(date_text) * max(20, self.font_size.get() - 8) + 20
                height = max(20, self.font_size.get() - 8) + 20
            
            # Tarih görüntüsü oluştur
            img = Image.new("RGB", (width, height), (0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            if font:
                draw.text((10, 10), date_text, font=font, fill=(255, 255, 255))
            else:
                draw.text((10, 10), date_text, fill=(255, 255, 255))

            clip = ImageClip(np.array(img)).set_duration(video.duration)
            pos = self.get_date_position_coordinates(self.date_position.get(), video, clip)
            clip = clip.set_position(pos)
            
            self.update_status(f"Tarih clip oluşturuldu: {clip.size}")
            return clip

        except Exception as e:
            self.update_status(f"create_date_overlay (PIL) hatası: {e}")
            import traceback
            self.update_status(traceback.format_exc())

        return None
    
    def get_position_coordinates(self, position, video, clip):
        """Logo için konum koordinatlarını döndürür"""
        video_w, video_h = video.w, video.h
        clip_w, clip_h = clip.w, clip.h
        
        if position == "Sol Üst":
            return (20, 20)
        elif position == "Sağ Üst":
            return (video_w - clip_w - 20, 20)
        elif position == "Sol Alt":
            return (20, video_h - clip_h - 20)
        elif position == "Sağ Alt":
            return (video_w - clip_w - 20, video_h - clip_h - 20)
        else:
            return (20, 20)  # Varsayılan
    
    def get_text_position_coordinates(self, position, video, clip):
        """Metin için konum koordinatlarını döndürür"""
        video_w, video_h = video.w, video.h
        clip_w, clip_h = clip.w, clip.h
        
        if position == "Sol Üst":
            return (20, 20)
        elif position == "Sağ Üst":
            return (video_w - clip_w - 20, 20)
        elif position == "Sol Alt":
            return (20, video_h - clip_h - 20)
        elif position == "Sağ Alt":
            return (video_w - clip_w - 20, video_h - clip_h - 20)
        elif position == "Orta":
            return ((video_w - clip_w) // 2, (video_h - clip_h) // 2)
        else:
            return (20, 20)  # Varsayılan
    
    def get_date_position_coordinates(self, position, video, clip):
        """Tarih için konum koordinatlarını döndürür"""
        video_w, video_h = video.w, video.h
        clip_w, clip_h = clip.w, clip.h
        
        if position == "Sol Üst":
            return (20, 20)
        elif position == "Sağ Üst":
            return (video_w - clip_w - 20, 20)
        elif position == "Sol Alt":
            return (20, video_h - clip_h - 20)
        elif position == "Sağ Alt":
            return (video_w - clip_w - 20, video_h - clip_h - 20)
        else:
            return (video_w - clip_w - 20, video_h - clip_h - 20)  # Varsayılan: Sağ Alt

def main():
    """Ana fonksiyon"""
    root = tk.Tk()
    app = VideoOverlayTool(root)
    root.mainloop()

if __name__ == "__main__":
    main() 