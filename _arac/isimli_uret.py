"""İsme özel kart sayfası: /isimli-kart/index.html ve sitemap-isimli.xml.

Kullanım: python -X utf8 -I _arac/isimli_uret.py
Yalnız verified öğeler ve Elmalılı meali (kısaltmasız). Ayetler regaip ve cuma sayfalarındakilerle aynıdır.
Kart tarayıcıda canvas ile çizilir; sunucuya hiçbir şey gitmez.
"""
import json
from datetime import date
from html import escape
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
DOC = Path("C:/Users/lastp/Documents")
ITEMS = DOC / "ckappdesign/app/assets/content/items.json"
MEAL = DOC / "ckappdesign/app/assets/content/meal/elmalili.json"

BASE = "https://kilinccan.github.io/hal/"
SAYFA_URL = BASE + "isimli-kart/"
STORE = "https://apps.apple.com/tr/app/id6837715909?pt=129843112&ct=isimli-kart"
CSS = (KOK / "_arac" / "stil.css").read_text(encoding="utf8")

REGAIP = ["2:152", "3:8", "4:110", "7:23", "7:151", "13:28", "14:40", "14:41",
          "20:25", "42:25", "42:28", "93:5", "94:5", "16:18", "2:115"]
CUMA = ["13:28", "2:153", "3:139", "10:62", "33:3", "14:41", "17:24", "1:6"]

EK_CSS = """
  h1 { margin-bottom: .4em; }
  form { margin: 1.2em 0; }
  fieldset { border: 0; padding: 0; margin: 0 0 1em; }
  legend, label.alan { font-weight: 600; display: block; padding: 0; margin: 0 0 .4em; }
  .secenek { display: inline-flex; align-items: center; min-height: 44px; margin: 0 16px 0 0; gap: 8px; }
  .secenek input { width: 22px; height: 22px; accent-color: var(--accent); }
  input[type=text] { font: inherit; width: 100%; box-sizing: border-box; min-height: 44px; padding: 8px 12px;
    border: 1px solid var(--line); border-radius: 12px; background: var(--bg); color: var(--fg); }
  button, .btn { font: inherit; font-weight: 600; min-height: 44px; padding: 10px 20px; border-radius: 14px; border: 1px solid var(--accent);
    background: transparent; color: var(--accent); cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; }
  button.birincil { background: var(--accent); color: var(--on-accent); }
  button:focus-visible, input:focus-visible, a:focus-visible { outline: 3px solid var(--fg); outline-offset: 3px; }
  .satir { display: flex; flex-wrap: wrap; gap: 10px; margin: 1em 0; }
  .onizleme { display: flex; flex-wrap: wrap; gap: 20px; margin: 1em 0; }
  .onizleme figure { margin: 0; flex: 1 1 220px; max-width: 320px; }
  .onizleme canvas { width: 100%; height: auto; display: block; border-radius: 12px; border: 1px solid var(--line); }
  .onizleme figcaption { font-size: .9rem; color: var(--muted); margin-top: .3em; }
  .durum { min-height: 1.6em; color: var(--muted); }
  [hidden] { display: none !important; }
"""

