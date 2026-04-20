import customtkinter as ctk
from tkinter import messagebox, simpledialog
import db
import styles
import mysql.connector

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")


class AuthWindow:
    def __init__(self, ana_pencere, giris_basarili_callback, admin_giris_callback):
        self.ana_pencere = ana_pencere
        self.ana_pencere.title("Giriş Yap - Soniq")
        self.ana_pencere.geometry("350x600")
        self.ana_pencere.configure(fg_color=styles.ARKA_PLAN_RENGI)

        self.giris_basarili_callback = giris_basarili_callback
        self.admin_giris_callback = admin_giris_callback

        self.giris_ekrani_olustur()

    def giris_ekrani_olustur(self):
        self.ekrani_temizle()

        cerceve = ctk.CTkFrame(self.ana_pencere, fg_color="transparent")
        cerceve.pack(expand=True, fill="both", padx=30, pady=30)

        ctk.CTkLabel(cerceve, text="HOŞGELDİNİZ", text_color=styles.VURGU_RENGI,
                     font=("Helvetica", 20, "bold")).pack(pady=(15, 25))

        ctk.CTkLabel(cerceve, text="Kullanıcı Adı:", text_color=styles.YAZI_RENGI,
                     font=("Helvetica", 12)).pack(anchor="w", pady=(0, 5))

        self.kullanici_adi_giris = ctk.CTkEntry(cerceve, font=("Helvetica", 12),
                                                border_color=styles.VURGU_RENGI, height=35)
        self.kullanici_adi_giris.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(cerceve, text="Şifre:", text_color=styles.YAZI_RENGI,
                     font=("Helvetica", 12)).pack(anchor="w", pady=(0, 5))

        self.sifre_giris = ctk.CTkEntry(cerceve, show="*", font=("Helvetica", 12),
                                        border_color=styles.VURGU_RENGI, height=35)
        self.sifre_giris.pack(fill="x", pady=(0, 25))

        ctk.CTkButton(cerceve, text="GİRİŞ YAP", fg_color=styles.VURGU_RENGI,
                      text_color=styles.BEYAZ, font=("Helvetica", 12, "bold"),
                      hover_color="#630b28", height=40,
                      command=self.giris_yap).pack(fill="x", pady=(0, 10))

        ctk.CTkButton(cerceve, text="Hesabın yok mu? Kayıt Ol", fg_color="transparent",
                      text_color=styles.VURGU_RENGI, hover_color="#E8Ddd0",
                      command=self.kayit_ekrani_olustur).pack()

        ctk.CTkFrame(cerceve, height=2, fg_color="#ddd").pack(fill="x", pady=20)

        ctk.CTkButton(cerceve, text="🔒 Yetkili Girişi", fg_color="transparent",
                      text_color="gray", hover_color="#E8Ddd0", font=("Arial", 10),
                      command=self.admin_kontrol).pack(side="bottom")

    def admin_kontrol(self):
        kullanici = simpledialog.askstring("Admin", "Kullanıcı Adı:")
        if kullanici == "admin":
            sifre = simpledialog.askstring("Admin", "Şifre:", show="*")
            if sifre == "admin":
                self.admin_giris_callback()
            else:
                messagebox.showerror("Hata", "Hatalı şifre!")
        elif kullanici:
            messagebox.showerror("Hata", "Yetkisiz kullanıcı!")

    def kayit_ekrani_olustur(self):
        self.ekrani_temizle()
        cerceve = ctk.CTkFrame(self.ana_pencere, fg_color="transparent")
        cerceve.pack(expand=True, fill="both", padx=30, pady=20)
        ctk.CTkLabel(cerceve, text="KAYIT OL", text_color=styles.VURGU_RENGI, font=("Helvetica", 20, "bold")).pack(
            pady=(10, 20))
        ctk.CTkLabel(cerceve, text="Kullanıcı Adı:", text_color=styles.YAZI_RENGI, font=("Helvetica", 12)).pack(
            anchor="w", pady=(0, 2))
        self.kayit_kullanici_adi = ctk.CTkEntry(cerceve, font=("Helvetica", 12), border_color=styles.VURGU_RENGI,
                                                height=35)
        self.kayit_kullanici_adi.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(cerceve, text="E-Mail Adresi:", text_color=styles.YAZI_RENGI, font=("Helvetica", 12)).pack(
            anchor="w", pady=(0, 2))
        self.kayit_email = ctk.CTkEntry(cerceve, font=("Helvetica", 12), border_color=styles.VURGU_RENGI, height=35,
                                        placeholder_text="ornek@email.com")
        self.kayit_email.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(cerceve, text="Şifre:", text_color=styles.YAZI_RENGI, font=("Helvetica", 12)).pack(anchor="w",
                                                                                                        pady=(0, 2))
        self.kayit_sifre = ctk.CTkEntry(cerceve, show="*", font=("Helvetica", 12), border_color=styles.VURGU_RENGI,
                                        height=35)
        self.kayit_sifre.pack(fill="x", pady=(0, 20))
        ctk.CTkButton(cerceve, text="KAYIT OL", fg_color=styles.VURGU_RENGI, text_color=styles.BEYAZ,
                      font=("Helvetica", 12, "bold"), hover_color="#630b28", height=40, command=self.kayit_ol).pack(
            fill="x", pady=(0, 10))
        ctk.CTkButton(cerceve, text="Zaten hesabın var mı? Giriş Yap", fg_color="transparent",
                      text_color=styles.VURGU_RENGI, hover_color="#E8Ddd0", command=self.giris_ekrani_olustur).pack()

    def ekrani_temizle(self):
        for bilesen in self.ana_pencere.winfo_children():
            bilesen.destroy()

    def giris_yap(self):
        kullanici_adi = self.kullanici_adi_giris.get()
        sifre = self.sifre_giris.get()
        baglanti = db.baglan()
        imlec = baglanti.cursor()
        imlec.execute("SELECT id FROM kullanicilar WHERE kullanici_adi=%s AND sifre=%s", (kullanici_adi, sifre))
        kullanici = imlec.fetchone()
        baglanti.close()
        if kullanici:
            self.giris_basarili_callback(kullanici[0], kullanici_adi)
        else:
            messagebox.showerror("Hata", "Kullanıcı adı veya şifre yanlış.")

    def kayit_ol(self):
        kullanici_adi = self.kayit_kullanici_adi.get()
        email = self.kayit_email.get()
        sifre = self.kayit_sifre.get()
        if not kullanici_adi or not sifre or not email:
            messagebox.showwarning("Uyarı", "Lütfen tüm alanları doldurun.")
            return
        try:
            baglanti = db.baglan()
            imlec = baglanti.cursor()
            imlec.execute("INSERT INTO kullanicilar (kullanici_adi, email, sifre) VALUES (%s, %s, %s)",
                          (kullanici_adi, email, sifre))
            baglanti.commit()
            baglanti.close()
            messagebox.showinfo("Başarılı", "Kayıt oluşturuldu. Giriş yapabilirsiniz.")
            self.giris_ekrani_olustur()
        except mysql.connector.Error as err:
            if err.errno == 1062:
                messagebox.showerror("Hata", "Bu kullanıcı adı zaten alınmış.")
            elif err.errno == 1054:
                messagebox.showerror("Veritabanı Hatası", "Tabloyu silip tekrar deneyin.")
            else:
                messagebox.showerror("Hata", f"Bir hata oluştu: {err}")