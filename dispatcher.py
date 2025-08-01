from urllib.parse import urlparse
from filter import ist_erlaubter_hoster
from hoster_parser import (
    parse_pixhost_download,
    parse_imgbox,
    parse_postimg,
    parse_imagebam,
    parse_imx,
    parse_default  # ✅ jetzt aktiviert
)

def dispatcher(url, erlaubte_dateiendungen, zielordner):
    """
    Bestimmt anhand des Hostnamens, welcher Hoster-Parser verwendet wird.
    Gibt eine Liste von Bildpfaden oder Bild-URLs zurück.
    """

    host = urlparse(url).netloc.lower()

    # Pixhost
    if "pixhost.to" in host:
        ergebnisse = parse_pixhost_download(url, zielordner)
        return ergebnisse if ergebnisse else []

    # Imgbox
    elif "imgbox.com" in host:
        ergebnisse = parse_imgbox(url, zielordner)
        return ergebnisse if ergebnisse else []

    # Postimg
    elif "postimg." in host:
        ergebnisse = parse_postimg(url, zielordner)
        return ergebnisse if ergebnisse else []

    # Imagebam
    elif "imagebam.com" in host:
        ergebnisse = parse_imagebam(url, zielordner)
        return ergebnisse if ergebnisse else []

    # imx.to
    elif "imx.to" in host:
        ergebnisse = parse_imx(url, zielordner)
        return ergebnisse if ergebnisse else []
    
    # ✅ Fallback: kein passender Parser gefunden → default versuchen
    ergebnisse = parse_default(url, erlaubte_dateiendungen)
    return ergebnisse if ergebnisse else []
