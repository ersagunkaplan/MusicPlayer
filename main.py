import customtkinter as ctk
import db
from auth import AuthWindow
from player import PlayerWindow
from admin import AdminWindow

def uygulamayi_baslat():
    db.veritabani_baslat()

    ana_pencere = ctk.CTk()
    try:
        ana_pencere.iconbitmap('MusicPlayer/assets/icons/app_logo.png')
    except:
        pass

    def giris_ekranina_don():
        for bilesen in ana_pencere.winfo_children():
            bilesen.destroy()
        AuthWindow(ana_pencere, oynatiyi_ac, admin_paneli_ac)

    def oynatiyi_ac(kullanici_id, kullanici_adi):
        for bilesen in ana_pencere.winfo_children():
            bilesen.destroy()
        PlayerWindow(ana_pencere, kullanici_id, kullanici_adi, cikis_callback=giris_ekranina_don)

    def admin_paneli_ac():
        for bilesen in ana_pencere.winfo_children():
            bilesen.destroy()
        AdminWindow(ana_pencere, cikis_callback=giris_ekranina_don)

    AuthWindow(ana_pencere, oynatiyi_ac, admin_paneli_ac)

    ana_pencere.mainloop()


if __name__ == "__main__":
    uygulamayi_baslat()