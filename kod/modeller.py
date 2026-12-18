"""Model / iş mantığı sınıfları (OOP katmanı)."""


class DogrulamaHatasi(ValueError):
    """Kullanıcı girişi geçersiz olduğunda fırlatılır."""


class Kisi:
    """Ebeveyn sınıf: ad, soyad ve telefon bilgisi taşıyan kişi."""

    def __init__(self, ad, soyad, telefon=""):
        self.ad = ad
        self.soyad = soyad
        self.telefon = telefon

    def _isim_dogrula(self, deger, alan):
        if deger is None:
            deger = ""
        deger = deger.strip()
        if len(deger) < 2:
            raise DogrulamaHatasi(f"{alan} en az 2 karakter olmalıdır.")
        for karakter in deger:
            if not (karakter.isalpha() or karakter in " '-"):
                raise DogrulamaHatasi(f"{alan} yalnızca harf içermelidir.")
        return deger

    @property
    def ad(self):
        return self._ad

    @ad.setter
    def ad(self, deger):
        self._ad = self._isim_dogrula(deger, "Ad")

    @property
    def soyad(self):
        return self._soyad

    @soyad.setter
    def soyad(self, deger):
        self._soyad = self._isim_dogrula(deger, "Soyad")

    @property
    def telefon(self):
        return self._telefon

    @telefon.setter
    def telefon(self, deger):
        if deger is None:
            deger = ""
        for karakter in " -()":
            deger = deger.replace(karakter, "")
        if deger != "":
            if not deger.isdigit() or len(deger) < 10 or len(deger) > 11:
                raise DogrulamaHatasi("Telefon 10-11 haneli rakamlardan oluşmalıdır.")
        self._telefon = deger

    @property
    def tam_ad(self):
        return f"{self.ad} {self.soyad}"

    def __str__(self):
        return self.tam_ad


class Calisan(Kisi):
    """Kisi sınıfından türeyen, bir departmana bağlı çalışan."""

    def __init__(self, ad, soyad, telefon="", departman_id=None,
                 id=None, departman_adi=""):
        super().__init__(ad, soyad, telefon)
        if departman_id is None:
            raise DogrulamaHatasi("Lütfen bir departman seçiniz.")
        self.departman_id = departman_id
        self.departman_adi = departman_adi
        self.id = id

    def __str__(self):
        return f"{self.tam_ad} ({self.departman_adi})"


class Departman:
    def __init__(self, ad, id=None):
        self.ad = ad
        self.id = id

    @property
    def ad(self):
        return self._ad

    @ad.setter
    def ad(self, deger):
        if deger is None:
            deger = ""
        deger = deger.strip()
        if len(deger) < 2:
            raise DogrulamaHatasi("Departman adı en az 2 karakter olmalıdır.")
        self._ad = deger


class VardiyaTipi:
    """Seçilebilir vardiya: ad + başlangıç/bitiş saati (SS:DD)."""

    def __init__(self, ad, baslangic, bitis, id=None):
        self.ad = ad
        self.baslangic = baslangic
        self.bitis = bitis
        self.id = id

    @property
    def ad(self):
        return self._ad

    @ad.setter
    def ad(self, deger):
        if deger is None:
            deger = ""
        deger = deger.strip()
        if deger == "":
            raise DogrulamaHatasi("Vardiya adı boş olamaz.")
        self._ad = deger

    def _saat_dogrula(self, deger, alan):
        mesaj = f"{alan} SS:DD biçiminde olmalıdır (örn. 08:00)."
        if deger is None:
            raise DogrulamaHatasi(mesaj)
        parcalar = deger.split(":")
        if len(parcalar) != 2:
            raise DogrulamaHatasi(mesaj)
        saat = parcalar[0]
        dakika = parcalar[1]
        if len(saat) != 2 or len(dakika) != 2:
            raise DogrulamaHatasi(mesaj)
        if not saat.isdigit() or not dakika.isdigit():
            raise DogrulamaHatasi(mesaj)
        if int(saat) > 23 or int(dakika) > 59:
            raise DogrulamaHatasi(mesaj)
        return deger

    @property
    def baslangic(self):
        return self._baslangic

    @baslangic.setter
    def baslangic(self, deger):
        self._baslangic = self._saat_dogrula(deger, "Başlangıç saati")

    @property
    def bitis(self):
        return self._bitis

    @bitis.setter
    def bitis(self, deger):
        self._bitis = self._saat_dogrula(deger, "Bitiş saati")
        # __init__ içinde önce baslangic atandığı için _baslangic burada vardır
        if self._bitis == self._baslangic:
            raise DogrulamaHatasi("Başlangıç ve bitiş saati aynı olamaz.")

    def _dakika(self, saat):
        parcalar = saat.split(":")
        return int(parcalar[0]) * 60 + int(parcalar[1])

    @property
    def sure_saat(self):
        """Vardiya süresi (saat). Bitiş <= başlangıç ise ertesi güne taşar."""
        fark = self._dakika(self.bitis) - self._dakika(self.baslangic)
        if fark <= 0:
            fark += 24 * 60
        return fark / 60

    @property
    def etiket(self):
        return f"{self.ad} ({self.baslangic}-{self.bitis})"

    def __str__(self):
        return self.etiket


class Atama:
    """Bir çalışanın belirli bir güne atanmış vardiyası."""

    def __init__(self, calisan_id, vardiya_tipi_id, tarih, id=None):
        if tarih is None:
            raise DogrulamaHatasi("Tarih geçersiz.")
        self.calisan_id = calisan_id
        self.vardiya_tipi_id = vardiya_tipi_id
        self.tarih = tarih
        self.id = id

    @property
    def tarih_iso(self):
        return self.tarih.isoformat()