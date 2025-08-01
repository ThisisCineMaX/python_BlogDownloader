import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from filter import ist_erlaubter_hoster, ist_dateiname_erwünscht
from js_renderer import download_image_from_pixhost, download_image_from_imx

def parse_pixhost_download(url, zielordner):
    pfad = download_image_from_pixhost(url, zielordner)

    # Rückgabe des lokalen Pfads, damit downloader.py erkennt, dass nichts mehr zu tun ist
    return [pfad] if pfad else []

def parse_imgbox(url):
    r = requests.get(url)
    soup = BeautifulSoup(r.text, 'html.parser')
    tag = soup.find("a", class_="image-link")
    if tag and 'href' in tag.attrs:
        link = tag['href']
        if ist_erlaubter_hoster(link) and ist_dateiname_erwünscht(link):
            return [link]
    return []

def parse_postimg(url):
    r = requests.get(url)
    soup = BeautifulSoup(r.text, 'html.parser')
    tag = soup.find("img", id="image") or soup.find("img", class_="image")
    if tag:
        link = tag.get("data-src") or tag.get("src")
        if link and ist_erlaubter_hoster(link) and ist_dateiname_erwünscht(link):
            return [urljoin(url, link)]
    return []

def parse_imagebam(url):
    r = requests.get(url)
    soup = BeautifulSoup(r.text, 'html.parser')
    tag = soup.find("img", id="main-image")
    if tag and 'src' in tag.attrs:
        link = urljoin(url, tag['src'])
        if ist_erlaubter_hoster(link) and ist_dateiname_erwünscht(link):
            return [link]
    return []

def parse_imx(url):
    r = requests.get(url)
    soup = BeautifulSoup(r.text, 'html.parser')
    tag = soup.find("img", class_="image")
    if tag:
        link = tag.get("data-src") or tag.get("src")
        if link and ist_erlaubter_hoster(link) and ist_dateiname_erwünscht(link):
            return [urljoin(url, link)]
    return []

def parse_default(url, dateiendungen):
    try:
        r = requests.get(url)
        soup = BeautifulSoup(r.text, 'html.parser')
        result = []
        for tag in soup.find_all(['img', 'video'], src=True):
            link = tag['src']
            if any(link.lower().endswith(ext) for ext in dateiendungen):
                if ist_erlaubter_hoster(link) and ist_dateiname_erwünscht(link):
                    result.append(urljoin(url, link))
        return result
    except:
        return []
    
def parse_imx(url, zielordner):
    try:
        pfad = download_image_from_imx(url, zielordner)
        return [pfad] if pfad else []
    except Exception as e:
        print(f"❌ Fehler bei IMX.to: {e}")
        return []

# Leere Parser für spätere Erweiterung
def parse_imagevenue(url): return []
def parse_pixroute(url): return []
def parse_pimpandhost(url): return []
def parse_vipr(url): return []
def parse_jpg5(url): return []
def parse_imagetwist(url): return []
def parse_imgspice(url): return []
def parse_bunkr(url): return []
def parse_acidimg(url): return []
def parse_imagezilla(url): return []
def parse_pixxxels(url): return []
def parse_turboimagehost(url): return []
