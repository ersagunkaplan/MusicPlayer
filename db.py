import mysql.connector
import os

DB_AYARLARI = {
    'host': 'localhost',
    'user': 'root',
    'password': '1234',
    'database': 'musicplayer_project'
}


def baglan():
    try:
        return mysql.connector.connect(**DB_AYARLARI)
    except mysql.connector.Error as err:
        if err.errno == 1049:
            ilk_kurulum()
            return mysql.connector.connect(**DB_AYARLARI)
        else:
            raise err


def ilk_kurulum():
    gecici_ayar = DB_AYARLARI.copy()
    del gecici_ayar['database']

    baglanti = mysql.connector.connect(**gecici_ayar)
    imlec = baglanti.cursor()
    imlec.execute(f"CREATE DATABASE IF NOT EXISTS {DB_AYARLARI['database']}")
    baglanti.commit()
    baglanti.close()


def veritabani_baslat():
    try:
        baglan()
    except:
        ilk_kurulum()

    baglanti = baglan()
    imlec = baglanti.cursor()

    imlec.execute("""
            CREATE TABLE IF NOT EXISTS kullanicilar (
                id INT AUTO_INCREMENT PRIMARY KEY,
                kullanici_adi VARCHAR(255) UNIQUE,
                email VARCHAR(255),
                sifre VARCHAR(255)
            )
        """)

    imlec.execute("""
            CREATE TABLE IF NOT EXISTS sarkilar (
                id INT AUTO_INCREMENT PRIMARY KEY,
                baslik VARCHAR(255),
                muzik_verisi LONGBLOB
            )
        """)

    imlec.execute("""
            CREATE TABLE IF NOT EXISTS oynatma_listeleri (
                id INT AUTO_INCREMENT PRIMARY KEY,
                kullanici_id INT,
                liste_adi VARCHAR(255),
                sarki_idleri TEXT, 
                FOREIGN KEY(kullanici_id) REFERENCES kullanicilar(id)
            )
        """)

    baglanti.commit()
    baglanti.close()
