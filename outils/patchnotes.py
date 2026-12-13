"""Récupère les mises à jour officielles de ROB RUN (annonces Steam du studio) dans data/patchnotes.json.

Le compte X du jeu reprend ces mêmes annonces ; Steam les donne gratuitement et sans clé.
Les traductions françaises sont dans data/patchnotes-fr.json (clé : gid de l'annonce) ;
une annonce sans traduction s'affiche en anglais.

Lancer : python outils/patchnotes.py   (puis python outils/build.py)
"""
import html
import json
import re
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
APPID = 4262460
URL = f"https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid={APPID}&count=100&feeds=steam_community_announcements"
GARDER = re.compile(r"update|hotfix|patch|changes|anti-cheat|fix", re.I)
ECARTER = re.compile(r"playtest|awards|challenge|wanted|out now|is out", re.I)


def bbcode(texte):
    """Annonce Steam (BBCode) vers un HTML simple."""
    t = texte.replace("​", "")
    t = re.sub(r"\[img[^\]]*\].*?\[/img\]|\[img[^\]]*\]", "", t, flags=re.S)
    t = html.escape(t, quote=False)
    t = re.sub(r"\[url=&quot;?([^\]&]+)&quot;?\](.*?)\[/url\]|\[url=([^\]]+)\](.*?)\[/url\]",
               lambda m: f'<a class="link" href="{m.group(1) or m.group(3)}">{m.group(2) or m.group(4)}</a>', t, flags=re.S)
    for a, b in (("[list]", "<ul>"), ("[/list]", "</ul>"), ("[*]", "<li>"), ("[/*]", "</li>"),
                 ("[p]", "<p>"), ("[/p]", "</p>"), ("[b]", "<strong>"), ("[/b]", "</strong>"),
                 ("[i]", ""), ("[/i]", ""), ("[u]", ""), ("[/u]", "")):
        t = t.replace(a, b)
    t = re.sub(r"\[h\d\](.*?)\[/h\d\]", r"<h3>\1</h3>", t, flags=re.S)
    t = re.sub(r"\[/?[a-z]+[^\]]*\]", "", t)
    t = re.sub(r"<li>\s*<p>(.*?)</p>\s*</li>", r"<li>\1</li>", t, flags=re.S)
    t = re.sub(r"<p>\s*<strong>([^<]*)</strong>\s*</p>", r"<h3>\1</h3>", t)
    t = re.sub(r"<h3>\s*<strong>(.*?)</strong>\s*</h3>", r"<h3>\1</h3>", t)
    t = re.sub(r"<p>\s*</p>", "", t)
    return re.sub(r"\s*\n\s*", " ", t).strip()


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "robrun-exe-site"})
    with urllib.request.urlopen(req, timeout=30) as r:
        items = json.load(r)["appnews"]["newsitems"]
    notes = [
        {"gid": n["gid"], "date": n["date"], "titre": n["title"], "url": n["url"], "html": bbcode(n["contents"])}
        for n in items
        if GARDER.search(n["title"]) and not ECARTER.search(n["title"])
    ]
    notes.sort(key=lambda n: n["date"], reverse=True)
    sortie = RACINE / "data/patchnotes.json"
    avant = sortie.read_text(encoding="utf-8") if sortie.exists() else ""
    texte = json.dumps(notes, ensure_ascii=False, indent=1)
    if texte != avant:
        sortie.write_text(texte, encoding="utf-8")
    print(f"{len(notes)} mises à jour, {'changées' if texte != avant else 'rien de neuf'}")


if __name__ == "__main__":
    main()
