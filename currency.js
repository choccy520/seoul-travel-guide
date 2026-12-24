// Keep quoted prices in their original currency; update only the planning equivalent.
const MONEY_PATTERN=/(₩|¥)\s*(\d[\d,]*(?:\.\d+)?)(?:\s*[–—~～-]\s*(\d[\d,]*(?:\.\d+)?))?/g;
function planningRate(){
 const n=Number(document.querySelector('#exchange')?.value);
 return Number.isFinite(n)&&n>=100&&n<=400?n:200;
}
function moneyNumber(n,currency){return new Intl.NumberFormat('zh-CN',{maximumFractionDigits:currency==='₩'?0:2}).format(n)}
function moneyEquivalent(currency,low,high,rate){
 const other=currency==='₩'?'¥':'₩',convert=n=>currency==='₩'?n/rate:n*rate;
 return other+moneyNumber(convert(low),other)+(high!==undefined?'–'+moneyNumber(convert(high),other):'');
}
function moneyPlain(text,rate){
 return text.replace(MONEY_PATTERN,(full,c,a,b)=>full+'（约 '+moneyEquivalent(c,Number(a.replaceAll(',','')),b===undefined?undefined:Number(b.replaceAll(',','')),rate)+'）');
}
function syncMoney(root=document.body){
 const rate=planningRate();
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(node){
  return node.parentElement?.closest('script,style,textarea,option,.money,[data-money-skip]')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT;
 }}),nodes=[];
 while(walker.nextNode())nodes.push(walker.currentNode);
 for(const node of nodes){
  const source=node.textContent;MONEY_PATTERN.lastIndex=0;
  if(!MONEY_PATTERN.test(source))continue;MONEY_PATTERN.lastIndex=0;
  const fragment=document.createDocumentFragment();let last=0;
  for(const match of source.matchAll(MONEY_PATTERN)){
   fragment.append(document.createTextNode(source.slice(last,match.index)));
   const span=document.createElement('span');span.className='money';
   span.dataset.currency=match[1];span.dataset.low=match[2].replaceAll(',','');
   if(match[3]!==undefined)span.dataset.high=match[3].replaceAll(',','');
   const original=document.createElement('span');original.className='money-original';original.textContent=match[0];
   const equivalent=document.createElement('span');equivalent.className='money-converted';
   span.append(original,equivalent);fragment.append(span);last=match.index+match[0].length;
  }
  fragment.append(document.createTextNode(source.slice(last)));node.replaceWith(fragment);
 }
 root.querySelectorAll('.money').forEach(el=>{
  const high=el.dataset.high===undefined?undefined:Number(el.dataset.high);
  el.querySelector('.money-converted').textContent='（约 '+moneyEquivalent(el.dataset.currency,Number(el.dataset.low),high,rate)+'）';
 });
 root.querySelectorAll('option').forEach(el=>{
  if(!el.dataset.moneyOriginal)el.dataset.moneyOriginal=el.textContent;
  el.textContent=moneyPlain(el.dataset.moneyOriginal,rate);
 });
 document.querySelectorAll('[data-rate]').forEach(el=>el.textContent=String(rate));
 if(typeof renderAirportFare==='function')renderAirportFare();
}
