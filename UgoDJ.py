# -*- coding: utf-8 -*-
"""UGO DJ - finestra con bottoni grandi. Avvia questo file (o "AVVIA UGO DJ.bat").
Suona solo la TUA musica e le TUE basi karaoke: niente internet, niente YouTube."""
import os, sys, threading
import tkinter as tk
from tkinter import font as tkfont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ugo_dj as U

# avvio audio (cassa predefinita del computer)
try:
    import pygame
    pygame.mixer.init()
except Exception as e:
    import tkinter.messagebox as mb
    tk.Tk().withdraw(); mb.showerror("Ugo DJ", f"Manca qualcosa per l'audio: {e}\nLancia prima INSTALLA UGO DJ.bat"); sys.exit(1)

# voce di Ugo per il conto alla rovescia (se c'e' edge-tts, altrimenti silenzioso)
def parla(testo):
    try:
        import asyncio, edge_tts, tempfile
        f = os.path.join(tempfile.gettempdir(), "ugo_voce.mp3")
        asyncio.run(edge_tts.Communicate(testo, "it-IT-DiegoNeural", rate="+8%").save(f))
        s = pygame.mixer.Sound(f); s.set_volume(1.0); s.play()
    except Exception:
        pass

SF, PANN, AZ, TX, VERDE, ARANCIO, ROSSO = "#0b1426", "#13213d", "#5fd4ff", "#e8f1ff", "#5ee08a", "#ffb347", "#ff6b6b"
root = tk.Tk()
root.title("Ugo DJ - le feste con te")
root.configure(bg=SF)
root.geometry("820x720")
root.minsize(640, 600)

grande = tkfont.Font(family="Segoe UI", size=22, weight="bold")
medio = tkfont.Font(family="Segoe UI", size=16, weight="bold")
piccolo = tkfont.Font(family="Segoe UI", size=14)

tk.Label(root, text="🎧 UGO DJ", font=tkfont.Font(family="Segoe UI", size=34, weight="bold"),
         bg=SF, fg=AZ).pack(pady=(14, 2))
stato = tk.Label(root, text="Pronto! Scegli la musica.", font=medio, bg=SF, fg=TX, wraplength=780)
stato.pack(pady=(0, 10))

def di(testo, colore=TX):
    stato.config(text=testo, fg=colore)

def in_sottofondo(fn, attesa="Un attimo, cerco la musica..."):
    di(attesa, AZ)
    def run():
        try:
            fn()
        except Exception as e:
            di(f"Ops: {e}", ROSSO)
    threading.Thread(target=run, daemon=True).start()

def bottone(cornice, testo, comando, bg=AZ, fg="#06203a"):
    b = tk.Button(cornice, text=testo, command=comando, font=grande, bg=bg, fg=fg,
                  activebackground=bg, relief="flat", bd=0, height=2, cursor="hand2",
                  wraplength=360, justify="center")
    return b

NO_MUSICA = "Non trovo musica nel computer. Metti le canzoni nella cartella Musica (vedi il LEGGIMI)."

def _msg_festa(et, ok, su_misura):
    if not ok:
        return NO_MUSICA, ROSSO
    if su_misura:
        return f"{et}: musica partita! 🎶", VERDE
    return f"{et}: non ho canzoni di questo tema, metto tutta la tua musica. (Crea una cartella '{et.split()[-1]}' per averle su misura.)", ARANCIO

# --- feste
def metti_festa(tema):
    def go():
        et, ok, su = U.festa(tema)
        t, c = _msg_festa(et, ok, su); di(t, c)
    in_sottofondo(go)

def festa_mixata():
    def go():
        et, ok, su = U.festa_mix(None, 6)
        if ok:
            di(f"{et} MIXATA: le canzoni sfumano una nell'altra! 🎚️" if su else f"{et} MIXATA con tutta la tua musica! 🎚️", VERDE)
        else:
            di(NO_MUSICA, ROSSO)
    in_sottofondo(go, "Preparo il mix da DJ...")

griglia = tk.Frame(root, bg=SF); griglia.pack(padx=18, pady=6, fill="x")
for i in range(2):
    griglia.columnconfigure(i, weight=1, uniform="x")
feste = [("🎄 Natale", "natale"), ("🎉 Capodanno", "capodanno"),
         ("🍝 Cenone", "cenone"), ("💃 Balli", "ballo")]
