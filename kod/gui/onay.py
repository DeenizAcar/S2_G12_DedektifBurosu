"""Uygulamanın ortak onay penceresi (silme, çıkış, kaydedilmemiş değişiklik)."""
import tkinter as tk

import customtkinter as ctk

from gui import tema


def sor(ust, baslik, mesaj, evet="Sil", hayir="Vazgeç"):
    """Kâğıt temalı bir soru penceresi açar; evet seçilirse True döndürür."""
    kok = ust.winfo_toplevel()
    pencere = tk.Toplevel(kok, bg=tema.RENKLER["kagit"])
    pencere.title(baslik)
    pencere.resizable(False, False)
    pencere.transient(kok)
    cevap = tk.BooleanVar(pencere, False)

    def kapat(sonuc):
        cevap.set(sonuc)
        pencere.destroy()

    ctk.CTkLabel(pencere, text=mesaj, wraplength=420, justify="left", fg_color=tema.RENKLER["kagit"],
                 text_color=tema.RENKLER["murekkep"], font=(tema.DAKTILO, 14, "bold")
                 ).pack(padx=28, pady=(24, 18))
    satir = tk.Frame(pencere, bg=tema.RENKLER["kagit"])
    satir.pack(pady=(0, 20))
    for metin, sonuc, renk, ustune in ((hayir, False, "#5d6458", "#4a5046"),
                                       (evet, True, tema.RENKLER["kirmizi"], tema.RENKLER["kirmizi_hover"])):
        ctk.CTkButton(satir, text=metin, width=130, height=38, corner_radius=3, fg_color=renk,
                      hover_color=ustune, font=(tema.DAKTILO, 14, "bold"),
                      command=lambda s=sonuc: kapat(s)).pack(side="left", padx=8)

    pencere.protocol("WM_DELETE_WINDOW", lambda: kapat(False))
    pencere.bind("<Escape>", lambda _: kapat(False))
    pencere.update_idletasks()
    x = kok.winfo_rootx() + (kok.winfo_width() - pencere.winfo_width()) // 2
    y = kok.winfo_rooty() + (kok.winfo_height() - pencere.winfo_height()) // 3
    pencere.geometry(f"+{max(0, x)}+{max(0, y)}")
    pencere.wait_visibility()
    pencere.grab_set()
    pencere.focus_set()
    pencere.wait_window()
    return cevap.get()