JS = r"""
(function () {
  var D = JSON.parse(document.getElementById('veri').textContent);
  var SEL = { regaip: 'Regaip Kandilin mübarek olsun', cuma: 'Hayırlı cumalar' };
  var form = document.getElementById('form');
  var isim = document.getElementById('isim');
  var durum = document.getElementById('durum');
  var sonuc = document.getElementById('sonuc');
  var cD = document.getElementById('cDurum'), cG = document.getElementById('cGonderi');
  var bPaylas = document.getElementById('paylas'), bWa = document.getElementById('wa');
  var bIndD = document.getElementById('indirDurum'), bIndG = document.getElementById('indirGonderi');
  var idx = { regaip: 0, cuma: 0 };
  var dosyalar = [];
  var gelen = 0;

  function tur() { return form.elements.tur.value; }

  function duzelt(s) {
    return s.replace(/\s+/g, ' ').trim().split(' ').map(function (w) {
      return w.charAt(0).toLocaleUpperCase('tr') + w.slice(1).toLocaleLowerCase('tr');
    }).join(' ');
  }

  function sar(ctx, text, maxW) {
    var words = text.split(' '), lines = [], cur = '';
    words.forEach(function (w) {
      var t = cur ? cur + ' ' + w : w;
      if (cur && ctx.measureText(t).width > maxW) { lines.push(cur); cur = w; } else { cur = t; }
    });
    if (cur) lines.push(cur);
    return lines;
  }

  function blok(ctx, text, font, lh, maxW, dir) {
    ctx.font = font; ctx.direction = dir;
    var lines = sar(ctx, text, maxW);
    return { lines: lines, font: font, lh: lh, h: lines.length * lh, dir: dir };
  }

  function ciz(c, story, ad, sel, v) {
    var w = 1080, h = story ? 1920 : 1350, ctx = c.getContext('2d');
    c.width = w; c.height = h;
    var g = ctx.createRadialGradient(w / 2, h * .4, 0, w / 2, h * .4, h * .75);
    g.addColorStop(0, '#FBF9F4'); g.addColorStop(.55, '#F8F6F0'); g.addColorStop(1, '#F2EFE6');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
    var maxW = w - 160, altin = '#7A6226', koyu = '#1F1B16';
    var padT = story ? 230 : 90, padB = story ? 250 : 80;
    var src = v.etiket + ' · Meal: Elmalılı Hamdi Yazır';
    var adlar = story ? [110, 96, 84, 72] : [96, 84, 72, 64];
    var seviye = story
      ? [[64, 46, 0], [56, 42, 1], [52, 38, 2], [46, 34, 3]]
      : [[60, 42, 0], [54, 38, 1], [48, 34, 2], [44, 31, 3]];
    var ags = story ? 56 : 52;
    var imza = story ? 44 : 40, alt = story ? 32 : 28;
    var availTop = padT, availBot = h - padB - imza - alt - 30;
    var B = null;
    for (var i = 0; i < seviye.length; i++) {
      var s = seviye[i], ap = adlar[s[2]];
      var nm = blok(ctx, ad + ',', '600 ' + ap + 'px HalFraunces', ap * 1.2, maxW, 'ltr');
      while (nm.lines.length > 2 && ap > 56) {
        ap -= 8; nm = blok(ctx, ad + ',', '600 ' + ap + 'px HalFraunces', ap * 1.2, maxW, 'ltr');
      }
      var gr = blok(ctx, sel, '400 ' + ags + 'px HalFraunces', ags * 1.3, maxW, 'ltr');
      var ar = blok(ctx, v.ar, s[0] + 'px HalAmiri', s[0] * 1.9, maxW, 'rtl');
      var ml = blok(ctx, v.meal, '400 ' + s[1] + 'px HalFraunces', s[1] * 1.45, maxW, 'ltr');
      var sr = blok(ctx, src, '400 30px HalFraunces', 42, maxW, 'ltr');
      var gap1 = 14, gap2 = story ? 90 : 56, gap3 = 36, gap4 = 32;
      var tot = nm.h + gap1 + gr.h + gap2 + ar.h + gap3 + ml.h + gap4 + sr.h;
      B = { nm: nm, gr: gr, ar: ar, ml: ml, sr: sr, g: [gap1, gap2, gap3, gap4], tot: tot };
      if (tot <= availBot - availTop) break;
    }
    var y = availTop + Math.max(0, (availBot - availTop - B.tot) / 2);
    function ciz1(b, renk) {
      ctx.font = b.font; ctx.direction = b.dir; ctx.fillStyle = renk;
      b.lines.forEach(function (l, k) { ctx.fillText(l, w / 2, y + k * b.lh + b.lh * .74); });
      y += b.h;
    }
    ciz1(B.nm, koyu); y += B.g[0]; ciz1(B.gr, altin); y += B.g[1];
    ciz1(B.ar, koyu); y += B.g[2]; ciz1(B.ml, koyu); y += B.g[3]; ciz1(B.sr, altin);
    ctx.direction = 'ltr'; ctx.fillStyle = altin;
    var yb = h - padB - alt - 12;
    ctx.font = '600 ' + imza + 'px HalFraunces'; ctx.fillText('HÂL', w / 2, yb);
    ctx.font = '400 ' + alt + 'px HalFraunces'; ctx.fillText('Hâline uygun bir ayet, her gün', w / 2, yb + alt + 14);
  }

  function blobAl(c) {
    return new Promise(function (res, rej) {
      c.toBlob(function (b) { b ? res(b) : rej(new Error('png')); }, 'image/png');
    });
  }

  async function uret() {
    var ad = duzelt(isim.value);
    if (!ad) { durum.textContent = 'Önce bir isim yaz.'; isim.focus(); return; }
    var t = tur(), v = D[t][idx[t] % D[t].length];
    var sel = SEL[t], selam = ad + ', ' + sel.charAt(0).toLocaleLowerCase('tr') + sel.slice(1);
    var no = ++gelen;
    durum.textContent = 'Kart hazırlanıyor…';
    try {
      await Promise.all([
        document.fonts.load('400 40px HalFraunces', 'ÂâÎîÛûİıŞşĞğÇçÖöÜü' + selam + v.meal),
        document.fonts.load('600 40px HalFraunces', ad),
        document.fonts.load('40px HalAmiri', v.ar)
      ]);
      if (no !== gelen) return;
      ciz(cD, true, ad, sel, v); ciz(cG, false, ad, sel, v);
      cD.setAttribute('aria-label', 'WhatsApp durumu kartı: ' + selam + '. ' + v.etiket + ': ' + v.meal);
      cG.setAttribute('aria-label', 'Gönderi kartı: ' + selam + '. ' + v.etiket + ': ' + v.meal);
      var b = await Promise.all([blobAl(cD), blobAl(cG)]);
      if (no !== gelen) return;
      dosyalar = [new File([b[0]], 'hal-isimli-durum.png', { type: 'image/png' }),
                  new File([b[1]], 'hal-isimli-gonderi.png', { type: 'image/png' })];
      [bIndD, bIndG].forEach(function (a, i) { if (a.href.startsWith('blob:')) URL.revokeObjectURL(a.href); a.href = URL.createObjectURL(b[i]); });
      bWa.href = 'https://wa.me/?text=' + encodeURIComponent(selam + '. ' + v.etiket + '\n' + D.url);
      sonuc.hidden = false;
      bPaylas.hidden = !(navigator.canShare && navigator.canShare({ files: dosyalar }));
      durum.textContent = 'Kartın hazır.';
    } catch (e) {
      durum.textContent = 'Kart üretilemedi. Sayfayı yenileyip tekrar dene.';
    }
  }

  form.addEventListener('submit', function (e) { e.preventDefault(); uret(); });
  form.elements.tur.forEach(function (r) {
    r.addEventListener('change', function () { if (!sonuc.hidden) uret(); });
  });
  document.getElementById('baska').addEventListener('click', function () {
    idx[tur()]++; uret();
  });
  bPaylas.addEventListener('click', function () {
    navigator.share({ files: dosyalar }).catch(function (e) {
      if (e.name !== 'AbortError') durum.textContent = 'Paylaşım açılamadı; İndir düğmelerini kullan.';
    });
  });
})();
"""


