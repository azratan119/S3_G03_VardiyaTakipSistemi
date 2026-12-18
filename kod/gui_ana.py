import customtkinter as ctk

from gui_calisanlar import CalisanSekmesi
from gui_departmanlar import DepartmanSekmesi
from gui_ortak import stil_ayarla
from gui_plan import PlanSekmesi
from gui_vardiyalar import VardiyaSekmesi


class Uygulama(ctk.CTk):
    def __init__(self, servis):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        stil_ayarla()
        self.title("Vardiya Takip Sistemi")
        self.geometry("1280x720")
        self.minsize(1000, 600)

        self.sekmeler = ctk.CTkTabview(self, command=self.sekme_degisti)
        self.sekmeler.pack(fill="both", expand=True, padx=10, pady=10)
        for ad in ("Haftalık Plan", "Çalışanlar", "Vardiya Tipleri", "Departmanlar"):
            self.sekmeler.add(ad)

        self.plan = PlanSekmesi(self.sekmeler.tab("Haftalık Plan"), servis)
        self.calisan = CalisanSekmesi(self.sekmeler.tab("Çalışanlar"), servis, self.plan_yenile)
        self.vardiya = VardiyaSekmesi(self.sekmeler.tab("Vardiya Tipleri"), servis, self.plan_yenile)
        self.departman = DepartmanSekmesi(self.sekmeler.tab("Departmanlar"), servis, self.calisan_yenile)
        for sekme in (self.plan, self.calisan, self.vardiya, self.departman):
            sekme.pack(fill="both", expand=True)

    def plan_yenile(self):
        self.departman.yenile()

    def calisan_yenile(self):
        self.calisan.yenile()

    def sekme_degisti(self):
        secili = self.sekmeler.get()
        if secili == "Haftalık Plan":
            self.plan.yenile()
        elif secili == "Çalışanlar":
            self.calisan.yenile()
        elif secili == "Departmanlar":
            self.departman.yenile()
