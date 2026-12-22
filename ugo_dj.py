# -*- coding: utf-8 -*-
"""UGO DJ - il disc jockey delle feste. 🎧
Suona LA TUA musica (la cartella Musica del computer, iTunes compreso) e le TUE basi karaoke.
Niente internet, niente YouTube: Ugo DJ usa solo i file che hai tu sul computer.
Bottoni grandi e facili da vedere, mix da DJ (le canzoni sfumano una nell'altra),
karaoke e conto alla rovescia di mezzanotte.
Programmi usati (gratis): pygame, imageio-ffmpeg, edge-tts. Li installa "INSTALLA UGO DJ.bat".
"""
import os, sys, random, subprocess, threading, time, datetime as dt


def _apri_file(percorso):
    """Apre un file col programma predefinito, su Windows, Mac o Linux."""
    try:
        if sys.platform.startswith("win"):
            os.startfile(percorso)   # solo Windows
        elif sys.platform == "darwin":
            subprocess.Popen(["open", percorso])
        else:
            subprocess.Popen(["xdg-open", percorso])
        return True
    except Exception as e:
        print(f"[ugo] apertura file: {e}")
        return False

ESTENSIONI = (".m4a", ".mp3", ".aac", ".flac", ".wav", ".wma", ".ogg", ".m4b")
_SALTA = (".m4p",)   # vecchi acquisti iTunes protetti: non si possono suonare

# Temi delle feste: Ugo cerca queste parole nei nomi dei TUOI file e cartelle.
# Se crei cartelle con questi nomi (es. Musica\Natale) e ci metti le canzoni, il tema e' perfetto.
TEMI = {
    "natale":    ("🎄 Natale",    ["natale", "christmas", "natal", "jingle", "santa", "neve", "xmas"], 15),
    "capodanno": ("🎉 Capodanno", ["capodanno", "dance", "party", "hit", "tormentone", "remix", "disco"], 20),
    "cenone":    ("🍝 Cenone",    ["cenone", "jazz", "swing", "lounge", "soft", "acustic", "piano"], 15),
    "ballo":     ("💃 Balli",     ["ballo", "balli", "dance", "liscio", "revival", "disco", "anni"], 20),
    "relax":     ("🕯️ Relax",    ["relax", "piano", "strumentale", "instrumental", "chill", "ambient"], 12),
}


def _ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def _cartelle_musica():
    """Dove Ugo cerca la TUA musica: la cartella impostata (MUSICA_UGO o cartella_musica.txt),
    la cartella Musica/Music del computer e la libreria iTunes."""
    casa = os.path.expanduser("~")
    qui = os.path.dirname(os.path.abspath(__file__))
    cand = []
    # 1) cartella scelta da te
    extra = os.environ.get("MUSICA_UGO", "")
    try:
        with open(os.path.join(qui, "cartella_musica.txt"), encoding="utf-8") as fh:
            for riga in fh:
                riga = riga.strip()
                if riga and not riga.startswith("#"):
                    cand.append(riga)
    except OSError:
        pass
    if extra:
        cand.insert(0, extra)
    # 2) cartelle standard del computer
    cand += [os.path.join(casa, "Music", "iTunes", "iTunes Media", "Music"),
             os.path.join(casa, "Musica", "iTunes", "iTunes Media", "Music"),
             os.path.join(casa, "Music"), os.path.join(casa, "Musica"),
             os.path.join(casa, "OneDrive", "Music"), os.path.join(casa, "OneDrive", "Musica")]
    viste, out = set(), []
    for c in cand:
        rc = os.path.realpath(c)
        if os.path.isdir(c) and rc not in viste:
            viste.add(rc); out.append(c)
    return out


def _semplice(t):
    return "".join(ch for ch in t.lower() if ch.isalnum() or ch == " ")


def cerca_locale(richiesta, quante=20):
    """Cerca tra la TUA musica. Con richiesta vuota restituisce tutte le canzoni, mescolate."""
    parole = [p for p in _semplice(richiesta or "").split() if p not in
              ("tutto", "tutta", "casuale", "caso", "random", "mia", "musica", "canzoni")]
    trovati, viste = [], set()
    for radice in _cartelle_musica():
        for cartella, sub, files in os.walk(radice):
            sub[:] = [d for d in sub if not d.startswith(".")]
            for nome in files:
                est = os.path.splitext(nome)[1].lower()
                if est in _SALTA or est not in ESTENSIONI:
                    continue
                vero = os.path.realpath(os.path.join(cartella, nome))
                if vero in viste:
                    continue
                viste.add(vero)
                testo = _semplice(nome + " " + os.path.basename(cartella) + " " + os.path.basename(os.path.dirname(cartella)))
                if all(p in testo for p in parole):
                    trovati.append((os.path.splitext(nome)[0], os.path.join(cartella, nome)))
            if len(viste) > 8000:
                break
    random.shuffle(trovati)
    return trovati[:max(1, min(quante, 60))]


