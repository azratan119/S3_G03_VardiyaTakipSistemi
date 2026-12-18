from tkinter import messagebox

import customtkinter as ctk

from gui_ortak import agac_olustur, hata_yakala


class DepartmanSekmesi(ctk.CTkFrame):
    def __init__(self, ana, servis, degisince=None):
        super().__init__(ana, fg_color="transparent")
        self.servis = servis
        self.degisince = degisince
        self.secili_id = None

        form = ctk.CTkFrame(self)
        form.pack(side="left", fill="y", padx=10, pady=10)
        ctk.CTkLabel(form, text="Departman", font=("Segoe UI", 16, "bold")).pack(padx=15, pady=(15, 5))
        self.ad_giris = ctk.CTkEntry(form, width=220, placeholder_text="Departman adı")
        self.ad_giris.pack(padx=15, pady=5)
        for metin, komut in (("Ekle", self.ekle), ("Güncelle", self.guncelle),
                             ("Sil", self.sil), ("Temizle", self.temizle)):
            ctk.CTkButton(form, text=metin, width=220, command=komut).pack(padx=15, pady=4)

        kap, self.agac = agac_olustur(self, [("ad", "Departman", 300), ("sayi", "Çalışan sayısı", 120)])
        kap.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        self.agac.bind("<<TreeviewSelect>>", self.secildi)
        self.yenile()

    def yenile(self):
        self.agac.delete(*self.agac.get_children())
        sayilar = {}
        for c in self.servis.calisanlari_getir():
            sayilar[c.departman_id] = sayilar.get(c.departman_id, 0) + 1
        for d in self.servis.departmanlari_getir():
            self.agac.insert("", "end", iid=str(d.id), values=(d.ad, sayilar.get(d.id, 0)))

    def secildi(self, _olay=None):
        sec = self.agac.selection()
        if sec:
            self.secili_id = int(sec[0])
            self.ad_giris.delete(0, "end")
            self.ad_giris.insert(0, self.agac.item(sec[0], "values")[0])

    def temizle(self):
        self.secili_id = None
        self.ad_giris.delete(0, "end")
        self.agac.selection_remove(self.agac.selection())

    def _bitti(self):
        self.temizle()
        self.yenile()
        if self.degisince:
            self.degisince()

    @hata_yakala
    def ekle(self):
        self.servis.departman_ekle(self.ad_giris.get())
        self._bitti()

    @hata_yakala
    def guncelle(self):
        if self.secili_id is None:
            return messagebox.showinfo("Bilgi", "Önce listeden bir departman seçin.")
        self.servis.departman_guncelle(self.secili_id, self.ad_giris.get())
        self._bitti()

    @hata_yakala
    def sil(self):
        if self.secili_id is None:
            return messagebox.showinfo("Bilgi", "Önce listeden bir departman seçin.")
        if messagebox.askyesno("Onay", "Seçili departman silinsin mi?"):
            self.servis.departman_sil(self.secili_id)
            self._bitti()