def main():
    items = {i["translation_key"]: i for i in json.loads(ITEMS.read_text(encoding="utf-8")) if i["verified"]}
    meals = json.loads(MEAL.read_text(encoding="utf-8"))["texts"]
    veri = {}
    for ad, anahtarlar in (("regaip", REGAIP), ("cuma", CUMA)):
        eksik = [k for k in anahtarlar if k not in items or not meals.get(k)]
        assert not eksik, f"doğrulanmış/mealli öğe değil: {eksik}"
        veri[ad] = [{"etiket": f"{items[k]['surah_name']} Suresi {items[k]['ayah']}",
                     "ar": items[k]["arabic"], "meal": meals[k]} for k in anahtarlar]
    veri["url"] = SAYFA_URL
    data = json.dumps(veri, ensure_ascii=False).replace("<", "\\u003c")

    title = "İsme özel ayetli kart: Regaip Kandili ve Cuma | HÂL"
    desc = "Adını yaz, Regaip Kandili ya da Cuma için ayetli kartını hazırla. WhatsApp durumu ve gönderi boyutu, tarayıcında üretilir."
    html = f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="max-image-preview:large">
<meta name="apple-itunes-app" content="app-id=6837715909">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc, quote=True)}">
<link rel="canonical" href="{SAYFA_URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="HÂL">
<meta property="og:locale" content="tr_TR">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc, quote=True)}">
<meta property="og:url" content="{SAYFA_URL}">
<style>
@font-face{{font-family:'HalFraunces';font-weight:100 900;src:url('../_arac/fonts/Fraunces.ttf')}}
@font-face{{font-family:'HalAmiri';src:url('../_arac/fonts/AmiriQuran-Regular.ttf')}}
{CSS}{EK_CSS}</style>
</head>
<body>
<main>
<p class="marka"><a href="../">HÂL</a></p>
<h1>İsme özel ayetli kart</h1>
<p>Adını yaz, kartını seç; ayetli kartın saniyeler içinde hazır olsun. İsmin tarayıcında kalır; biz hiçbir yere göndermeyiz. Yalnız sen paylaşırsan kartla birlikte gider.</p>
<form id="form" autocomplete="off">
<fieldset><legend>Hangi kart?</legend>
<label class="secenek"><input type="radio" name="tur" value="regaip" checked> Regaip Kandili</label>
<label class="secenek"><input type="radio" name="tur" value="cuma"> Cuma</label></fieldset>
<label class="alan" for="isim">İsim (en fazla 24 harf)</label>
<input type="text" id="isim" maxlength="24" lang="tr" autocapitalize="words" enterkeyhint="done">
<div class="satir"><button type="submit" class="birincil">Kartı hazırla</button></div>
<p id="durum" class="durum" role="status" aria-live="polite"></p>
</form>
<div id="sonuc" hidden>
<div class="onizleme">
<figure><canvas id="cDurum" role="img" aria-label="WhatsApp durumu kartı"></canvas><figcaption>WhatsApp durumu (1080×1920)</figcaption></figure>
<figure><canvas id="cGonderi" role="img" aria-label="Gönderi kartı"></canvas><figcaption>Gönderi (1080×1350)</figcaption></figure>
</div>
<div class="satir">
<button type="button" id="paylas" class="birincil" hidden>Paylaş</button>
<a class="btn" id="indirDurum" href="#" download="hal-isimli-durum.png">İndir (durum)</a>
<a class="btn" id="indirGonderi" href="#" download="hal-isimli-gonderi.png">İndir (gönderi)</a>
<a class="btn" id="wa" href="#" rel="noopener">WhatsApp'ta gönder</a>
<button type="button" id="baska">Başka ayet</button>
</div>
<p class="muted">WhatsApp bağlantısı yalnız yazıyı gönderir; kartı eklemek için önce İndir'i kullan.</p>
</div>
<p><a class="indir" href="{escape(STORE, quote=True)}">HÂL'i App Store'dan indir</a></p>
<p class="muted">Meal: Elmalılı Hamdi Yazır. HÂL bir tefsir ya da fetva kaynağı değildir; dini hüküm vermez.</p>
<footer><a href="../gizlilik/">Gizlilik</a> · <a href="../destek/">Destek</a> · <a href="../">HÂL</a></footer>
</main>
<script type="application/json" id="veri">{data}</script>
<script>{JS}</script>
</body>
</html>
"""
    (KOK / "isimli-kart").mkdir(exist_ok=True)
    (KOK / "isimli-kart" / "index.html").write_text(html, encoding="utf-8", newline="\n")
    (KOK / "sitemap-isimli.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'<url><loc>{SAYFA_URL}</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n</urlset>\n',
        encoding="utf-8", newline="\n")


main()
