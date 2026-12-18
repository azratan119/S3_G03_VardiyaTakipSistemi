from tkinter import messagebox

import customtkinter as ctk

from gui_ortak import agac_olustur, hata_yakala


class CalisanSekmesi(ctk.CTkFrame):
    def __init__(self, ana, servis, degisince=None):
        super().__init__(ana, fg_color="transparent")
        self.servis = servis
        self.degisince = degisince
        self.secili_id = None
        self.departmanlar = {}

        form = ctk.CTkFrame(self)
        form.pack(side="left", fill="y", padx=10, pady=10)
        ctk.CTkLabel(form, text="Çalışan", font=("Segoe UI", 16, "bold")).pack(padx=15, pady=(15, 5))
        self.ad = ctk.CTkEntry(form, width=220, placeholder_text="Ad")
        self.soyad = ctk.CTkEntry(form, width=220, placeholder_text="Soyad")
        self.telefon = ctk.CTkEntry(form, width=220, placeholder_text="Telefon (isteğe bağlı)")
        for g in (self.ad, self.soyad, self.telefon):
            g.pack(padx=15, pady=5)
        self.departman_menu = ctk.CTkOptionMenu(form, width=220, values=["-"])
        self.departman_menu.pack(padx=15, pady=5)
        for metin, komut in (("Ekle", self.ekle), ("Güncelle", self.guncelle),
                             ("Sil", self.sil), ("Temizle", self.temizle)):
            ctk.CTkButton(form, text=metin, width=220, command=komut).pack(padx=15, pady=4)

        kap, self.agac = agac_olustur(self, [
            ("ad", "Ad", 150), ("soyad", "Soyad", 150),
            ("telefon", "Telefon", 130), ("departman", "Departman", 150)])
        kap.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        self.agac.bind("<<TreeviewSelect>>", self.secildi)
        self.yenile()

    def yenile(self):
        self.departmanlar = {d.ad: d.id for d in self.servis.departmanlari_getir()}
        adlar = list(self.departmanlar) or ["-"]
        self.departman_menu.configure(values=adlar)
        if self.departman_menu.get() not in adlar:
            self.departman_menu.set(adlar[0])
        self.agac.delete(*self.agac.get_children())
        for c in self.servis.calisanlari_getir():
            self.agac.insert("", "end", iid=str(c.id),
                             values=(c.ad, c.soyad, c.telefon, c.departman_adi))

    def secildi(self, _olay=None):
        sec = self.agac.selection()
        if not sec:
            return
        self.secili_id = int(sec[0])
        ad, soyad, tel, dep = self.agac.item(sec[0], "values")
        for giris, deger in ((self.ad, ad), (self.soyad, soyad), (self.telefon, tel)):
            giris.delete(0, "end")
            giris.insert(0, deger)
        self.departman_menu.set(dep)

    def temizle(self):
        self.secili_id = None
        for g in (self.ad, self.soyad, self.telefon):
            g.delete(0, "end")
        self.agac.selection_remove(self.agac.selection())

    def _bitti(self):
        self.temizle()
        self.yenile()
        if self.degisince:
            self.degisince()

    def _form(self):
        return (self.ad.get(), self.soyad.get(), self.telefon.get(),
                self.departmanlar.get(self.departman_menu.get()))

    @hata_yakala
    def ekle(self):
        self.servis.calisan_ekle(*self._form())
        self._bitti()

    @hata_yakala
    def guncelle(self):
        if self.secili_id is None:
            return messagebox.showinfo("Bilgi", "Önce listeden bir çalışan seçin.")
        self.servis.calisan_guncelle(self.secili_id, *self._form())
        self._bitti()

    @hata_yakala
    def sil(self):
        if self.secili_id is None:
            return messagebox.showinfo("Bilgi", "Önce listeden bir çalışan seçin.")
        if messagebox.askyesno("Onay", "Çalışan ve tüm vardiya atamaları silinsin mi?"):
            self.servis.calisan_sil(self.secili_id)
            self._bitti()
