import base64, re, json
from pathlib import Path

ROOT=Path(__file__).parent
template=(ROOT/'index.template.html').read_text()
css=(ROOT/'style.css').read_text()
data=(ROOT/'trip-data.js').read_text()
app=(ROOT/'currency.js').read_text()+'\n'+(ROOT/'restaurants.js').read_text()+'\n'+(ROOT/'flights.js').read_text()+'\n'+(ROOT/'crew-budget.js').read_text()+'\n'+(ROOT/'app.js').read_text()
gallery='<div class="photo-strip">'+''.join('<figure><img src="@@IMG:'+n+'@@" alt="'+a+'" width="570" height="420" loading="lazy"><figcaption>'+a+'</figcaption></figure>' for n,a in [('bukchon','D4 · 北村韩屋的屋檐'),('hongdae','D3 · 弘大夜色与商店'),('seongsu','D2 · 圣水街区的咖啡空间')])+'</div>'
template=template.replace('<div id="food-grid"',gallery+'<div id="food-grid"')
doc=template.replace('/* STYLES */',css).replace('/* DATA */',data).replace('/* APP */',app)
if (ROOT/'assets/library-hero.jpg').exists():
    doc=doc.replace('@@IMG:library@@" alt="首尔 COEX','@@IMG:library-hero@@" alt="首尔 COEX')
used=[]
def image(m):
    name=m.group(1)
    photo=ROOT/'assets'/(name+'.jpg')
    if not photo.exists():raise FileNotFoundError(photo)
    used.append(name)
    return 'data:image/jpeg;base64,'+base64.b64encode(photo.read_bytes()).decode()
doc=re.sub(r'@@IMG:([a-z-]+)@@',image,doc)
assert '/* STYLES */' not in doc and '@@IMG:' not in doc
out=ROOT/'江南Style三美巡礼·欧尼们的首尔吃逛旅行～.html'
out.write_text(doc)
(ROOT/'首尔跨年5天4晚自由行.html').write_text(doc)
print(json.dumps({'output':str(out.resolve()),'bytes':out.stat().st_size,'embedded_images':sorted(set(used))},ensure_ascii=False))
