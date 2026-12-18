"""Tüm SQL işlemlerinin toplandığı veri tabanı erişim sınıfı."""
import sqlite3

SEMA = """
CREATE TABLE IF NOT EXISTS departmanlar (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    ad   TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS calisanlar (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    ad           TEXT NOT NULL,
    soyad        TEXT NOT NULL,
    telefon      TEXT,
    departman_id INTEGER NOT NULL
                 REFERENCES departmanlar(id) ON DELETE RESTRICT
);
CREATE TABLE IF NOT EXISTS vardiya_tipleri (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    ad        TEXT NOT NULL UNIQUE,
    baslangic TEXT NOT NULL,
    bitis     TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS atamalar (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    calisan_id      INTEGER NOT NULL
                    REFERENCES calisanlar(id) ON DELETE CASCADE,
    vardiya_tipi_id INTEGER NOT NULL
                    REFERENCES vardiya_tipleri(id) ON DELETE RESTRICT,
    tarih           TEXT NOT NULL,
    UNIQUE (calisan_id, tarih)
);
"""


class VeriTabani:
    def __init__(self, yol="vardiya.db"):
        self.yol = yol
        self.baglanti = sqlite3.connect(yol)
        self.baglanti.row_factory = sqlite3.Row
        self.baglanti.execute("PRAGMA foreign_keys = ON")
        self.baglanti.executescript(SEMA)
        self._ornek_veri()

    # ---------- yardımcılar ----------
    def _calistir(self, sql, parametreler=()):
        with self.baglanti:
            return self.baglanti.execute(sql, parametreler)

    def _getir(self, sql, parametreler=()):
        return self.baglanti.execute(sql, parametreler).fetchall()

    def _ornek_veri(self):
        bos = all(
            self._getir(f"SELECT COUNT(*) AS n FROM {t}")[0]["n"] == 0
            for t in ("departmanlar", "calisanlar", "vardiya_tipleri")
        )
        if not bos:
            return
        with self.baglanti:
            self.baglanti.executemany(
                "INSERT INTO departmanlar (ad) VALUES (?)",
                [("Kasa",), ("Depo",), ("Güvenlik",)])
            self.baglanti.executemany(
                "INSERT INTO vardiya_tipleri (ad, baslangic, bitis) VALUES (?,?,?)",
                [("Sabah", "08:00", "16:00"), ("Akşam", "16:00", "00:00"),
                 ("Gece", "00:00", "08:00")])
            self.baglanti.executemany(
                "INSERT INTO calisanlar (ad, soyad, telefon, departman_id) "
                "VALUES (?,?,?,?)",
                [("Ayşe", "Yılmaz", "05321234567", 1),
                 ("Mehmet", "Kaya", "05337654321", 2),
                 ("Elif", "Demir", "", 3)])

    # ---------- departmanlar ----------
    def departman_ekle(self, ad):
        return self._calistir("INSERT INTO departmanlar (ad) VALUES (?)", (ad,)).lastrowid

    def departmanlari_getir(self):
        return self._getir("SELECT * FROM departmanlar ORDER BY ad")

    def departman_guncelle(self, id, ad):
        self._calistir("UPDATE departmanlar SET ad = ? WHERE id = ?", (ad, id))

    def departman_sil(self, id):
        self._calistir("DELETE FROM departmanlar WHERE id = ?", (id,))

    # ---------- çalışanlar ----------
    def calisan_ekle(self, ad, soyad, telefon, departman_id):
        return self._calistir(
            "INSERT INTO calisanlar (ad, soyad, telefon, departman_id) VALUES (?,?,?,?)",
            (ad, soyad, telefon, departman_id)).lastrowid

    def calisanlari_getir(self):
        return self._getir(
            "SELECT c.*, d.ad AS departman_adi FROM calisanlar c "
            "JOIN departmanlar d ON d.id = c.departman_id "
            "ORDER BY c.ad, c.soyad")

    def calisan_guncelle(self, id, ad, soyad, telefon, departman_id):
        self._calistir(
            "UPDATE calisanlar SET ad=?, soyad=?, telefon=?, departman_id=? WHERE id=?",
            (ad, soyad, telefon, departman_id, id))

    def calisan_sil(self, id):
        self._calistir("DELETE FROM calisanlar WHERE id = ?", (id,))

    # ---------- vardiya tipleri ----------
    def tip_ekle(self, ad, baslangic, bitis):
        return self._calistir(
            "INSERT INTO vardiya_tipleri (ad, baslangic, bitis) VALUES (?,?,?)",
            (ad, baslangic, bitis)).lastrowid

    def tipleri_getir(self):
        return self._getir("SELECT * FROM vardiya_tipleri ORDER BY baslangic, ad")

    def tip_guncelle(self, id, ad, baslangic, bitis):
        self._calistir(
            "UPDATE vardiya_tipleri SET ad=?, baslangic=?, bitis=? WHERE id=?",
            (ad, baslangic, bitis, id))

    def tip_sil(self, id):
        self._calistir("DELETE FROM vardiya_tipleri WHERE id = ?", (id,))

    # ---------- atamalar ----------
    def atamalari_getir(self, baslangic_iso, bitis_iso):
        return self._getir(
            "SELECT * FROM atamalar WHERE tarih BETWEEN ? AND ?",
            (baslangic_iso, bitis_iso))

    def atamalari_toplu_kaydet(self, kaydedilecek, silinecek):
        """kaydedilecek: [(calisan_id, tip_id, tarih)], silinecek: [(calisan_id, tarih)].
        Tek işlemde (transaction) uygulanır."""
        with self.baglanti:
            self.baglanti.executemany(
                "INSERT INTO atamalar (calisan_id, vardiya_tipi_id, tarih) VALUES (?,?,?) "
                "ON CONFLICT(calisan_id, tarih) DO UPDATE SET "
                "vardiya_tipi_id = excluded.vardiya_tipi_id", kaydedilecek)
            self.baglanti.executemany(
                "DELETE FROM atamalar WHERE calisan_id = ? AND tarih = ?", silinecek)

    def kapat(self):
        self.baglanti.close()
