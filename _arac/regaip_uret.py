"""Regaip Kandili paketi: /kandil-mesajlari/regaip/ sayfası, 15 ayet x 2 boy görsel, OG görseli, sitemap-regaip.xml.

Kullanım: python -X utf8 -I _arac/regaip_uret.py
Yalnız verified öğeler ve Elmalılı meali (kısaltmasız). Chrome (görsel) ve ffmpeg (PNG→JPG) gerekir; Python bağımlılığı yok.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

KOK = Path(__file__).resolve().parent.parent
DOC = Path("C:/Users/lastp/Documents")
ITEMS = DOC / "ckappdesign/app/assets/content/items.json"
MEAL = DOC / "ckappdesign/app/assets/content/meal/elmalili.json"
FRAUNCES = DOC / "hal-sosyal-v2/uret/sinema/fonts/Fraunces.ttf"
AMIRI = DOC / "ckapp-wt/app/assets/fonts/AmiriQuran-Regular.ttf"

BASE = "https://kilinccan.github.io/hal/"
STORE = "https://apps.apple.com/tr/app/id6837715909"
SAYFA_URL = BASE + "kandil-mesajlari/regaip/"
CSS = (KOK / "_arac" / "stil.css").read_text(encoding="utf8")

AYETLER = ["2:152", "3:8", "4:110", "7:23", "7:151", "13:28", "14:40", "14:41",
           "20:25", "42:25", "42:28", "93:5", "94:5", "16:18", "2:115"]
SELAMLAR = ["Regaip Kandiliniz mübarek olsun", "Regaip Kandili'niz hayırlara vesile olsun",
            "Kandiliniz mübarek, duanız kabul olsun", "Regaip gecesi gönlünüze huzur getirsin",
            "Bu mübarek gece evinize rahmet getirsin", "Regaip Kandili'ni gönülden kutlarız"]
BOYLAR = {"g": (1080, 1350), "d": (1080, 1920)}

DISCLAIMER = ("HÂL bir tefsir ya da fetva kaynağı değildir; dini hüküm vermez. "
              "Amacı, günün içinde kısa bir an durup okumana eşlik etmektir.")

BASE_CSS = """*{margin:0;box-sizing:border-box}
body{background:radial-gradient(ellipse at 50% 40%,#FBF9F4 0%,#F8F6F0 55%,#F2EFE6 100%);color:#1F1B16;
font-family:'HalFraunces',Georgia,serif;font-weight:400;position:relative;overflow:hidden}
.ar{font-family:'HalAmiri';direction:rtl;text-align:center;line-height:2}
.altin{color:#7A6226;letter-spacing:.06em}
"""


def find(name, extra=()):
    for c in (os.environ.get(name.upper(), ""), shutil.which(name), *extra):
        if c and Path(c).is_file():
            return c
    sys.exit(f"{name} bulunamadı: {name.upper()} ortam değişkenine yol ver")


def doc(css, body):
    fonts = (f"@font-face{{font-family:'HalFraunces';font-weight:100 900;src:url('{FRAUNCES.as_uri()}')}}"
             f"@font-face{{font-family:'HalAmiri';src:url('{AMIRI.as_uri()}')}}")
    return f"<!doctype html><html lang='tr'><meta charset='utf-8'><style>{fonts}{BASE_CSS}{css}</style><body>{body}</body></html>"


def kare_html(item, label, meal, selam, boy):
    w, h = BOYLAR[boy]
    story = boy == "d"
    n = len(item["arabic"])
    px = (84 if n <= 60 else 72 if n <= 110 else 62) if story else (66 if n <= 60 else 58 if n <= 110 else 52)
    ml = (42 if story else 36) if len(meal) <= 110 else (38 if story else 33)
    pad_t, pad_b = (250, 330) if story else (70, 120)
    css = f"""body{{width:{w}px;height:{h}px}}
.top{{position:absolute;top:{pad_t}px;left:90px;right:90px;text-align:center;font-size:{44 if story else 40}px;line-height:1.3}}
.c{{position:absolute;left:100px;right:100px;top:{pad_t + 90}px;bottom:{pad_b + 130}px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}}
.ml{{font-size:{ml}px;line-height:1.5;margin-top:48px}}.src{{margin-top:40px;font-size:{32 if story else 28}px;line-height:1.4}}
.hal{{position:absolute;bottom:{pad_b}px;left:0;right:0;text-align:center;font-size:46px;letter-spacing:.14em}}"""
    body = (f"<div class='top altin' lang='tr'>{escape(selam)}</div>"
            f"<div class='c'><div class='ar' lang='ar' style='font-size:{px}px'>{escape(item['arabic'])}</div>"
            f"<div class='ml'>{escape(meal)}</div><div class='src altin'>{escape(label)} · Meal: Elmalılı Hamdi Yazır</div></div>"
            "<div class='hal' lang='tr'>HÂL</div>")
    return doc(css, body), w, h


def og_html():
    css = """body{width:1200px;height:630px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}
.h{font-size:74px;line-height:1.15}.k{width:80px;height:2px;background:#7A6226;margin:40px 0}
.hal{font-size:52px;letter-spacing:.14em}"""
    return doc(css, "<div class='h'>Regaip Kandili mesajları<br>resimli, ayetli</div><div class='k'></div><div class='hal' lang='tr'>HÂL</div>"), 1200, 630


def render_all(jobs, chrome, ffmpeg):
    with tempfile.TemporaryDirectory() as tmp:
        def run(k):
            (html, w, h), jpg = jobs[k]
            f, png = Path(tmp) / f"{k}.html", Path(tmp) / f"{k}.png"
            f.write_text(html, encoding="utf-8")
            r = subprocess.run([chrome, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                                f"--user-data-dir={Path(tmp) / f'p{k}'}", f"--screenshot={png}", f"--window-size={w},{h}",
                                "--virtual-time-budget=3000", f.as_uri()], capture_output=True, timeout=120)
            if r.returncode != 0 or not png.is_file():
                sys.exit(f"render başarısız: {jpg}\n{r.stderr.decode(errors='replace')[-300:]}")
            r = subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(png), "-q:v", "3", str(jpg)], capture_output=True)
            if r.returncode != 0 or jpg.stat().st_size > 400_000:
                sys.exit(f"jpg başarısız ya da >400 KB: {jpg}")

        with ThreadPoolExecutor(4) as ex:
            list(ex.map(run, range(len(jobs))))


def wa(text):
    href = "https://wa.me/?text=" + quote(text, safe="")
    return f'<a class="gonder" href="{escape(href, quote=True)}" rel="noopener">WhatsApp\'ta gönder</a>'


def sayfa(body, title, desc):
    t, d = escape(title), escape(desc, quote=True)
    img = SAYFA_URL + "og.jpg"
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="max-image-preview:large">
<meta name="apple-itunes-app" content="app-id=6837715909">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{SAYFA_URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="HÂL">
<meta property="og:locale" content="tr_TR">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{SAYFA_URL}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{img}">
<style>{CSS}</style>
</head>
<body>
<main>
<p class="marka"><a href="../../">HÂL</a></p>
{body}
<footer><a href="../../gizlilik/">Gizlilik</a> · <a href="../../destek/">Destek</a> · <a href="../../">HÂL</a></footer>
</main>
</body>
</html>
"""


def main():
    items = {i["translation_key"]: i for i in json.loads(ITEMS.read_text(encoding="utf-8")) if i["verified"]}
    meals = json.loads(MEAL.read_text(encoding="utf-8"))["texts"]
    eksik = [k for k in AYETLER if k not in items or not meals.get(k)]
    assert not eksik, f"doğrulanmış/mealli öğe değil: {eksik}"
    out = KOK / "kandil-mesajlari" / "regaip"
    out.mkdir(parents=True, exist_ok=True)
    jobs, kareler = [], []
    for n, k in enumerate(AYETLER, 1):
        i, meal, selam = items[k], meals[k], SELAMLAR[(n - 1) % len(SELAMLAR)]
        label = f"{i['surah_name']} Suresi {i['ayah']}"
        for boy in BOYLAR:
            jobs.append((kare_html(i, label, meal, selam, boy), out / f"{boy}{n}.jpg"))
        alt = f"{selam}. {label}: {meal} (Meal: Elmalılı Hamdi Yazır)"
        paylas = f"{selam}. {label}\n{SAYFA_URL}#g{n}"
        kareler.append(
            f'<figure class="kare" id="g{n}"><img src="g{n}.jpg" width="1080" height="1350" '
            f'alt="{escape(alt, quote=True)}" loading="lazy">'
            f'<div class="islem"><a class="gonder" href="g{n}.jpg" download="hal-regaip-{n}.jpg">İndir (gönderi)</a> '
            f'<a class="gonder" href="d{n}.jpg" download="hal-regaip-durum-{n}.jpg">İndir (WhatsApp durumu)</a> '
            f'{wa(paylas)}</div></figure>'
        )
    jobs.append((og_html(), out / "og.jpg"))
    title = "Regaip Kandili Mesajları (Resimli, Ayetli) 2026 | HÂL"
    desc = "Regaip Kandili 2026 için 15 resimli ayet ve dua mesajı. Gönderi ve WhatsApp durumu boyunda indir ya da WhatsApp'ta gönder. Ücretsiz."
    body = f"""<h1>Regaip Kandili Mesajları (Resimli, Ayetli) 2026</h1>
<p>Regaip, Recep ayının ilk Cuma gecesidir ve Üç Aylar'a girişin habercisi sayılır; kelime anlamı "çokça rağbet edilen"dir. 2026'da Regaip Kandili 10 Aralık Perşembe akşamına denk gelir (Diyanet takvimi). Müslümanlar bu geceyi dua ve zikirle geçirir, sevdiklerine kandil tebriği gönderir.</p>
<p><a href="../../isimli-kart/">Adına özel ayetli Regaip Kandili kartı hazırla</a></p>
<p>Aşağıdaki görsellerde bağışlanma, rahmet, dua ve yakınlık üzerine ayetler Arapçası ve Elmalılı Hamdi Yazır mealiyle yer alıyor. Her görseli gönderi ya da WhatsApp durumu boyunda indirebilir, doğrudan WhatsApp'ta paylaşabilirsin.</p>
{"".join(kareler)}
<p><a class="indir" href="{STORE}">HÂL'i App Store'dan indir</a></p>
<p class="muted">Hâline uygun ayet ve dualar, HÂL uygulamasında Arapçası, okunuşu, meali ve kaynağıyla bir arada.</p>
<p class="kaynak">Arapça: Tanzil Uthmani (tanzil.net, CC BY 3.0, değiştirilmeden). Meal: Elmalılı Hamdi Yazır, Hak Dini Kur'an Dili, Eser Neşriyat 1979. Kandil tarihi: Diyanet takvimi. {DISCLAIMER}</p>"""
    (out / "index.html").write_text(sayfa(body, title, desc), encoding="utf-8", newline="\n")
    render_all(jobs, find("chrome", ("C:/Program Files/Google/Chrome/Application/chrome.exe",
                                     "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe")), find("ffmpeg"))
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          f"<url><loc>{SAYFA_URL}</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n</urlset>\n")
    (KOK / "sitemap-regaip.xml").write_text(sm, encoding="utf-8", newline="\n")


main()
