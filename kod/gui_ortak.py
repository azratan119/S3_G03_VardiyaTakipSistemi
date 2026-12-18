
import functools
import sqlite3
from tkinter import messagebox, ttk

from modeller import DogrulamaHatasi


def hata_yakala(islev):

    @functools.wraps(islev)
    def sarmal(*args, **kwargs):
        try:
            return islev(*args, **kwargs)
        except DogrulamaHatasi as hata:
            messagebox.showwarning("Geçersiz giriş", str(hata))
        except sqlite3.Error as hata:
            messagebox.showerror("Veri tabanı hatası", str(hata))
        except OSError as hata:
            messagebox.showerror("Dosya hatası", str(hata))
    return sarmal


def stil_ayarla():
    stil = ttk.Style()
    stil.theme_use("clam")
    stil.configure("Treeview", rowheight=28, font=("Segoe UI", 11))
    stil.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))


def agac_olustur(ebeveyn, kolonlar):

    kap = ttk.Frame(ebeveyn)
    agac = ttk.Treeview(kap, columns=[k[0] for k in kolonlar],
                        show="headings", selectmode="browse")
    for anahtar, baslik, genislik in kolonlar:
        agac.heading(anahtar, text=baslik)
        agac.column(anahtar, width=genislik, anchor="w")
    kaydirma = ttk.Scrollbar(kap, orient="vertical", command=agac.yview)
    agac.configure(yscrollcommand=kaydirma.set)
    agac.pack(side="left", fill="both", expand=True)
    kaydirma.pack(side="right", fill="y")
    return kap, agac
