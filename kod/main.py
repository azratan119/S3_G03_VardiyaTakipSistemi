from veritabani import VeriTabani
from servis import VardiyaServisi
from gui_ana import Uygulama

if __name__ == "__main__":
    db = VeriTabani("vardiya.db")
    uygulama = Uygulama(VardiyaServisi(db))
    uygulama.mainloop()
    db.kapat()
