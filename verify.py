from pathlib import Path
import json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).parent;OUT=ROOT/'qa';OUT.mkdir(exist_ok=True)
TITLE='江南Style三美巡礼·欧尼们的首尔吃逛旅行～'
report={'tests':[]}
def record(name,value):
 report['tests'].append({'name':name,'result':value});print(name,value,flush=True)
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
 page=browser.new_page(viewport={'width':1440,'height':1000});errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((ROOT/(TITLE+'.html')).resolve().as_uri())
 assert page.title()==TITLE
 assert page.locator('#people').input_value()=='3'
 assert page.locator('#total-cost').inner_text().startswith('¥6,248')
 page.screenshot(path=str(OUT/'desktop-top.png'))
 for who in ['pb','pc','pa']:
  page.locator('[data-flight-person='+who+']').click()
  assert page.locator('#flight-'+who).is_visible()
  assert page.locator('.person-flight:visible').count()==1
 assert '09:00' in page.locator('#flight-pb').inner_text()
 assert '12:25' in page.locator('#flight-pb').inner_text()
 assert '13:35' in page.locator('#flight-pb').inner_text()
 assert '14:55' in page.locator('#flight-pb').inner_text()
 assert '¥2,935' in page.locator('#flight-pb').inner_text()
 assert '青岛' in page.locator('#flight-pc').inner_text()
 assert '机票金额待补充' in page.locator('#flight-pc').inner_text()
 record('flights','three people, all supplied legs, distinct prices, unknown details explicit')
 page.locator('#base').screenshot(path=str(OUT/'desktop-flights.png'))
 for n in range(1,6):
  page.locator('#day-nav [data-day="'+str(n)+'"]').click()
  assert page.locator('#day-'+str(n)).is_visible()
 assert '圣水' in page.locator('#day-2 .route-strip').inner_text()
 assert 'COEX' in page.locator('#day-2 .route-strip').inner_text()
 assert '景福宫' in page.locator('#day-4 .route-strip').inner_text()
 assert '1/2 周六' in page.locator('#day-4').inner_text()
 assert '酒店换房' in page.locator('#day-3 .route-strip').inner_text()
 assert '同行者B12:25' in page.locator('#day-3 .day-intro').inner_text()
 assert '08:00' in page.locator('#day-5').inner_text()
 assert 'CA140' in page.locator('#day-5').inner_text()
 assert '广藏市场' in page.locator('#day-5 .route-strip').inner_text()
 assert '08:30' in page.locator('#day-5').inner_text()
 assert page.locator('#route-map a[aria-label=在Naver查看广藏市场]').get_attribute('data-active')=='true'
 record('itinerary','D2/D4 swapped; D3 arrival and hotel change retained; three return routes')
 for mode in ['bus','taxi','rail']:
  page.locator('[data-airport='+mode+']').click()
  assert page.locator('#airport-content .fare-cny').count()==1
 record('airport','three transport plans and two separate-arrival callouts')
 page.select_option('#traveler','pb')
 assert page.locator('#total-cost').inner_text().startswith('¥4,981')
 assert '¥2,935' in page.locator('#cost-breakdown').inner_text()
 page.fill('#exchange','250')
 assert page.locator('#total-cost').inner_text().startswith('¥4,814')
 assert '₩1,395,575' in page.locator('.room-total').inner_text()
 page.fill('#exchange','200')
 page.select_option('#traveler','pc')
 assert page.locator('#airport-mode-budget').input_value()=='131000'
 assert page.locator('#total-cost').inner_text().startswith('¥4,205')
 assert '暂不含机票' in page.locator('#budget-total-label').inner_text()
 page.fill('#unknown-flight','2500')
 assert page.locator('#total-cost').inner_text().startswith('¥6,705')
 page.fill('#unknown-flight','')
 page.select_option('#traveler','pa');page.select_option('#hotel-split','equal')
 assert page.locator('#total-cost').inner_text().startswith('¥5,924')
 page.select_option('#people','4')
 assert page.locator('#total-cost').inner_text().startswith('¥5,459')
 page.select_option('#people','3');page.select_option('#hotel-split','stay')
 page.check('#hanbok');page.check('#tower-ticket');page.check('#cablecar')
 assert page.locator('#total-cost').inner_text().startswith('¥6,603')
 page.uncheck('#hanbok');page.uncheck('#tower-ticket');page.uncheck('#cablecar')
 page.fill('#exchange','0');assert page.locator('#exchange').get_attribute('aria-invalid')=='true'
 page.fill('#exchange','200');page.check('#check-0');page.reload();assert page.locator('#check-0').is_checked()
 page.uncheck('#check-0')
 assert page.locator('.money .money').count()==0
 audit=page.evaluate(r'''()=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),bad=[];while(w.nextNode()){const n=w.currentNode;if(!n.parentElement.closest('script,style,option,.money,[data-money-skip]')&&/[₩¥]\s*\d/.test(n.textContent))bad.push(n.textContent)}return bad}''')
 assert not audit,audit
 record('budget','individual airfare, shorter stay, both hotel split choices, missing fare, taxi, exchange and options')
 record('currency',{'converted':page.locator('.money').count(),'unconverted':audit})
 assert page.locator('.restaurant-card').count()==5
 assert page.locator('.source-card').count()==23
 images=page.evaluate('''async()=>{for(const i of document.images){i.loading='eager';await i.decode()}return [...document.images].every(i=>i.naturalWidth>0)}''')
 assert images
 page.locator('#budget').screenshot(path=str(OUT/'desktop-budget.png'))
 page.locator('#day-nav [data-day="4"]').click()
 page.locator('.route-overview').screenshot(path=str(OUT/'desktop-map.png'))
 for width in [320,390,768,1440]:
  page.set_viewport_size({'width':width,'height':844 if width<500 else 1000})
  assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'),width
  if width==390:
   page.evaluate('scrollTo(0,0)');page.screenshot(path=str(OUT/'mobile-top.png'))
   page.locator('#base').screenshot(path=str(OUT/'mobile-flights.png'))
   page.locator('#budget').screenshot(path=str(OUT/'mobile-budget.png'))
 record('layout','all images, 320/390/768/1440 widths, no overflow')
 page.emulate_media(media='print')
 assert page.locator('.person-flight:visible').count()==3
 assert page.locator('.day-panel:visible').count()==5
 page.emulate_media(media='screen')
 record('print','all people and all five days included')
 assert not errors,errors;record('javascript-errors',errors)
 page.evaluate('localStorage.clear()');page.reload()
 browser.close()
(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
