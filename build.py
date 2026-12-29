"""Build site/index.html from verses.txt. Fails if any verse stops spelling its station."""
import html, re, shutil, struct, pathlib
root = pathlib.Path(__file__).parent; site = root/"site"; e = html.escape
def size(n):  # JPEG dimensions
    b = (site/"img"/n).read_bytes(); i = 2
    while True:
        m, l = b[i+1], struct.unpack(">H", b[i+2:i+4])[0]
        if m in (0xC0, 0xC2): h, w = struct.unpack(">HH", b[i+5:i+9]); return w, h
        i += 2+l
S = []
for block in re.split(r"^@", (root/"verses.txt").read_text(), flags=re.M)[1:]:
    head, body = block.split("\n", 1); n, name, date, alt = head.split("|")
    stanzas = [s.split("\n") for s in body.strip().split("\n\n")]
    initials = "".join(re.search(r"[A-Za-z]", l)[0] for s in stanzas for l in s).upper()
    want = re.sub(r"[^A-Z]", "", name.upper())
    assert initials == want, f"{n} {name}: verse spells {initials}"
    S.append(dict(n=int(n), name=name, date=date, alt=alt, stanzas=stanzas))
assert [s["n"] for s in S] == list(range(1, 40))
line = lambda l: "<span>" + re.sub(r"^([^A-Za-z]*)([A-Za-z])", lambda m: f"{e(m[1],False)}<b>{m[2]}</b>", l, count=1).replace("&", "&") + "</span>"
def station(s):
    f = f"{s['n']:02d}.jpg"; w, h = size(f)
    d = f"<time>{s['date']}</time>" if s["date"] else ""
    v = "".join("<p>" + "".join(map(line, st)) + "</p>" for st in s["stanzas"])
    return f'''<section class="station" id="{s['n']}"><div class="wrap">
<div class="page"><header><span class="n">{s['n']}.</span><h2>{e(s['name'],False)}</h2>{d}</header>
<div class="rules"></div><div class="verse">{v}</div><div class="rules long"></div></div>
<a class="plate" href="img/{f}"><img src="img/{f}" width="{w}" height="{h}" loading="lazy" alt="{e(s['alt'])}"></a>
</div></section>'''
years = {}
for s in S: years.setdefault(s["date"][-4:] or "Afterwards", []).append(s)
contents = "".join(f'<section class="year"><h3>{y}</h3><ol>' + "".join(
    f'<li><a href="#{s["n"]}"><img src="img/{s["n"]:02d}-t.jpg" alt="" loading="lazy" width="240" height="336">{s["n"]}. {e(s["name"],False)}</a></li>' for s in ss) + "</ol></section>" for y, ss in years.items())
w, h = size("05.jpg")
page = f'''<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>War Effort One, by John G. Phillips</title>
<meta name="description" content="A book of illustrations and near verse by John G. Phillips: 39 watercolours and acrostic verses from his wartime years in the R.A.F.">
<meta name="robots" content="noindex">
<link rel="stylesheet" href="style.css"></head><body>
<nav class="bar"><div class="wrap"><a href="#top">Cover</a><a href="#stations">Stations</a><button type="button" data-reveal aria-pressed="false">Show acrostics</button></div></nav>
<main id="top">
<div class="wrap cover"><div></div><div class="rules"></div>
<h1><img src="img/title.png" width="1336" height="192" alt="War Effort One"></h1>
<div class="front"><img src="img/05.jpg" width="{w}" height="{h}" alt="{e(S[4]['alt'])}">
<div><img class="byline" src="img/byline.png" width="1096" height="410" alt="A book of illustrations and near verse. John G. Phillips.">
<p>These lines as yet undedicated<br>To some small boy, who may enquire in accents sweetly medicated,<br>"What did you do in the World War, Daddy?".<br>Here is my tale - skim through the pages, laddie.</p>
<p><a href="#1">Start at Edinburgh, 1940</a></p></div></div>
<div class="rules long"></div></div>
<div class="wrap slips">
<div class="slip"><p>The dedication up above might once have done:<br><span class="in">It certainly no longer can.</span><br>And so, I dedicate the book anew,<br><span class="in">With all my love -</span></p><p style="text-align:right;margin:0">to Ann.</p></div>
<div class="slip plain"><p>The first letter of each line spells out the name of the station!</p><button type="button" data-reveal aria-pressed="false">Show acrostics</button></div>
</div>
<section class="wrap" id="stations"><h2>Stations</h2>{contents}</section>
{"".join(map(station, S))}
</main>
<footer><div class="wrap"><p>Paintings and verse by John G. Phillips. The verses are transcribed from his typescript with his spelling kept. Dates are those painted on the pictures; where one is only partly legible, just the month is given. A word in [square brackets] is lost in the binding and has been guessed.</p><p><a href="#top">Back to the cover</a></p></div></footer>
<script>
const buttons=document.querySelectorAll('[data-reveal]');
buttons.forEach(b=>b.onclick=()=>{{const on=document.body.classList.toggle('reveal');
 buttons.forEach(x=>{{x.setAttribute('aria-pressed',on);x.textContent=on?'Hide acrostics':'Show acrostics'}})}});
// left / right arrow keys turn the page
addEventListener('keydown',ev=>{{if(ev.altKey||ev.ctrlKey||ev.metaKey||!/^Arrow(Left|Right)$/.test(ev.key))return;
 const all=[...document.querySelectorAll('.station')],y=70;
 const go=ev.key==='ArrowRight'?all.find(s=>s.getBoundingClientRect().top>y):all.reverse().find(s=>s.getBoundingClientRect().top<y-40);
 if(go){{ev.preventDefault();go.scrollIntoView()}}}});
</script></body></html>'''
(site/"index.html").write_text(page); shutil.copy(root/"style.css", site/"style.css")
print("ok:", len(S), "stations, every acrostic checks out")
