# filter.py

from urllib.parse import urlparse

# Erlaubte Hoster
ERLAUBTE_HOSTER = [
    "pixhost.to",
    "img1.pixhost.to",
    "imgbox.com",
    "postimg.cc",
    "imagebam.com",
    "imx.to",
    "vipr.im",
    "bunkr.cr",
    "acidimg.cc",
    "imagezilla",
    "turboimagehost.com",
    "pixroute.to",
    "pimpandhost.com",
    "pixxxels.cc",
    "jpg5.su"
]

# Unerwünschte Dateinamen-Stichwörter
UNERWÜNSCHTE_STICHWORTE = [
    "avatar", "icon", "smiley", "online", "offline", "user",
    "logo", "banner", "button", "ad"
]

# Mindestgröße für Dateidownload (30 KB)
MINDESTGROESSE_BYTES = 30000

# Hoster, bei denen wir keine Größenprüfung machen
HOSTER_OHNE_GROESSENPRUEFUNG = []

def ist_erlaubter_hoster(url):
    host = urlparse(url).netloc
    return any(h in host for h in ERLAUBTE_HOSTER) and not ist_thumbnail(url)

def ist_dateiname_erwünscht(dateiname):
    return not any(wort in dateiname.lower() for wort in UNERWÜNSCHTE_STICHWORTE)

def ist_groessenpruefung_noetig(url):
    host = urlparse(url).netloc
    return not any(skip in host for skip in HOSTER_OHNE_GROESSENPRUEFUNG)

def ist_thumbnail(url):
    """Prüft, ob ein Link zu einem typischen Thumbnail-Bild gehört."""
    thumbnail_keywords = [
        "thumb", "thumbnail", "preview", "small", "_s.", "_t.", "tmb", "icon", "tn_", "mini"
    ]
    return any(k in url.lower() for k in thumbnail_keywords)