import os
import requests
from urllib.parse import urlparse
from filter import ist_erlaubter_hoster, ist_dateiname_erwünscht, MINDESTGROESSE_BYTES, ist_groessenpruefung_noetig

def lade_dateien_herunter(links, zielordner, fortschritt_callback=None, log_callback=None, abbrech_flag_abfrage=None):
    os.makedirs(zielordner, exist_ok=True)

    for i, link in enumerate(links):

        if abbrech_flag_abfrage and abbrech_flag_abfrage():
            if log_callback:
                log_callback("⛔ Download abgebrochen.")
            break

        # ✅ Lokale Datei: keine Prüfung nötig
        if not link.lower().startswith("http"):
            if os.path.isfile(link):
                if log_callback:
                    log_callback(f"🖼️ Lokale Datei bereits vorhanden: {os.path.basename(link)}")
                if fortschritt_callback:
                    fortschritt_callback(i + 1, len(links))
                continue
            else:
                if log_callback:
                    log_callback(f"⚠️ Lokaler Pfad ungültig: {link}")
                if fortschritt_callback:
                    fortschritt_callback(i + 1, len(links))
                continue

        # HTTP-Links prüfen
        dateiname = os.path.basename(urlparse(link).path)

        if not ist_dateiname_erwünscht(dateiname):
            if log_callback:
                log_callback(f"⛔ Unerwünschter Dateiname: {dateiname}")
            if fortschritt_callback:
                fortschritt_callback(i + 1, len(links))
            continue

        if not ist_erlaubter_hoster(link):
            if log_callback:
                log_callback(f"⛔ Nicht erlaubter Hoster: {link}")
            if fortschritt_callback:
                fortschritt_callback(i + 1, len(links))
            continue

        try:
            r = requests.get(link, stream=True, timeout=10)
            content_length = int(r.headers.get('Content-Length', 0))

            if ist_groessenpruefung_noetig(link) and content_length < MINDESTGROESSE_BYTES:
                if log_callback:
                    log_callback(f"⛔ Datei zu klein: {dateiname} ({content_length} Bytes)")
                if fortschritt_callback:
                    fortschritt_callback(i + 1, len(links))
                continue

            pfad = os.path.join(zielordner, dateiname)

            if log_callback:
                log_callback(f"⬇️ Lade: {dateiname}")

            with open(pfad, 'wb') as f:
                for chunk in r.iter_content(chunk_size=1024):
                    f.write(chunk)

            if log_callback:
                log_callback(f"✅ Gespeichert: {dateiname}")

        except Exception as e:
            if log_callback:
                log_callback(f"❌ Fehler bei {link}: {e}")

        if fortschritt_callback:
            fortschritt_callback(i + 1, len(links))

    # Fortschritt vollständig abschließen
    if fortschritt_callback:
        fortschritt_callback(len(links), len(links))
