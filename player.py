import customtkinter as ctk
from tkinter import simpledialog, messagebox, Toplevel
from PIL import Image
import pygame
import os
from mutagen.mp3 import MP3
import db
import styles
import settings

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class PlayerWindow:
    def __init__(self, ana_pencere, kullanici_id, kullanici_adi, cikis_callback):
        self.ana_pencere = ana_pencere
        self.kullanici_id = kullanici_id
        self.kullanici_adi = kullanici_adi
        self.cikis_callback = cikis_callback

        self.ana_pencere.title(f"Soniq Music Player - {kullanici_adi}")
        self.ana_pencere.geometry("1100x700")

        self.ana_pencere.configure(fg_color=styles.ARKA_PLAN_RENGI)

        pygame.mixer.init()

        self.mevcut_sarkilar = []
        self.oynatma_listeleri = []
        self.sarki_butonlari = []
        self.duraklatildi = False
        self.caliyor = False
        self.sarki_uzunlugu = 0
        self.surukleniyor = False
        self.secili_sarki_index = None
        self.calan_sarki_index = None
        self.baslangic_zamani = 0


        self.sessiz_mod = False
        self.son_ses_seviyesi = 0.5

        self.ikonlari_yukle()
        self.arayuzu_kur()
        self.tum_sarkilari_yukle()
        self.listeleri_yenile()

        pygame.mixer.music.set_volume(0.5)

    def ikonlari_yukle(self):
        icon_path = "assets/icons"

        def load_icon(name, size):
            try:
                return ctk.CTkImage(light_image=Image.open(os.path.join(icon_path, name)), size=size)
            except:
                return None

        self.icon_play = load_icon("play.png", (30, 30))
        self.icon_pause = load_icon("pause.png", (30, 30))
        self.icon_stop = load_icon("stop.png", (24, 24))
        self.icon_next_track = load_icon("nextsong.png", (20, 20))
        self.icon_prev_track = load_icon("prevsong.png", (20, 20))
        self.icon_seek_forward = load_icon("next.png", (20, 20))
        self.icon_seek_back = load_icon("prev.png", (20, 20))
        self.icon_user = load_icon("user.png", (35, 35))
        self.icon_settings = load_icon("settings.png", (20, 20))
        self.icon_app_logo = load_icon("app_logo.png", (30, 30))
        self.icon_plus = load_icon("plus.png", (16, 16))
        self.icon_minus = load_icon("minus.png", (16, 16))

        self.icon_vol_high = load_icon("volume.png", (16, 16))
        self.icon_vol_low = load_icon("volume_low.png", (16, 16))
        self.icon_vol_mute = load_icon("volume_mute.png", (16, 16))
        

        self.icon_vol = self.icon_vol_high

    def arayuzu_kur(self):
        self.ana_pencere.grid_columnconfigure(1, weight=1)
        self.ana_pencere.grid_rowconfigure(0, weight=1)
        self.ana_pencere.grid_rowconfigure(1, weight=0)

        self.sidebar = ctk.CTkFrame(self.ana_pencere, width=230, corner_radius=0,
                                    fg_color=styles.YAN_PANEL_RENGI)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        profil_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent", corner_radius=0, cursor="hand2")
        profil_frame.pack(fill="x", side="top", ipady=10, pady=10)
        profil_frame.bind("<Button-1>", self.cikis_yap)

        ctk.CTkLabel(profil_frame, text="", image=self.icon_user).pack(side="left", padx=10)

        yazi_frame = ctk.CTkFrame(profil_frame, fg_color="transparent")
        yazi_frame.pack(side="left")

        ctk.CTkLabel(yazi_frame, text=self.kullanici_adi, font=("Helvetica", 12, "bold"),
                     text_color=styles.YAZI_RENGI).pack(anchor="w")
        ctk.CTkLabel(yazi_frame, text="Çıkış Yap ->", font=("Helvetica", 10),
                     text_color="gray").pack(anchor="w")

        ctk.CTkFrame(self.sidebar, height=2, fg_color=styles.VURGU_RENGI).pack(fill="x", padx=20, pady=5)

        self.playlist_frame = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent")
        self.playlist_frame.pack(fill="both", expand=True, padx=10, pady=5)

        btn_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkButton(btn_frame, text="Yeni Liste", image=self.icon_plus, fg_color=styles.VURGU_RENGI,
                      hover_color="#630b28", width=90, font=("Helvetica", 11), command=self.liste_olustur).pack(
            side="left", padx=2)

        ctk.CTkButton(btn_frame, text="Sil", image=self.icon_minus, fg_color="#A64B2A",
                      hover_color="#8a3e23", width=60, font=("Helvetica", 11), command=self.liste_sil).pack(side="left",
                                                                                                            padx=2)

        ctk.CTkButton(self.sidebar, text="Tüm Şarkılar", fg_color="transparent", border_width=1,
                      border_color=styles.YAZI_RENGI,
                      text_color=styles.YAZI_RENGI, hover_color=("gray80", "gray30"),
                      font=("Helvetica", 11, "bold"), command=self.tum_sarkilari_yukle).pack(fill="x", padx=20, pady=10)

        ctk.CTkButton(self.sidebar, text="  Ayarlar", image=self.icon_settings, anchor="w",
                      fg_color="transparent", text_color=styles.YAZI_RENGI, hover_color=("gray80", "gray30"),
                      command=self.ayarlari_ac).pack(side="bottom", fill="x", padx=10, pady=20)

        self.main_area = ctk.CTkFrame(self.ana_pencere, fg_color=styles.ARKA_PLAN_RENGI, corner_radius=0)
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

        header = ctk.CTkFrame(self.main_area, fg_color="transparent")
        header.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(header, text="ŞARKI LİSTESİ", font=("Helvetica", 22, "bold"), text_color=styles.VURGU_RENGI).pack(
            side="left")

        ctk.CTkButton(header, text="Seçili Şarkıyı Ekle...", command=self.popup_listeye_ekle,
                      fg_color=styles.VURGU_RENGI, hover_color="#630b28", font=("Helvetica", 11)).pack(side="right")

        self.song_list_frame = ctk.CTkScrollableFrame(self.main_area, fg_color=("white", "#2b2b2b"), corner_radius=10)
        self.song_list_frame.pack(fill="both", expand=True)

        self.bottom_bar = ctk.CTkFrame(self.ana_pencere, height=100, fg_color=styles.YAN_PANEL_RENGI, corner_radius=0)
        self.bottom_bar.grid(row=1, column=0, columnspan=2, sticky="ew")

        ctk.CTkFrame(self.bottom_bar, height=3, fg_color=styles.VURGU_RENGI).pack(fill="x", side="top")

        info_frame = ctk.CTkFrame(self.bottom_bar, fg_color="transparent", width=250)
        info_frame.pack(side="left", padx=20, fill="y")

        self.lbl_sarki_adi = ctk.CTkLabel(info_frame, text="Müzik Seçilmedi", font=("Helvetica", 13, "bold"),
                                          text_color=styles.YAZI_RENGI, anchor="w")
        self.lbl_sarki_adi.pack(side="top", pady=(20, 0), anchor="w")
        ctk.CTkLabel(info_frame, text="Şimdi Çalıyor", font=("Helvetica", 10), text_color="gray").pack(side="top",
                                                                                                       anchor="w")

        control_frame = ctk.CTkFrame(self.bottom_bar, fg_color="transparent")
        control_frame.pack(side="right", padx=20, fill="y", pady=10)

        btns = ctk.CTkFrame(control_frame, fg_color="transparent")
        btns.pack(side="top")


        self.create_icon_btn(btns, self.icon_prev_track, self.onceki_sarki)
        self.create_icon_btn(btns, self.icon_seek_back, lambda: self.sarki_sar(-10))
        self.create_icon_btn(btns, self.icon_stop, self.sarki_durdur)

        self.btn_oynat = ctk.CTkButton(btns, image=self.icon_play, text="", width=50, height=50,
                                       fg_color="transparent", hover_color=("gray80", "gray30"),
                                       command=self.sarki_oynat)
        self.btn_oynat.pack(side="left", padx=10)

        self.btn_duraklat = ctk.CTkButton(btns, image=self.icon_pause, text="", width=40, height=40,
                                          fg_color="transparent", hover_color=("gray80", "gray30"),
                                          command=self.sarki_duraklat)
        self.btn_duraklat.pack(side="left", padx=5)

        self.create_icon_btn(btns, self.icon_seek_forward, lambda: self.sarki_sar(10))
        self.create_icon_btn(btns, self.icon_next_track, self.sonraki_sarki)

        vol_frame = ctk.CTkFrame(btns, fg_color="transparent")
        vol_frame.pack(side="left", padx=(20, 0))

        self.btn_ses = ctk.CTkButton(vol_frame, text="", image=self.icon_vol, width=24, height=24,
                                     fg_color="transparent", hover_color=("gray80", "gray30"),
                                     command=self.ses_ac_kapa)
        self.btn_ses.pack(side="left", padx=(0, 5))

        self.vol_slider = ctk.CTkSlider(vol_frame, from_=0, to=1, width=80, command=self.ses_ayarla,
                                        button_color=styles.VURGU_RENGI, progress_color=styles.VURGU_RENGI)
        self.vol_slider.set(0.5)
        self.vol_slider.pack(side="left", padx=5)

        slider_cont = ctk.CTkFrame(control_frame, fg_color="transparent")
        slider_cont.pack(side="bottom", fill="x", pady=(5, 0))

        self.lbl_gecen = ctk.CTkLabel(slider_cont, text="00:00", text_color=styles.YAZI_RENGI, font=("Arial", 10))
        self.lbl_gecen.pack(side="left", padx=5)

        self.slider = ctk.CTkSlider(slider_cont, from_=0, to=100, width=350, height=14,
                                    button_color=styles.VURGU_RENGI, progress_color=styles.VURGU_RENGI,
                                    button_hover_color="#A01240", command=self.slider_hareket)
        self.slider.set(0)
        self.slider.pack(side="left", padx=5)
        self.slider.bind("<Button-1>", self.slider_tiklandi)
        self.slider.bind("<ButtonRelease-1>", self.slider_birakti)

        self.lbl_toplam = ctk.CTkLabel(slider_cont, text="00:00", text_color=styles.YAZI_RENGI, font=("Arial", 10))
        self.lbl_toplam.pack(side="right", padx=5)

    def ayarlari_ac(self):
        settings.SettingsWindow(self.ana_pencere, self.kullanici_id, self.cikis_callback)

    def create_icon_btn(self, parent, icon, command):
        btn = ctk.CTkButton(parent, text="", image=icon, width=32, height=32,
                            fg_color="transparent", hover_color=("gray80", "gray30"), command=command)
        btn.pack(side="left", padx=5)
        return btn

    def listeyi_ekrana_bas(self):
        for widget in self.song_list_frame.winfo_children():
            widget.destroy()

        self.sarki_butonlari = []

        for index, sarki in enumerate(self.mevcut_sarkilar):
            sarki_baslik = sarki[1]
            bg_color = "transparent"

            row = ctk.CTkFrame(self.song_list_frame, fg_color=bg_color)
            row.pack(fill="x", pady=2)

            btn = ctk.CTkButton(row, text=f" {index + 1}.  {sarki_baslik}", anchor="w",
                                fg_color="transparent", text_color=styles.YAZI_RENGI,
                                hover_color=("gray90", "gray30"),
                                height=35, font=("Helvetica", 12),
                                command=lambda idx=index: self.sarki_sec(idx))
            btn.pack(side="left", fill="x", expand=True)
            btn.bind("<Double-1>", lambda event, idx=index: self.sarki_cift_tikla(idx))
            self.sarki_butonlari.append(btn)

            lbl_playing = ctk.CTkLabel(row, text="▶", font=("Arial", 14, "bold"), text_color=styles.VURGU_RENGI)
            lbl_playing.pack(side="right", padx=10)
            lbl_playing.pack_forget()

            btn.playing_icon = lbl_playing

        if self.calan_sarki_index is not None and self.calan_sarki_index < len(self.sarki_butonlari):
            self.aktif_sarkiyi_vurgula(self.calan_sarki_index)


    def aktif_sarkiyi_vurgula(self, aktif_index):
        for i, btn in enumerate(self.sarki_butonlari):
            if i == self.secili_sarki_index:
                btn.configure(fg_color=styles.VURGU_RENGI, text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color=styles.YAZI_RENGI)

            if i == aktif_index:
                btn.playing_icon.pack(side="right", padx=10)
            else:
                btn.playing_icon.pack_forget()


    def sarki_sec(self, index):
        self.secili_sarki_index = index
        self.aktif_sarkiyi_vurgula(index)

    def sarki_cift_tikla(self, index):
        self.sarki_sec(index)
        self.sarki_oynat()

    def tum_sarkilari_yukle(self):
        self.mevcut_sarkilar = []
        baglanti = db.baglan()
        imlec = baglanti.cursor()
        imlec.execute("SELECT id, baslik FROM sarkilar")
        sarkilar = imlec.fetchall()
        baglanti.close()
        self.mevcut_sarkilar = sarkilar
        self.listeyi_ekrana_bas()

    def listeleri_yenile(self):
        baglanti = db.baglan()
        imlec = baglanti.cursor()
        imlec.execute("SELECT id, liste_adi FROM oynatma_listeleri WHERE kullanici_id=%s", (self.kullanici_id,))
        self.oynatma_listeleri = imlec.fetchall()
        baglanti.close()
        for widget in self.playlist_frame.winfo_children():
            widget.destroy()
        for index, liste in enumerate(self.oynatma_listeleri):
            btn = ctk.CTkButton(self.playlist_frame, text=liste[1], anchor="w", font=("Helvetica", 12),
                                fg_color="transparent", text_color=styles.YAZI_RENGI, hover_color=("gray80", "gray30"),
                                command=lambda id=liste[0]: self.liste_sarkilarini_yukle(id))
            btn.pack(fill="x", pady=2)

    def liste_sarkilarini_yukle(self, liste_id):
        self.mevcut_sarkilar = []
        baglanti = db.baglan()
        imlec = baglanti.cursor()
        imlec.execute("SELECT sarki_idleri FROM oynatma_listeleri WHERE id=%s", (liste_id,))
        idler_str = imlec.fetchone()[0]
        if idler_str:
            idler = tuple(idler_str.split(","))
            if len(idler) == 1:
                sorgu = f"SELECT id, baslik FROM sarkilar WHERE id = {idler[0]}"
            else:
                sorgu = f"SELECT id, baslik FROM sarkilar WHERE id IN {idler}"
            imlec.execute(sorgu)
            sarkilar = imlec.fetchall()
            self.mevcut_sarkilar = sarkilar
        baglanti.close()
        self.listeyi_ekrana_bas()

    def sarki_oynat(self):
        if self.duraklatildi:
            pygame.mixer.music.unpause()
            self.duraklatildi = False
            self.caliyor = True
            self.aktif_sarkiyi_vurgula(self.calan_sarki_index)
            return

        if self.secili_sarki_index is not None:
            if self.secili_sarki_index != self.calan_sarki_index:
                self.calan_sarki_index = self.secili_sarki_index
                try:
                    self.aktif_sarkiyi_vurgula(self.calan_sarki_index)
                    pygame.mixer.music.stop()
                    pygame.mixer.music.unload()

                    TEMP_MUSIC_FILE = "gecici_calan.mp3"
                    if os.path.exists(TEMP_MUSIC_FILE):
                        try:
                            os.remove(TEMP_MUSIC_FILE)
                        except:
                            pass

                    self.slider.set(0)
                    self.lbl_gecen.configure(text="00:00")

                    sarki_verisi = self.mevcut_sarkilar[self.calan_sarki_index]
                    sarki_id = sarki_verisi[0]
                    sarki_baslik = sarki_verisi[1]

                    baglanti = db.baglan()
                    imlec = baglanti.cursor()
                    imlec.execute("SELECT muzik_verisi FROM sarkilar WHERE id=%s", (sarki_id,))
                    blob_data = imlec.fetchone()[0]
                    baglanti.close()

                    gecici_yol = TEMP_MUSIC_FILE
                    with open(gecici_yol, "wb") as f:
                        f.write(blob_data)

                    audio = MP3(gecici_yol)
                    self.sarki_uzunlugu = audio.info.length
                    pygame.mixer.music.load(gecici_yol)
                    pygame.mixer.music.play()
                    self.baslangic_zamani = 0

                    self.caliyor = True
                    self.duraklatildi = False
                    self.lbl_sarki_adi.configure(text=sarki_baslik)
                    self.slider.configure(to=int(self.sarki_uzunlugu))
                    dakika, saniye = divmod(int(self.sarki_uzunlugu), 60)
                    self.lbl_toplam.configure(text=f"{dakika:02d}:{saniye:02d}")
                    self.sureyi_guncelle()
                except Exception as e:
                    messagebox.showerror("Hata", f"Dosya oynatılamadı: {e}")
            else:
                if not self.caliyor and self.duraklatildi:
                    pygame.mixer.music.unpause()
                    self.duraklatildi = False
                    self.caliyor = True
                    self.aktif_sarkiyi_vurgula(self.calan_sarki_index)
                elif not self.caliyor and not self.duraklatildi:
                    pygame.mixer.music.play()
                    self.caliyor = True
                    self.aktif_sarkiyi_vurgula(self.calan_sarki_index)
        else:
            messagebox.showwarning("Uyarı", "Lütfen listeden bir şarkı seçin.")

    def sarki_duraklat(self):
        if self.caliyor and not self.duraklatildi:
            pygame.mixer.music.pause()
            self.duraklatildi = True
            self.caliyor = False
            self.aktif_sarkiyi_vurgula(-1)

    def sarki_durdur(self):
        pygame.mixer.music.stop()
        self.caliyor = False
        self.duraklatildi = False
        self.calan_sarki_index = None
        self.lbl_sarki_adi.configure(text="Müzik Seçilmedi")
        self.slider.set(0)
        self.lbl_gecen.configure(text="00:00")
        self.lbl_toplam.configure(text="00:00")
        self.aktif_sarkiyi_vurgula(-1)

    def sureyi_guncelle(self):
        if self.caliyor and not self.duraklatildi and not self.surukleniyor:
            simdiki_deger = (pygame.mixer.music.get_pos() / 1000) + self.baslangic_zamani

            if simdiki_deger >= self.sarki_uzunlugu - 1:
                self.sonraki_sarki()
                return
            
            self.slider.set(simdiki_deger)
            dakika, saniye = divmod(int(simdiki_deger), 60)
            self.lbl_gecen.configure(text=f"{dakika:02d}:{saniye:02d}")
            
        if self.caliyor:
            self.ana_pencere.after(1000, self.sureyi_guncelle)

    def sonraki_sarki(self):
        if self.mevcut_sarkilar:
            if self.calan_sarki_index is None:
                self.calan_sarki_index = self.secili_sarki_index if self.secili_sarki_index is not None else 0

            yeni_index = (self.calan_sarki_index + 1) % len(self.mevcut_sarkilar)
            self.secili_sarki_index = yeni_index
            self.sarki_oynat()

    def onceki_sarki(self):
        if self.mevcut_sarkilar:
            if self.calan_sarki_index is None:
                self.calan_sarki_index = self.secili_sarki_index if self.secili_sarki_index is not None else 0
            
            yeni_index = (self.calan_sarki_index - 1 + len(self.mevcut_sarkilar)) % len(self.mevcut_sarkilar)
            self.secili_sarki_index = yeni_index
            self.sarki_oynat()

    def sarki_sar(self, saniye):
        if self.caliyor or self.duraklatildi:
            mevcut = (pygame.mixer.music.get_pos() / 1000) + self.baslangic_zamani
            yeni = mevcut + saniye
            if yeni < 0: yeni = 0
            if yeni > self.sarki_uzunlugu: yeni = self.sarki_uzunlugu
            
            self.slider.set(yeni)
            pygame.mixer.music.play(start=yeni)
            self.baslangic_zamani = yeni
            self.caliyor = True
            self.duraklatildi = False
            
            dakika, sn = divmod(int(yeni), 60)
            self.lbl_gecen.configure(text=f"{dakika:02d}:{sn:02d}")

    def slider_hareket(self, value):
        dakika, saniye = divmod(int(value), 60)
        self.lbl_gecen.configure(text=f"{dakika:02d}:{saniye:02d}")

    def slider_tiklandi(self, event):
        self.surukleniyor = True

    def slider_birakti(self, event):
        self.surukleniyor = False
        if self.caliyor or self.duraklatildi:
            yeni_saniye = self.slider.get()
            pygame.mixer.music.play(start=yeni_saniye)
            self.baslangic_zamani = yeni_saniye
            self.caliyor = True
            self.duraklatildi = False
            self.sureyi_guncelle()

    def ses_ikonunu_guncelle(self, volume):
        if volume == 0:
            self.btn_ses.configure(image=self.icon_vol_mute)
        elif volume < 0.5:
            self.btn_ses.configure(image=self.icon_vol_low)
        else:
            self.btn_ses.configure(image=self.icon_vol_high)

    def ses_ayarla(self, value):
        pygame.mixer.music.set_volume(value)
        self.son_ses_seviyesi = value
        self.ses_ikonunu_guncelle(value)
        if value > 0:
            self.sessiz_mod = False

    def ses_ac_kapa(self):
        if self.sessiz_mod:
            volume = self.son_ses_seviyesi if self.son_ses_seviyesi > 0 else 0.5
            pygame.mixer.music.set_volume(volume)
            self.vol_slider.set(volume)
            self.sessiz_mod = False
            self.ses_ikonunu_guncelle(volume)
        else:
            self.son_ses_seviyesi = self.vol_slider.get()
            pygame.mixer.music.set_volume(0)
            self.vol_slider.set(0)
            self.sessiz_mod = True
            self.ses_ikonunu_guncelle(0)


    def cikis_yap(self, event=None):
        cevap = messagebox.askyesno("Çıkış", "Profilden çıkış yapmak istiyor musunuz?")
        if cevap:
            pygame.mixer.music.stop()
            self.cikis_callback()

    def liste_olustur(self):
        isim = simpledialog.askstring("Yeni Liste", "Liste Adı:")
        if isim:
            baglanti = db.baglan()
            imlec = baglanti.cursor()
            imlec.execute("INSERT INTO oynatma_listeleri (kullanici_id, liste_adi, sarki_idleri) VALUES (%s, %s, %s)",
                          (self.kullanici_id, isim, ""))
            baglanti.commit()
            baglanti.close()
            self.listeleri_yenile()

    def liste_sil(self):
        isim = simpledialog.askstring("Sil", "Silinecek listenin tam adını yazın:")
        if isim:
            baglanti = db.baglan()
            imlec = baglanti.cursor()
            imlec.execute("DELETE FROM oynatma_listeleri WHERE liste_adi=%s AND kullanici_id=%s",
                          (isim, self.kullanici_id))
            baglanti.commit()
            baglanti.close()
            self.listeleri_yenile()

    def popup_listeye_ekle(self):
        if self.secili_sarki_index is None:
            messagebox.showwarning("Uyarı", "Eklemek için bir şarkı seçin.")
            return
        sarki_id = self.mevcut_sarkilar[self.secili_sarki_index][0]
        sarki_adi = self.mevcut_sarkilar[self.secili_sarki_index][1]
        popup = ctk.CTkToplevel(self.ana_pencere)
        popup.title("Ekle")
        popup.geometry("250x350")
        popup.attributes("-topmost", True)
        ctk.CTkLabel(popup, text=f"{sarki_adi}\nNereye eklensin?", font=("Arial", 12, "bold")).pack(pady=15)
        scroll = ctk.CTkScrollableFrame(popup)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        for liste in self.oynatma_listeleri:
            btn = ctk.CTkButton(scroll, text=liste[1], fg_color=styles.VURGU_RENGI, font=("Helvetica", 11),
                                command=lambda lid=liste[0]: self.veritabanina_ekle(lid, sarki_id, popup))
            btn.pack(fill="x", pady=2)

    def veritabanina_ekle(self, liste_id, sarki_id, popup):
        baglanti = db.baglan()
        imlec = baglanti.cursor()
        imlec.execute("SELECT sarki_idleri FROM oynatma_listeleri WHERE id=%s", (liste_id,))
        mevcut = imlec.fetchone()[0]
        yeni = mevcut + f",{sarki_id}" if mevcut else str(sarki_id)
        imlec.execute("UPDATE oynatma_listeleri SET sarki_idleri=%s WHERE id=%s", (yeni, liste_id))
        baglanti.commit()
        baglanti.close()
        messagebox.showinfo("Başarılı", "Eklendi.")
        popup.destroy()
