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