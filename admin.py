import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import db
import styles

class AdminWindow:
    def __init__(self, ana_pencere, cikis_callback):
        self.ana_pencere = ana_pencere
        self.cikis_callback = cikis_callback

        self.ana_pencere.title("Yönetici Paneli - Soniq")
        self.ana_pencere.geometry("600x600")
        self.ana_pencere.configure(fg_color=styles.ARKA_PLAN_RENGI)

        self.mevcut_dosyalar = []

        self.arayuzu_kur()
        self.listeyi_yenile()

    def arayuzu_kur(self):
        ctk.CTkLabel(self.ana_pencere, text="YÖNETİCİ PANELİ", font=("Helvetica", 24, "bold"),
                     text_color=styles.VURGU_RENGI).pack(pady=20)

        ctk.CTkLabel(self.ana_pencere, text="Müzik Kütüphanesi Yönetimi",
                     text_color="gray").pack()

        self.liste_frame = ctk.CTkScrollableFrame(self.ana_pencere, fg_color="white", corner_radius=10)
        self.liste_frame.pack(fill="both", expand=True, padx=40, pady=20)

        btn_frame = ctk.CTkFrame(self.ana_pencere, fg_color="transparent")
        btn_frame.pack(fill="x", padx=40, pady=20)

        ctk.CTkButton(btn_frame, text="+ MP3 Ekle", fg_color=styles.VURGU_RENGI, hover_color="#630b28",
                      command=self.muzik_ekle).pack(side="left", expand=True, padx=5)

        ctk.CTkButton(btn_frame, text="Çıkış Yap", fg_color="transparent", border_width=2,
                      border_color=styles.VURGU_RENGI,
                      text_color=styles.VURGU_RENGI, hover_color="#E8Ddd0",
                      command=self.cikis_yap).pack(side="left", expand=True, padx=5)

    def listeyi_yenile(self):
        for widget in self.liste_frame.winfo_children():
            widget.destroy()

        baglanti = db.baglan()
        imlec = baglanti.cursor()
        imlec.execute("SELECT id, baslik FROM sarkilar")
        sarkilar = imlec.fetchall()
        baglanti.close()

        for sarki in sarkilar:
            sarki_id = sarki[0]
            baslik = sarki[1]

            satir = ctk.CTkFrame(self.liste_frame, fg_color="#f0f0f0")
            satir.pack(fill="x", pady=2)

            ctk.CTkLabel(satir, text=baslik, text_color="black").pack(side="left", padx=10)

            ctk.CTkButton(satir, text="SİL", width=50, fg_color="#A64B2A", hover_color="#8a3e23",
                          command=lambda i=sarki_id: self.muzik_sil(i)).pack(side="right", padx=5, pady=2)

    def muzik_ekle(self):
        dosya_yollari = filedialog.askopenfilenames(
            title="Müzik Dosyası Seç",
            filetypes=[("MP3 Dosyaları", "*.mp3")]
        )

        if dosya_yollari:
            messagebox.showinfo("Bilgi", "Müzikler veritabanına işleniyor, lütfen bekleyin...")

            eklenen_sayisi = 0
            baglanti = db.baglan()
            imlec = baglanti.cursor()

            for dosya_yolu in dosya_yollari:
                try:
                    with open(dosya_yolu, 'rb') as f:
                        binary_data = f.read()

                    dosya_adi = os.path.basename(dosya_yolu).replace(".mp3", "").replace("_", " ").title()

                    query = "INSERT INTO sarkilar (baslik, muzik_verisi) VALUES (%s, %s)"
                    imlec.execute(query, (dosya_adi, binary_data))

                    eklenen_sayisi += 1
                except Exception as e:
                    print(f"Hata ({dosya_yolu}): {e}")

            baglanti.commit()
            baglanti.close()

            self.listeyi_yenile()
            messagebox.showinfo("Başarılı", f"{eklenen_sayisi} şarkı veritabanına gömüldü!")

    def muzik_sil(self, sarki_id):
        cevap = messagebox.askyesno("Sil", "Bu şarkıyı veritabanından kalıcı olarak silmek istiyor musun?")
        if cevap:
            try:
                baglanti = db.baglan()
                imlec = baglanti.cursor()
                imlec.execute("DELETE FROM sarkilar WHERE id=%s", (sarki_id,))
                baglanti.commit()
                baglanti.close()

                self.listeyi_yenile()
                messagebox.showinfo("Silindi", "Şarkı veritabanından silindi.")
            except Exception as e:
                messagebox.showerror("Hata", f"Silinirken hata oluştu: {e}")

    def cikis_yap(self):
        self.cikis_callback()