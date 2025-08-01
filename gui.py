import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import threading
from urllib.parse import urlparse

from extract_links import finde_alle_links
from dispatcher import dispatcher
from downloader import lade_dateien_herunter

# Farben & Schriftarten
BACKGROUND_COLOR = "#F9F9F9"
TEXT_COLOR = "#333333"
BUTTON_COLOR = "#2196F3"
BUTTON_TEXT_COLOR = "white"
FONT = ("Segoe UI", 10)

abbruch_flag = False
verlauf_set = set()

def ordner_auswählen():
    ordner = filedialog.askdirectory()
    if ordner:
        download_path.set(ordner)

def update_progress(current, total):
    progress["maximum"] = total
    progress["value"] = current
    root.update_idletasks()

def log(text):
    log_feld.insert(tk.END, text + "\n")
    log_feld.see(tk.END)

def abbrechen():
    global abbruch_flag
    abbruch_flag = True
    log("⛔ Abbruch durch Benutzer ausgelöst.")
    status_label.config(text="❌ Vorgang abgebrochen.")

def ist_direkter_bildlink(url, erlaubte_dateien):
    parsed = urlparse(url)
    host = parsed.netloc.lower()

    if not any(url.lower().endswith(ext) for ext in erlaubte_dateien):
        return False
    if "pixhost.to/show/" in url:
        return False
    erlaubte_keywords = ["img", "cdn", "media", "pixhost.to", "postimg.cc", "imagebam.com"]
    return any(kw in host for kw in erlaubte_keywords)

def aktualisiere_historie(link):
    if link not in verlauf_set:
        verlauf_set.add(link)
        historie_feld.insert(tk.END, link + "\n")
        historie_feld.see(tk.END)


def download_medien():
    global abbruch_flag
    abbruch_flag = False
    progress["value"] = 0
    status_label.config(text="")

    urls = [zeile.strip() for zeile in url_textfeld.get("1.0", tk.END).splitlines() if zeile.strip()]
    zielordner = download_path.get()

    if not urls:
        messagebox.showwarning("Fehler", "Bitte mindestens eine URL eingeben.")
        return
    if not zielordner:
        messagebox.showwarning("Fehler", "Bitte einen Zielordner wählen.")
        return

    status_label.config(text="⏳ Starte Analyse.")
    root.update()

    try:
        erlaubte_dateien = ['.jpg', '.png', '.gif', '.mp4', '.mp3']
        alle_medien = []
        bereits_verarbeitet = set()

        for url in urls:
            if abbruch_flag:
                return
            log(f"🌐 Verarbeite Quelle: {url}")
            erste_links = finde_alle_links(url)

            for link in erste_links:
                if abbruch_flag:
                    return
                if link in bereits_verarbeitet:
                    continue

                log(f"[Link] {link}")
                try:
                    if ist_direkter_bildlink(link, erlaubte_dateien):
                        log(f"🖼️ Direktlink erkannt – wird übernommen.")
                        alle_medien.append(link)
                        update_progress(len(alle_medien), len(erste_links))
                    else:
                        if link.lower().startswith("http"):
                            status_label.config(text=f"🔍 Analysiere: {link}")
                            root.update()
                        result = dispatcher(link, erlaubte_dateien, zielordner)
                        alle_medien.extend(result)
                        update_progress(len(alle_medien), len(erste_links))

                    bereits_verarbeitet.add(link)

                except Exception as e:
                    log(f"❌ Fehler bei {link}: {e}")

            aktualisiere_historie(url)

        if not alle_medien:
            status_label.config(text="⚠️ Keine Mediendateien gefunden.")
            return

        status_label.config(text=f"📦 {len(alle_medien)} Dateien gefunden. Download startet…")
        root.update()

        lade_dateien_herunter(
            alle_medien,
            zielordner,
            fortschritt_callback=update_progress,
            log_callback=log,
            abbrech_flag_abfrage=lambda: abbruch_flag
        )

        if not abbruch_flag:
            status_label.config(text="✅ Download abgeschlossen.")
            messagebox.showinfo("Fertig", f"{len(alle_medien)} Datei(en) wurden gespeichert.")
            url_textfeld.delete("1.0", tk.END)

    except Exception as e:
        status_label.config(text="❌ Fehler bei der Verarbeitung.")
        messagebox.showerror("Fehler", str(e))

def download_medien_threaded():
    thread = threading.Thread(target=download_medien)
    thread.start()

# === GUI-Aufbau ===
root = tk.Tk()
root.title("📥 Medien-Downloader")
root.geometry("700x520")
root.resizable(False, False)

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)
root.configure(bg=BACKGROUND_COLOR)

# === Tab 1: Download ===
tab_download = tk.Frame(notebook)
notebook.add(tab_download, text="⬇️ Download")

tk.Label(tab_download, text="🔗 Blog-/Forenlink(s) eingeben (eine pro Zeile):", bg=BACKGROUND_COLOR, fg=TEXT_COLOR, font=FONT).pack(pady=(15, 0))
url_textfeld = ScrolledText(tab_download, height=4, width=80, font=FONT)
url_textfeld.pack(pady=5)

download_path = tk.StringVar(value="Downloads")
ordner_frame = tk.Frame(tab_download, bg=BACKGROUND_COLOR)
ordner_frame.pack(pady=5)
tk.Label(ordner_frame, text="📁 Zielordner:", bg=BACKGROUND_COLOR, fg=TEXT_COLOR, font=FONT).pack(side="left")
tk.Entry(ordner_frame, textvariable=download_path, width=40, font=FONT).pack(side="left", padx=5)
tk.Button(ordner_frame, text="Ordner wählen", command=ordner_auswählen, bg=BUTTON_COLOR, fg=BUTTON_TEXT_COLOR, font=FONT).pack(side="left")

button_frame = tk.Frame(tab_download, bg=BACKGROUND_COLOR)
button_frame.pack(pady=10)
tk.Button(button_frame, text="⬇️ Download starten", command=download_medien_threaded, bg=BUTTON_COLOR, fg=BUTTON_TEXT_COLOR, font=("Segoe UI", 11, "bold"), padx=12, pady=6).pack(side="left", padx=10)
tk.Button(button_frame, text="🛑 Abbrechen", command=abbrechen, bg="red", fg="white", font=("Segoe UI", 11, "bold"), padx=12, pady=6).pack(side="left", padx=10)

progress = ttk.Progressbar(tab_download, length=600, mode='determinate')
progress.pack(pady=5)
status_label = tk.Label(tab_download, text="", bg=BACKGROUND_COLOR, fg=TEXT_COLOR, font=FONT)
status_label.pack(pady=5)

tk.Label(tab_download, text="📋 Download-Log:", bg=BACKGROUND_COLOR, fg=TEXT_COLOR, font=FONT).pack(pady=(10, 0))
log_feld = ScrolledText(tab_download, height=10, width=80, font=("Courier New", 9))
log_feld.pack(pady=5)

# === Tab 2: Verlauf ===
tab_verlauf = tk.Frame(notebook)
notebook.add(tab_verlauf, text="🕘 Verlauf")

tk.Label(tab_verlauf, text="📜 Bisher verarbeitete Links:").pack(pady=10)
historie_feld = ScrolledText(tab_verlauf, height=25, width=80, state="normal")
historie_feld.pack(pady=5)

root.mainloop()