def _musica_tema(chiavi, quante):
    """Raccoglie i TUOI brani che combaciano col tema. Se non ne trova, usa tutta la tua musica.
    Restituisce (brani, su_misura): su_misura=False vuol dire 'tutta la musica' (nessun brano del tema)."""
    trovati, visti = [], set()
    for k in chiavi:
        for t, p in cerca_locale(k, quante):
            if p not in visti:
                visti.add(p); trovati.append((t, p))
    random.shuffle(trovati)
    if trovati:
        return trovati[:quante], True
    return cerca_locale("", quante), False


VIDEO_KARAOKE = (".mp4", ".avi", ".mkv", ".mov", ".wmv", ".mpg", ".mpeg", ".webm", ".vob", ".kar", ".mid", ".midi", ".kfn")
AUDIO_KARAOKE = (".mp3", ".m4a", ".wav", ".flac", ".ogg", ".aac")
# vere basi karaoke (parole a schermo con VanBasco); NON gli mp3/mp4 che hanno gia il cantante
KARAOKE_FILE = (".kar", ".mid", ".midi", ".kfn")


def _cartelle_basi():
    """Dove Ugo cerca le TUE basi karaoke: la cartella basi_karaoke dentro Ugo,
    eventuali cartelle scritte in basi_karaoke/cartelle.txt, e la cartella 'song' o 'Karaoke' sul Desktop."""
    qui = os.path.dirname(os.path.abspath(__file__))
    casa = os.path.expanduser("~")
    cartelle = []
    try:
        with open(os.path.join(qui, "basi_karaoke", "cartelle.txt"), encoding="utf-8") as fh:
            for riga in fh:
                riga = riga.strip()
                if riga and not riga.startswith("#"):
                    cartelle.append(riga)
    except OSError:
        pass
    cartelle += [
        os.path.join(qui, "basi_karaoke"),
        os.path.join(casa, "Desktop", "song"),
        os.path.join(casa, "Desktop", "Karaoke"),
        os.path.join(casa, "OneDrive", "Desktop", "song"),
        os.path.join(casa, "OneDrive", "Desktop", "Karaoke"),
    ]
    viste, out = set(), []
    for c in cartelle:
        rc = os.path.realpath(c)
        if os.path.isdir(c) and rc not in viste:
            viste.add(rc); out.append(c)
    return out


def base_karaoke_locale(richiesta):
    parole = [p for p in _semplice(richiesta or "").split() if p]
    if not parole:
        return None
    for cartella in _cartelle_basi():
        for radice, sub, files in os.walk(cartella):
            for nome in files:
                est = os.path.splitext(nome)[1].lower()
                if est not in KARAOKE_FILE:
                    continue
                percorso = os.path.join(radice, nome)
                try:
                    if os.path.getsize(percorso) == 0:   # salta i file vuoti (0 byte)
                        continue
                except OSError:
                    continue
                testo = _semplice(nome + " " + os.path.basename(radice))
                if all(p in testo for p in parole):
                    tipo = "video" if est in VIDEO_KARAOKE else "audio"
                    return tipo, os.path.splitext(nome)[0], percorso
    return None


def elenco_basi(richiesta, massimo=25):
    """Nomi delle basi karaoke (piene) che contengono le parole cercate."""
    parole = [p for p in _semplice(richiesta or "").split() if p]
    trovati, viste = [], set()
    for cartella in _cartelle_basi():
        for radice, sub, files in os.walk(cartella):
            for nome in files:
                est = os.path.splitext(nome)[1].lower()
                if est not in KARAOKE_FILE:
                    continue
                percorso = os.path.join(radice, nome)
                try:
                    if os.path.getsize(percorso) == 0:
                        continue
                except OSError:
                    continue
                titolo = os.path.splitext(nome)[0]
                chiave = _semplice(titolo)
                if chiave in viste:
                    continue
                testo = _semplice(nome + " " + os.path.basename(radice))
                if not parole or all(p in testo for p in parole):
                    viste.add(chiave); trovati.append(titolo)
                    if len(trovati) >= massimo:
                        return trovati
    return trovati


