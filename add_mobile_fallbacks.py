from pathlib import Path
import subprocess

root = Path(__file__).parent
template_path = root / 'index.template.html'
template = template_path.read_text()
map_placeholder = '<div id="route-map" class="route-map" role="img" aria-label="首尔分区路线示意，非地铁运行线路图"></div>'
if 'map-fallback' not in template:
    if map_placeholder not in template:
        raise RuntimeError('Could not find route map placeholder')
    fallback = (root / 'map-fallback.html').read_text().strip()
    template = template.replace(map_placeholder, map_placeholder[:-6] + fallback + '</div>', 1)
flight_placeholder = '<div id="flight-panels"></div>'
if 'id="flight-fallback"' not in template:
    if flight_placeholder not in template:
        raise RuntimeError('Could not find flight panel placeholder')
    fallback = (root / 'flights-fallback.html').read_text().strip()
    template = template.replace(flight_placeholder, flight_placeholder + fallback, 1)
template_path.write_text(template)

app_path = root / 'flights.js'
app = app_path.read_text()
render_end = " syncMoney($('#flight-panels'));\n}"
if "const fallback=$('#flight-fallback');" not in app:
    if render_end not in app:
        raise RuntimeError('Could not find end of flight renderer')
    app = app.replace(render_end, " syncMoney($('#flight-panels'));\n const fallback=$('#flight-fallback');if(fallback)fallback.hidden=true;\n}", 1)
app_path.write_text(app)

style_path = root / 'style.css'
style = style_path.read_text()
if '.map-fallback{' not in style:
    with (root / 'mobile-fallback.css').open() as extra:
        style_path.write_text(style + '\n' + extra.read())

subprocess.run(['python3', str(root / 'build.py')], check=True)
(root / 'publish').mkdir(exist_ok=True)
(root / 'publish' / 'index.html').write_bytes((root / '江南Style三美巡礼·欧尼们的首尔吃逛旅行～.html').read_bytes())
print('Static fallbacks built and synced to the existing public URL.')