for n, (txt, tema) in enumerate(feste):
    bottone(griglia, txt, lambda t=tema: metti_festa(t)).grid(row=n // 2, column=n % 2, sticky="ew", padx=6, pady=6)
bottone(root, "🎚️ Festa MIXATA (DJ non-stop)", festa_mixata, bg="#2a3b5c", fg=AZ).pack(padx=18, pady=(2, 6), fill="x")

# --- la mia musica + cerca
def mia():
    def go():
        br = U.mia_musica(None)
        di(f"La tua musica! Parte: {br[0][0]}" if br else NO_MUSICA, VERDE if br else ROSSO)
    in_sottofondo(go, "Cerco la tua musica...")

def cerca_testo():
    q = casella.get().strip()
    if not q:
        di("Scrivi una canzone o un cantante.", ARANCIO); return
    def go():
        br = U.cerca_locale(q, 20)
        if br:
            U.L.metti(br); di(f"Metto: {br[0][0]}", VERDE)
        else:
            di("Non ho trovato niente con quel nome nella tua musica.", ROSSO)
    in_sottofondo(go)

def cerca_basi():
    q = casella.get().strip()
    def go():
        basi = U.elenco_basi(q, 25)
        if basi:
            di(f"Basi tue ({len(basi)}): " + "  •  ".join(basi[:25]), VERDE)
        else:
            di("Nessuna base karaoke trovata. Mettile nella cartella basi_karaoke (vedi il LEGGIMI).", ARANCIO)
    in_sottofondo(go, "Cerco tra le tue basi...")

def karaoke():
    q = casella.get().strip()
    if not q:
        di("Scrivi la canzone da cantare, poi premi Karaoke.", ARANCIO); return
    def go():
        t, dove = U.apri_karaoke(q)
        if not t:
            di("Karaoke non trovato tra le tue basi. Aggiungine in basi_karaoke (vedi il LEGGIMI).", ROSSO)
        elif dove == "audio_locale":
            di(f"Base karaoke: {t} (solo musica). Canta! 🎤", VERDE)
        else:
            di(f"Karaoke a schermo: {t}. Canta seguendo le parole! 🎤", VERDE)
    in_sottofondo(go, "Apro il karaoke...")

c2 = tk.Frame(root, bg=SF); c2.pack(padx=18, pady=6, fill="x")
for i in range(3):
    c2.columnconfigure(i, weight=1, uniform="c2")
bottone(c2, "🎵 La mia musica", mia, bg=VERDE).grid(row=0, column=0, sticky="ew", padx=6, pady=6)
bottone(c2, "🎤 Karaoke", karaoke, bg=ARANCIO).grid(row=0, column=1, sticky="ew", padx=6, pady=6)
bottone(c2, "📋 Che basi ho", cerca_basi, bg=PANN, fg=TX).grid(row=0, column=2, sticky="ew", padx=6, pady=6)

tk.Label(root, text="Cerca una canzone o un cantante (nella tua musica):", font=piccolo, bg=SF, fg=TX).pack(pady=(8, 2))
casella = tk.Entry(root, font=grande, justify="center", bg=PANN, fg=TX, insertbackground=TX, relief="flat")
casella.pack(padx=18, fill="x", ipady=8)
casella.bind("<Return>", lambda e: cerca_testo())
bottone(root, "🔎 Metti questa", cerca_testo).pack(padx=18, pady=8, fill="x")

# --- comandi
def pausa():
    U.L.in_pausa = not U.L.in_pausa
    di("In pausa ⏸" if U.L.in_pausa else "Riprendo ▶", AZ)

def avanti():
    di("Prossima canzone ⏭" if U.L.avanti() else "Non c'è altro in coda.", AZ)

def stop():
    U.L.stop(); di("Musica ferma.", TX)

def countdown():
    def go():
        t, ok = U.conto_alla_rovescia(parla, True)
        di("Conto alla rovescia pronto! A mezzanotte: Buon anno! 🎆" if ok else "La mezzanotte è troppo lontana.", VERDE if ok else ARANCIO)
    in_sottofondo(go, "Preparo il conto alla rovescia...")

c3 = tk.Frame(root, bg=SF); c3.pack(padx=18, pady=6, fill="x")
for i in range(3):
    c3.columnconfigure(i, weight=1, uniform="c")
bottone(c3, "⏸ Pausa", pausa, bg=PANN, fg=TX).grid(row=0, column=0, sticky="ew", padx=6, pady=6)
bottone(c3, "⏭ Avanti", avanti, bg=PANN, fg=TX).grid(row=0, column=1, sticky="ew", padx=6, pady=6)
bottone(c3, "⏹ Stop", stop, bg=ROSSO, fg="#2a0808").grid(row=0, column=2, sticky="ew", padx=6, pady=6)

# volume
vframe = tk.Frame(root, bg=SF); vframe.pack(padx=18, pady=(4, 2), fill="x")
tk.Label(vframe, text="🔊 Volume", font=medio, bg=SF, fg=TX).pack(side="left")
def vol(v):
    U.L.volume = int(float(v)) / 100
scala = tk.Scale(vframe, from_=0, to=100, orient="horizontal", command=vol, bg=SF, fg=TX,
                 troughcolor=PANN, highlightthickness=0, font=piccolo, length=500, sliderlength=40)
scala.set(90); scala.pack(side="left", fill="x", expand=True, padx=10)

bottone(root, "🎆 Conto alla rovescia di Capodanno", countdown, bg="#2a3b5c", fg=AZ).pack(padx=18, pady=8, fill="x")

# tasti: barra spazio = pausa
root.bind("<space>", lambda e: pausa())
root.mainloop()
