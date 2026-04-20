import customtkinter as ctk
import styles
import db
from tkinter import messagebox


class SettingsWindow:
    def __init__(self, parent, kullanici_id, cikis_callback):
        self.pencere = ctk.CTkToplevel(parent)
        self.pencere.title("Ayarlar")
        self.pencere.geometry("400x450")
        self.pencere.attributes("-topmost", True)

        self.kullanici_id = kullanici_id
        self.cikis_callback = cikis_callback

        self.arayuzu_kur()

    def arayuzu_kur(self):
        ctk.CTkLabel(self.pencere, text="Görünüm Ayarları",
                     font=("Helvetica", 18, "bold"),
                     text_color=styles.VURGU_RENGI).pack(pady=20)

        ctk.CTkLabel(self.pencere, text="Tema Modu:", font=("Helvetica", 14)).pack(pady=5)

        self.tema_secimi = ctk.CTkOptionMenu(self.pencere,
                                             values=["Sistem", "Aydınlık (Light)", "Karanlık (Dark)"],
                                             command=self.tema_degistir,
                                             fg_color=styles.VURGU_RENGI)
        self.tema_secimi.set(self.mevcut_modu_bul())
        self.tema_secimi.pack(pady=10)

        ctk.CTkFrame(self.pencere, height=2, fg_color="gray").pack(fill="x", padx=40, pady=20)

        ctk.CTkLabel(self.pencere, text="Hesap Yönetimi",
                     font=("Helvetica", 16, "bold"),
                     text_color="#A64B2A").pack(pady=5)

        self.btn_hesap_sil = ctk.CTkButton(self.pencere,
                                           text="HESABI KALICI OLARAK SİL",
                                           fg_color="#A64B2A",
                                           hover_color="#8a3e23",
                                           font=("Helvetica", 12, "bold"),
                                           command=self.hesabi_sil_onay)
        self.btn_hesap_sil.pack(pady=20)

    def hesabi_sil_onay(self):
        cevap = messagebox.askyesno("Kritik Uyarı",
                                    "Hesabınızı ve oluşturduğunuz tüm çalma listelerini silmek istediğinize emin misiniz?")
        if cevap:
            onay = messagebox.askokcancel("Son Onay", "Bu işlem geri alınamaz. Devam edilsin mi?")
            if onay:
                self.veritabanindan_sil()

    def veritabanindan_sil(self):
        try:
            baglanti = db.baglan()
            imlec = baglanti.cursor()

            imlec.execute("DELETE FROM oynatma_listeleri WHERE kullanici_id = %s", (self.kullanici_id,))

            imlec.execute("DELETE FROM kullanicilar WHERE id = %s", (self.kullanici_id,))

            baglanti.commit()
            baglanti.close()

            messagebox.showinfo("Başarılı", "Hesabınız başarıyla silindi.")

            self.pencere.destroy()
            self.cikis_callback()

        except Exception as e:
            messagebox.showerror("Hata", f"İşlem sırasında bir hata oluştu: {e}")

    def mevcut_modu_bul(self):
        mode = ctk.get_appearance_mode()
        if mode == "Light":
            return "Aydınlık (Light)"
        elif mode == "Dark":
            return "Karanlık (Dark)"
        return "Sistem"

    def tema_degistir(self, secim):
        if "Aydınlık" in secim:
            ctk.set_appearance_mode("Light")
        elif "Karanlık" in secim:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("System")