class Lettore:
    def __init__(self):
        self.coda, self.attuale, self.volume = [], "", 0.9
        self.in_pausa = False
        self.lock = threading.Lock()
        self.salta = threading.Event()
        self.fermo = threading.Event()
        self.thread = self.proc = None

    def metti(self, brani):
        with self.lock:
            self.coda = list(brani)
        self._ferma_brano()
        self.in_pausa = False
        self.fermo.clear()
        if not self.thread or not self.thread.is_alive():
            self.thread = threading.Thread(target=self._ciclo, daemon=True)
            self.thread.start()

    def _ferma_brano(self):
        self.salta.set()
        if self.proc:
            try: self.proc.kill()
            except Exception: pass

    def avanti(self):
        if self.coda:
            self.in_pausa = False
            self._ferma_brano()
            return True
        return False

    def stop(self):
        with self.lock:
            self.coda = []
        self.fermo.set()
        self._ferma_brano()
        self.attuale = ""
        try:
            import pygame
            for n in (2, 3):
                pygame.mixer.Channel(n).stop()
        except Exception:
            pass

    def _ciclo(self):
        import pygame
        while not self.fermo.is_set():
            with self.lock:
                if not self.coda:
                    break
                titolo, percorso = self.coda.pop(0)
            try:
                self._suona(titolo, percorso, pygame)
            except Exception as e:
                print(f"[ugo] {titolo}: {e}")
        self.attuale = ""

    def _decodi_sound(self, percorso, pygame):
        """Decodifica tutta la canzone in memoria come Sound (per il mix con dissolvenza)."""
        freq, _, canali = pygame.mixer.get_init()
        dati = subprocess.run([_ffmpeg(), "-loglevel", "quiet", "-i", percorso,
                               "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-f", "s16le", "-ar", str(freq), "-ac", str(canali), "pipe:1"],
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
        if not dati:
            raise RuntimeError("niente audio")
        if len(dati) % (2 * canali):
            dati = dati[:len(dati) - len(dati) % (2 * canali)]
        return pygame.mixer.Sound(buffer=dati)

    def mix(self, brani, dissolvenza=6):
        """MIX DA DJ: le canzoni sfumano una nell'altra (crossfade)."""
        self.stop()
        self.fermo.clear()
        self.in_pausa = False
        with self.lock:
            self.coda = list(brani)
        self.thread = threading.Thread(target=self._ciclo_mix, args=(dissolvenza,), daemon=True)
        self.thread.start()

    def _ciclo_mix(self, dissolvenza):
        import pygame
        ms = int(dissolvenza * 1000)
        canali = [pygame.mixer.Channel(2), pygame.mixer.Channel(3)]
        with self.lock:
            if not self.coda:
                return
            titolo, percorso = self.coda.pop(0)
        try:
            sound = self._decodi_sound(percorso, pygame)
        except Exception as e:
            print(f"[ugo mix] {e}"); return
        i = 0
        while not self.fermo.is_set():
            ch = canali[i % 2]
            ch.set_volume(self.volume)
            ch.play(sound, fade_ms=(ms if i > 0 else 0))
            self.attuale = titolo
            dur = sound.get_length()
            prossimo = None                                   # preparo la prossima mentre questa suona
            with self.lock:
                nxt = self.coda.pop(0) if self.coda else None
            if nxt:
                try:
                    prossimo = (nxt[0], self._decodi_sound(nxt[1], pygame))
                except Exception as e:
                    print(f"[ugo mix] {e}"); prossimo = None
            inizio = time.time()
            while not self.fermo.is_set():
                if self.salta.is_set():
                    self.salta.clear(); break
                if self.in_pausa:
                    ch.pause(); time.sleep(0.2); continue
                ch.unpause(); ch.set_volume(self.volume)
                if prossimo is None:
                    if not ch.get_busy():
                        break
                elif time.time() - inizio >= max(1.0, dur - dissolvenza):
                    break
                time.sleep(0.1)
            if prossimo is not None and not self.fermo.is_set():
                ch.fadeout(ms)                                # sfuma questa; la prossima entra in fade-in
                titolo, sound = prossimo
                i += 1
                continue
            ch.fadeout(1500)
            break
        self.attuale = ""

    def _suona(self, titolo, percorso, pygame):
        self.salta.clear()
        self.attuale = titolo
        print(f"[ugo] suona: {titolo}")
        freq, _, canali = pygame.mixer.get_init()
        self.proc = subprocess.Popen(
            [_ffmpeg(), "-loglevel", "quiet", "-i", percorso, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
             "-f", "s16le", "-ar", str(freq), "-ac", str(canali), "pipe:1"],
            stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        pezzo = freq * canali
        ch = pygame.mixer.Channel(pygame.mixer.get_num_channels() - 1)
        primo = True
        while not self.salta.is_set():
            if self.in_pausa:
                ch.pause(); time.sleep(0.2); continue
            ch.unpause()
            dati = self.proc.stdout.read(pezzo)
            if not dati:
                break
            if len(dati) % (2 * canali):
                dati = dati[:len(dati) - len(dati) % (2 * canali)]
            suono = pygame.mixer.Sound(buffer=dati)
            if primo:
                ch.play(suono); primo = False
            else:
                while ch.get_queue() is not None and not self.salta.is_set():
                    ch.set_volume(self.volume); time.sleep(0.05)
                ch.queue(suono)
            ch.set_volume(self.volume)
        while ch.get_busy() and not self.salta.is_set():
            ch.set_volume(self.volume); time.sleep(0.1)
        if self.salta.is_set():
            ch.stop()
        try: self.proc.kill()
        except Exception: pass
        self.proc = None


L = Lettore()
_countdown = {"attivo": False}


def festa(tema=None):
    """Mette la TUA musica del tema scelto. Restituisce (etichetta, c_e_musica, su_misura)."""
    tema = (tema or "").lower()
    chiave = next((k for k in TEMI if k in tema or tema in k), None) or random.choice(list(TEMI))
    etichetta, chiavi, quante = TEMI[chiave]
    brani, su_misura = _musica_tema(chiavi, quante)
    if brani:
        L.metti(brani)
    return etichetta, bool(brani), su_misura


def festa_mix(tema=None, dissolvenza=6):
    """Come festa() ma le canzoni sfumano una nell'altra (mix da DJ)."""
    tema = (tema or "").lower()
    chiave = next((k for k in TEMI if k in tema or tema in k), None) or random.choice(list(TEMI))
    etichetta, chiavi, quante = TEMI[chiave]
    brani, su_misura = _musica_tema(chiavi, quante)
    if brani:
        L.mix(brani, dissolvenza)
    return etichetta, bool(brani), su_misura


def mia_musica(richiesta=None):
    brani = cerca_locale(richiesta, 25)
    if brani:
        L.metti(brani)
    return brani


def _trova_vanbasco():
    """Trova VanBasco (se installato) per aprire le basi .kar/.mid con le parole a schermo."""
    import glob
    basi = [os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
            os.environ.get("ProgramFiles", r"C:\Program Files")]
    for b in basi:
        if not b:
            continue
        for pat in (os.path.join(b, "*anBasco*", "*.exe"),
                    os.path.join(b, "*anBasco*", "*", "*.exe")):
            for p in glob.glob(pat):
                nome = os.path.basename(p).lower()
                if "unins" in nome:      # salta il disinstallatore
                    continue
                return p
    return None


def _apri_karaoke_file(percorso):
    """Apre una base .kar/.mid con VanBasco (se c'e'), altrimenti col programma predefinito del computer."""
    est = os.path.splitext(percorso)[1].lower()
    if est in (".kar", ".mid", ".midi", ".kfn"):
        exe = _trova_vanbasco()
        if exe:
            try:
                subprocess.Popen([exe, percorso])
                return True
            except Exception as e:
                print(f"[ugo] VanBasco diretto non riuscito ({e}), uso il predefinito")
    return _apri_file(percorso)


def apri_karaoke(richiesta):
    """Cerca SOLO tra le TUE basi karaoke. Restituisce (titolo, dove) o (None, None)."""
    L.stop()
    base = base_karaoke_locale(richiesta)
    if base:
        tipo, titolo, percorso = base
        if tipo == "video":
            if _apri_karaoke_file(percorso):
                return titolo, "video_locale"
        else:
            L.metti([(titolo, percorso)])
            return titolo, "audio_locale"
    return None, None


def conto_alla_rovescia(parla, quando_capodanno=True):
    now = dt.datetime.now()
    if quando_capodanno:
        target = dt.datetime(now.year, 1, 1) if now.month == 1 else dt.datetime(now.year + 1 if now.month < 12 else now.year, 1, 1)
        if now.month == 12:
            target = dt.datetime(now.year + 1, 1, 1)
    else:
        target = (now + dt.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    if (target - now).total_seconds() > 26 * 3600 or (target - now).total_seconds() < 2:
        return None, False
    threading.Thread(target=_ciclo_countdown, args=(target, parla), daemon=True).start()
    return target, True


def _ciclo_countdown(target, parla):
    _countdown["attivo"] = True
    try:
        while _countdown["attivo"]:
            mancano = (target - dt.datetime.now()).total_seconds()
            if mancano <= 0:
                break
            if mancano > 20:
                time.sleep(min(mancano - 15, 30)); continue
            L.volume = min(L.volume, 0.25)
            for n in range(int(round(mancano)), 0, -1):
                if not _countdown["attivo"]:
                    return
                if n <= 10:
                    parla(str(n))
                time.sleep(max(0, min(1.0, (target - dt.datetime.now()).total_seconds())))
            if _countdown["attivo"]:
                parla("Buon anno! 🎉")
                L.volume = 0.9
                try:                              # a mezzanotte parte la TUA musica da ballo/capodanno
                    brani, _ = _musica_tema(TEMI["capodanno"][1], 6)
                    if brani:
                        L.metti(brani)
                except Exception:
                    pass
            break
    finally:
        _countdown["attivo"] = False
