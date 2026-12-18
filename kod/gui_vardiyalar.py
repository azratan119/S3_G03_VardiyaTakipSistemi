from tkinter import messagebox

import customtkinter as ctk

from gui_ortak import agac_olustur, hata_yakala

SAATLER = [f"{s:02d}" for s in range(24)]
DAKIKALAR = ["00", "15", "30", "45"]


class SaatSecici(ctk.CTkFrame):


    def __init__(self, ana, varsayilan="08:00"):
        super().__init__(ana, fg_color="transparent")
        self.saat = ctk.CTkOptionMenu(self, values=SAATLER, width=75)
        self.dakika = ctk.CTkOptionMenu(self, values=DAKIKALAR, width=75)
        self.saat.pack(side="left")
        ctk.CTkLabel(self, text=":").pack(side="left", padx=4)
        self.dakika.pack(side="left")
        self.ayarla(varsayilan)

    def al(self):
        return f"{self.saat.get()}:{self.dakika.get()}"

    def ayarla(self, deger):
        s, d = deger.split(":")
        self.saat.set(s)
        self.dakika.set(d if d in DAKIKALAR else "00")


class VardiyaSekmesi(ctk.CTkFrame):
    def __init__(self, ana, servis, degisince=None):
        super().__init__(ana, fg_color="transparent")
        self.servis = servis
        self.degisince = degisince
        self.secili_id = None

        form = ctk.CTkFrame(self)
        form.pack(side="left", fill="y", padx=10, pady=10)
        ctk.CTkLabel(form, text="Vardiya Tipi", font=("Segoe UI", 16, "bold")).pack(padx=15, pady=(15, 5))
        self.ad = ctk.CTkEntry(form, width=220, placeholder_text="Vardiya adı (örn. Sabah)")
        self.ad.pack(padx=15, pady=5)
        ctk.CTkLabel(form, text="Başlangıç saati").pack(padx=15, anchor="w")
        self.baslangic = SaatSecici(form, "08:00")
        self.baslangic.pack(padx=15, pady=5, anchor="w")
        ctk.CTkLabel(form, text="Bitiş saati").pack(padx=15, anchor="w")
        self.bitis = SaatSecici(form, "16:00")
        self.bitis.pack(padx=15, pady=5, anchor="w")
        for metin, komut in (("Ekle", self.ekle), ("Güncelle", self.guncelle),
                             ("Sil", self.sil), ("Temizle", self.temizle)):
            ctk.CTkButton(form, text=metin, width=220, command=komut).pack(padx=15, pady=4)

        kap, self.agac = agac_olustur(self, [
            ("ad", "Vardiya", 160), ("bas", "Başlangıç", 100),
            ("bit", "Bitiş", 100), ("sure", "Süre (saat)", 100)])
        kap.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        self.agac.bind("<<TreeviewSelect>>", self.secildi)
        self.yenile()

    def yenile(self):
        self.agac.delete(*self.agac.get_children())
        for t in self.servis.vardiya_tipleri():
            self.agac.insert("", "end", iid=str(t.id),
                             values=(t.ad, t.baslangic, t.bitis, f"{t.sure_saat:g}"))

    def secildi(self, _olay=None):
        sec = self.agac.selection()
        if not sec:
            return
        self.secili_id = int(sec[0])
        ad, bas, bit, _ = self.agac.item(sec[0], "values")
        self.ad.delete(0, "end")
        self.ad.insert(0, ad)
        self.baslangic.ayarla(bas)
        self.bitis.ayarla(bit)

    def temizle(self):
        self.secili_id = None
        self.ad.delete(0, "end")
        self.agac.selection_remove(self.agac.selection())

    def _bitti(self):
        self.temizle()
        self.yenile()
        if self.degisince:
            self.degisince()

    @hata_yakala
    def ekle(self):
        self.servis.tip_ekle(self.ad.get(), self.baslangic.al(), self.bitis.al())
        self._bitti()

    @hata_yakala
    def guncelle(self):
        if self.secili_id is None:
            return messagebox.showinfo("Bilgi", "Önce listeden bir vardiya seçin.")
        self.servis.tip_guncelle(self.secili_id, self.ad.get(),
                                 self.baslangic.al(), self.bitis.al())
        self._bitti()

    @hata_yakala
    def sil(self):
        if self.secili_id is None:
            return messagebox.showinfo("Bilgi", "Önce listeden bir vardiya seçin.")
        if messagebox.askyesno("Onay", "Seçili vardiya tipi silinsin mi?"):
            self.servis.tip_sil(self.secili_id)
            self._bitti()
