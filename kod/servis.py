
import sqlite3
from datetime import date, timedelta

from modeller import Atama, Calisan, Departman, DogrulamaHatasi, VardiyaTipi

GUN_ADLARI = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def saat_yazi(saat):

    if saat == int(saat):
        return str(int(saat))
    return str(saat)


class VardiyaServisi:
    HAFTALIK_SAAT_SINIRI = 45

    def __init__(self, db):
        self.db = db

    # departman
    def departmanlari_getir(self):
        liste = []
        for r in self.db.departmanlari_getir():
            liste.append(Departman(r["ad"], r["id"]))
        return liste

    def departman_ekle(self, ad):
        d = Departman(ad)
        try:
            self.db.departman_ekle(d.ad)
        except sqlite3.IntegrityError:
            raise DogrulamaHatasi("Bu isimde bir departman zaten var.")

    def departman_guncelle(self, id, ad):
        d = Departman(ad, id)
        try:
            self.db.departman_guncelle(id, d.ad)
        except sqlite3.IntegrityError:
            raise DogrulamaHatasi("Bu isimde bir departman zaten var.")

    def departman_sil(self, id):
        try:
            self.db.departman_sil(id)
        except sqlite3.IntegrityError:
            raise DogrulamaHatasi("Bu departmanda çalışan var; önce çalışanları taşıyın veya silin.")

    # çalışan
    def calisanlari_getir(self):
        liste = []
        for r in self.db.calisanlari_getir():
            telefon = r["telefon"]
            if telefon is None:
                telefon = ""
            liste.append(Calisan(r["ad"], r["soyad"], telefon, r["departman_id"],
                                 r["id"], r["departman_adi"]))
        return liste

    def calisan_ekle(self, ad, soyad, telefon, departman_id):
        c = Calisan(ad, soyad, telefon, departman_id)
        self.db.calisan_ekle(c.ad, c.soyad, c.telefon, c.departman_id)

    def calisan_guncelle(self, id, ad, soyad, telefon, departman_id):
        c = Calisan(ad, soyad, telefon, departman_id, id)
        self.db.calisan_guncelle(id, c.ad, c.soyad, c.telefon, c.departman_id)

    def calisan_sil(self, id):
        self.db.calisan_sil(id)

    # vardiya tipi
    def vardiya_tipleri(self):
        liste = []
        for r in self.db.tipleri_getir():
            liste.append(VardiyaTipi(r["ad"], r["baslangic"], r["bitis"], r["id"]))
        return liste

    def tip_ekle(self, ad, baslangic, bitis):
        t = VardiyaTipi(ad, baslangic, bitis)
        try:
            self.db.tip_ekle(t.ad, t.baslangic, t.bitis)
        except sqlite3.IntegrityError:
            raise DogrulamaHatasi("Bu isimde bir vardiya zaten var.")

    def tip_guncelle(self, id, ad, baslangic, bitis):
        t = VardiyaTipi(ad, baslangic, bitis, id)
        try:
            self.db.tip_guncelle(id, t.ad, t.baslangic, t.bitis)
        except sqlite3.IntegrityError:
            raise DogrulamaHatasi("Bu isimde bir vardiya zaten var.")

    def tip_sil(self, id):
        try:
            self.db.tip_sil(id)
        except sqlite3.IntegrityError:
            raise DogrulamaHatasi("Bu vardiya tipi planlarda kullanılıyor; silinemez.")

    # haftalık plan
    def hafta_baslangic(self, gun):

        return gun - timedelta(days=gun.weekday())

    def hafta_gunleri(self, pazartesi):
        gunler = []
        for i in range(7):
            gunler.append(pazartesi + timedelta(days=i))
        return gunler

    def haftalik_plan(self, pazartesi):
        """{(calisan_id, 'YYYY-MM-DD'): vardiya_tipi_id}"""
        pazar = pazartesi + timedelta(days=6)
        satirlar = self.db.atamalari_getir(pazartesi.isoformat(), pazar.isoformat())
        plan = {}
        for r in satirlar:
            plan[(r["calisan_id"], r["tarih"])] = r["vardiya_tipi_id"]
        return plan

    def onceki_hafta_plani(self, pazartesi):

        onceki = pazartesi - timedelta(days=7)
        eski_plan = self.haftalik_plan(onceki)
        sonuc = {}
        for anahtar in eski_plan:
            calisan_id = anahtar[0]
            tarih = anahtar[1]
            yeni = date.fromisoformat(tarih) + timedelta(days=7)
            sonuc[(calisan_id, yeni.isoformat())] = eski_plan[anahtar]
        return sonuc

    def saat_hesapla(self, tip_idleri):
        sureler = {}
        for t in self.vardiya_tipleri():
            sureler[t.id] = t.sure_saat
        toplam = 0
        for i in tip_idleri:
            if i is not None and i in sureler:
                toplam += sureler[i]
        return toplam

    def haftalik_kaydet(self, pazartesi, plan):
        """plan: {(calisan_id, tarih_iso): tip_id veya None}. Uyarı listesi döndürür."""
        kaydet = []
        sil = []
        for anahtar in plan:
            calisan_id = anahtar[0]
            tarih = anahtar[1]
            tip = plan[anahtar]
            if tip is None:
                sil.append((calisan_id, tarih))
            else:
                a = Atama(calisan_id, tip, date.fromisoformat(tarih))
                kaydet.append((a.calisan_id, a.vardiya_tipi_id, a.tarih_iso))
        self.db.atamalari_toplu_kaydet(kaydet, sil)
        return self.asim_uyarilari(plan)

    def asim_uyarilari(self, plan):
        uyarilar = []
        for c in self.calisanlari_getir():
            tipler = []
            for anahtar in plan:
                if anahtar[0] == c.id:
                    tipler.append(plan[anahtar])
            saat = self.saat_hesapla(tipler)
            if saat > self.HAFTALIK_SAAT_SINIRI:
                uyarilar.append(f"{c.tam_ad}: {saat_yazi(saat)} saat (sınır {self.HAFTALIK_SAAT_SINIRI})")
        return uyarilar

    def csv_aktar(self, yol, pazartesi):

        gunler = self.hafta_gunleri(pazartesi)
        tipler = {}
        for t in self.vardiya_tipleri():
            tipler[t.id] = t
        plan = self.haftalik_plan(pazartesi)

        baslik = ["Çalışan", "Departman"]
        for i in range(7):
            baslik.append(GUN_ADLARI[i] + " " + gunler[i].strftime("%d.%m"))
        baslik.append("Toplam Saat")

        dosya = open(yol, "w", encoding="utf-8-sig")
        try:
            dosya.write(";".join(baslik) + "\n")
            for c in self.calisanlari_getir():
                satir = [c.tam_ad, c.departman_adi]
                secilenler = []
                for g in gunler:
                    tip_id = plan.get((c.id, g.isoformat()))
                    secilenler.append(tip_id)
                    if tip_id:
                        satir.append(tipler[tip_id].etiket)
                    else:
                        satir.append("-")
                satir.append(saat_yazi(self.saat_hesapla(secilenler)))
                dosya.write(";".join(satir) + "\n")
        finally:
            dosya.close()