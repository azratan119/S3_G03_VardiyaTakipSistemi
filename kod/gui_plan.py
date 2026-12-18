from datetime import date, timedelta
from tkinter import filedialog, messagebox

import customtkinter as ctk

from gui_ortak import hata_yakala

GUN_KISA = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
BOS = "—"


class PlanSekmesi(ctk.CTkFrame):
    """Haftalık vardiya tablosu: satır = çalışan, sütun = gün."""

    def __init__(self, ana, servis):
        super().__init__(ana, fg_color="transparent")
        self.servis = servis
        self.pazartesi = servis.hafta_baslangic(date.today())
        self.hucreler = {}      # (calisan_id, tarih_iso) -> StringVar
        self.toplam_etiket = {}  # calisan_id -> CTkLabel
        self.etiket_id = {}     # menü metni -> vardiya_tipi_id
        self.degisti = False

        ust = ctk.CTkFrame(self)
        ust.pack(fill="x", padx=10, pady=(10, 5))
        ctk.CTkButton(ust, text="◀ Önceki", width=90, command=lambda: self.hafta_git(-7)).pack(side="left", padx=4, pady=8)
        self.hafta_etiketi = ctk.CTkLabel(ust, text="", font=("Segoe UI", 15, "bold"), width=220)
        self.hafta_etiketi.pack(side="left", padx=4)
        ctk.CTkButton(ust, text="Sonraki ▶", width=90, command=lambda: self.hafta_git(7)).pack(side="left", padx=4)
        ctk.CTkButton(ust, text="Bu Hafta", width=90, command=self.bu_hafta).pack(side="left", padx=4)
        ctk.CTkButton(ust, text="CSV Aktar", width=100, fg_color="gray40", command=self.csv_aktar).pack(side="right", padx=4)
        ctk.CTkButton(ust, text="Kaydet", width=100, fg_color="#2e7d32", hover_color="#1b5e20", command=self.kaydet).pack(side="right", padx=4)
        ctk.CTkButton(ust, text="Haftayı Temizle", width=120, fg_color="gray40", command=self.haftayi_temizle).pack(side="right", padx=4)
        ctk.CTkButton(ust, text="Önceki Haftadan Kopyala", width=170, command=self.kopyala).pack(side="right", padx=4)

        self.tablo = ctk.CTkScrollableFrame(self)
        self.tablo.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.yenile()

    # ---------- tablo kurulumu ----------
    def yenile(self):
        for w in self.tablo.winfo_children():
            w.destroy()
        self.hucreler.clear()
        self.toplam_etiket.clear()
        tipler = self.servis.vardiya_tipleri()
        self.etiket_id = {t.etiket: t.id for t in tipler}
        self.id_etiket = {t.id: t.etiket for t in tipler}
        calisanlar = self.servis.calisanlari_getir()
        gunler = self.servis.hafta_gunleri(self.pazartesi)
        plan = self.servis.haftalik_plan(self.pazartesi)

        self.hafta_etiketi.configure(
            text=f"{gunler[0].strftime('%d.%m.%Y')} - {gunler[-1].strftime('%d.%m.%Y')}")

        basliklar = ["Çalışan"] + [f"{GUN_KISA[i]}\n{g.strftime('%d.%m')}" for i, g in enumerate(gunler)] + ["Toplam"]
        for sutun, metin in enumerate(basliklar):
            ctk.CTkLabel(self.tablo, text=metin, font=("Segoe UI", 12, "bold")).grid(
                row=0, column=sutun, padx=3, pady=4, sticky="nsew")

        degerler = [BOS] + list(self.etiket_id)
        for satir, c in enumerate(calisanlar, start=1):
            ctk.CTkLabel(self.tablo, text=f"{c.tam_ad}\n{c.departman_adi}", anchor="w",
                         justify="left").grid(row=satir, column=0, padx=6, pady=2, sticky="w")
            for sutun, g in enumerate(gunler, start=1):
                tip_id = plan.get((c.id, g.isoformat()))
                var = ctk.StringVar(value=self.id_etiket.get(tip_id, BOS))
                ctk.CTkOptionMenu(self.tablo, values=degerler, variable=var, width=136,
                                  font=("Segoe UI", 11), dropdown_font=("Segoe UI", 11),
                                  command=lambda _d: self._degisti()).grid(
                    row=satir, column=sutun, padx=2, pady=2)
                self.hucreler[(c.id, g.isoformat())] = var
            etiket = ctk.CTkLabel(self.tablo, text="0 sa", font=("Segoe UI", 12, "bold"))
            etiket.grid(row=satir, column=8, padx=6)
            self.toplam_etiket[c.id] = etiket
        self.degisti = False
        self._toplamlari_guncelle()

    # ---------- durum ----------
    def _mevcut_plan(self):
        plan = {}
        for anahtar, var in self.hucreler.items():
            plan[anahtar] = self.etiket_id.get(var.get())
        return plan

    def _degisti(self):
        self.degisti = True
        self._toplamlari_guncelle()

    def _toplamlari_guncelle(self):
        plan = self._mevcut_plan()
        siniri = self.servis.HAFTALIK_SAAT_SINIRI
        for cid, etiket in self.toplam_etiket.items():
            saat = self.servis.saat_hesapla([t for (c, _), t in plan.items() if c == cid])
            etiket.configure(text=f"{saat:g} sa",
                             text_color="#c62828" if saat > siniri else ("gray10", "gray90"))

    def _kaydedilmemis_kontrol(self):
        """True dönerse devam edilebilir."""
        if not self.degisti:
            return True
        cevap = messagebox.askyesnocancel(
            "Kaydedilmemiş değişiklikler", "Bu haftadaki değişiklikler kaydedilsin mi?")
        if cevap is None:
            return False
        if cevap:
            return self.kaydet()
        return True

    # ---------- işlemler ----------
    def hafta_git(self, gun):
        if self._kaydedilmemis_kontrol():
            self.pazartesi += timedelta(days=gun)
            self.yenile()

    def bu_hafta(self):
        if self._kaydedilmemis_kontrol():
            self.pazartesi = self.servis.hafta_baslangic(date.today())
            self.yenile()

    @hata_yakala
    def kaydet(self):
        uyarilar = self.servis.haftalik_kaydet(self.pazartesi, self._mevcut_plan())
        self.degisti = False
        if uyarilar:
            messagebox.showwarning("Kaydedildi — haftalık süre uyarısı",
                                   "Haftalık süre sınırı aşılıyor:\n\n" + "\n".join(uyarilar))
        else:
            messagebox.showinfo("Kaydedildi", "Haftalık plan kaydedildi.")
        return True

    def haftayi_temizle(self):
        for var in self.hucreler.values():
            var.set(BOS)
        self._degisti()

    @hata_yakala
    def kopyala(self):
        onceki = self.servis.onceki_hafta_plani(self.pazartesi)
        if not onceki:
            return messagebox.showinfo("Bilgi", "Önceki haftada kayıtlı plan yok.")
        if not messagebox.askyesno("Onay", "Bu haftanın tablosu önceki haftanınkiyle değiştirilsin mi?\n(Kaydet'e basana kadar kalıcı olmaz.)"):
            return
        for anahtar, var in self.hucreler.items():
            var.set(self.id_etiket.get(onceki.get(anahtar), BOS))
        self._degisti()

    @hata_yakala
    def csv_aktar(self):
        if not self._kaydedilmemis_kontrol():
            return
        yol = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")],
            initialfile=f"vardiya_{self.pazartesi.isoformat()}.csv")
        if yol:
            self.servis.csv_aktar(yol, self.pazartesi)
            messagebox.showinfo("Tamam", "CSV dosyası kaydedildi.")
