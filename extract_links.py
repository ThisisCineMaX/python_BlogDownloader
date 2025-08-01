import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from filter import ERLAUBTE_HOSTER

def finde_alle_links(webseite):
    try:
        print(f"🔗 Lade Seite: {webseite}")
        r = requests.get(webseite, timeout=10)
        html = r.text
        soup = BeautifulSoup(html, 'html.parser')

        def erlaubt(link):
            return any(host in link for host in ERLAUBTE_HOSTER)

        links = []
        # Suche in <a>-Tags
        for tag in soup.find_all('a', href=True):
            href = urljoin(webseite, tag['href'])
            if erlaubt(href):
                links.append(href)
        # Suche in <img>-Tags
        for tag in soup.find_all('img', src=True):
            src = urljoin(webseite, tag['src'])
            if erlaubt(src):
                links.append(src)

        print(f"🔗 Extrahierte Links: {links}")
        return links
    except Exception as e:
        print(f"❌ Fehler beim Extrahieren von Links: {e}")
        return []
