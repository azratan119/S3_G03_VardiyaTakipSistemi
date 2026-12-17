class DogrulamaHatasi(ValueError):
    """kulllanıcı girişi geçersizse fırlatılır"""

class Kisi:
    """ebeveyn sınıfı: ad soyad ve telefon bilgisi"""

    def __init__(self, ad, soyad, telefon=""):
        self.ad=ad
        self.soyad=soyad
        self.telefon=telefon

    def _isim_dogrula(self, deger, alan):
        if deger is None:
            deger=""
        deger=deger.strip()
        if len(deger)<2:
            raise DogrulamaHatasi(f"{alan} en az 2 karakter olmalıdır.")
        for karakter in deger:
            if not (karakter.isalpha() or karakter in " '-"):
                raise DogrulamaHatasi(f"{alan} yalnızca harf içermelidir")
        return deger

    @property
    def ad(self):
        return self._ad

    @ad.setter
    def ad(self, deger):
        self._ad=self._isim_dogrula(deger, "Ad")

    @property
    def soyad(self):
        return self._soyad

    @soyad.setter
    def soyad(self, deger):
        self._soyad=self._isim_dogrula(deger, "Soyad")

    @property
    def telefon(self):
        return self._telefon

    @telefon.setter
    def telefon(self, deger):
        if deger is None:
            deger=""
        for karakter in " -()":
            deger=deger.replace(karakter, "")
        if deger!="":
            if not deger.isdigit() or len(deger)<10 or len(deger)>11:
                raise DogrulamaHatasi("telefon 10-11 haneli olmalıdır.")
        self._telefon=deger

    @property
    def tam_ad(self):
        return f"{self.ad} {self.soyad}"

    def __str__(self):
        return self.tam_ad