function setTravelerBudgetDefaults(){
 const id=$('#traveler').value;
 $('#airport-mode-budget').value=id==='pc'?'131000':'12000';
 $('#unknown-flight-row').hidden=id!=='pc';
}
function updateBudget(){
 const people=Number($('#people').value)||3,exchange=Number($('#exchange').value),shopping=Number($('#shopping').value);
 if(!Number.isFinite(exchange)||exchange<100||exchange>400){$('#exchange').setAttribute('aria-invalid','true');$('#budget-description').textContent='请填写100–400之间的预算汇率。';return}
 $('#exchange').removeAttribute('aria-invalid');
 if(!Number.isFinite(shopping)||shopping<0||shopping>1000000){$('#shopping').setAttribute('aria-invalid','true');$('#budget-description').textContent='请填写有效的购物预算。';return}
 $('#shopping').removeAttribute('aria-invalid');
 const t=TRAVELERS.find(t=>t.id===$('#traveler').value)||TRAVELERS[0];
 const unknown=$('#unknown-flight').value.trim(),unknownValue=unknown===''?null:Number(unknown);
 if(t.flight===null&&unknownValue!==null&&(!Number.isFinite(unknownValue)||unknownValue<0||unknownValue>1000000)){
  $('#unknown-flight').setAttribute('aria-invalid','true');$('#budget-description').textContent='请填写有效的机票预算，或留空。';return;
 }
 $('#unknown-flight').removeAttribute('aria-invalid');$('#unknown-flight-row').hidden=t.id!=='pc';
 const flight=t.flight??unknownValue,airport=Number($('#airport-mode-budget').value)||12000;
 const tower=$('#tower-ticket').checked?29000:0,hanbok=$('#hanbok').checked?30000:0,cable=$('#cablecar').checked?15000:0;
 const market=$('#market-morning').checked,returnFare=airport===34000?17000:6000;
 const airportActual=market?airport-returnFare+120000/3:airport,marketTransfer=market?20000/3:0;
 const local=t.meals+t.city+airportActual+marketTransfer+15000+(hanbok?0:3000)+tower+hanbok+cable;
 const split=$('#hotel-split').value,byStay=split==='stay'&&people===3;
 const hotel=byStay?(t.id==='pb'?3634/3:1948.3/2+3634/3):5582.3/people;
 const total=(flight??0)+hotel+local/exchange+shopping;
 $('#budget-total-label').textContent=t.name+(flight===null?'已知支出小计 · 暂不含机票':'预计总支出 · 含机票及分摊住宿');
 $('#total-cost').innerHTML='¥'+fmt(total)+'<span class="total-krw">估算折合 ₩'+fmt(total*exchange)+'</span>';
 const airportLabel=airport===12000?'机场往返乘铁路':airport===34000?'机场往返乘大巴':'晚到打车＋返程铁路';
 $('#budget-description').textContent=t.name+'，'+(byStay?'按实际入住时段分摊酒店':'酒店整笔按'+people+'人均摊')+'，'+(market?'去程按所选交通，返程为三人分摊机场车＋广藏市场接驳':airportLabel)+'。'+(flight===null?'机票金额待补充，当前小计不含机票。':'')+(shopping?'含个人购物预算。':'不含额外购物。');
 const hotelNote=byStay?(t.id==='pb'?'后两晚家庭房 ÷ 3':'前两晚双床房 ÷ 2 ＋ 后两晚家庭房 ÷ 3'):'四晚酒店总额 ÷ '+people+' 人';
 const rows=[[flight===null?'机票 · 待补充':'往返机票',flight, t.id==='pc'?'自行填写的预算，非已核实票价':'按本人截图金额'],['酒店分摊',hotel,hotelNote],['当地吃行与体验',local/exchange,'原币预算 ₩'+fmt(local)],['个人购物',shopping,'本人另留']];
 $('#cost-breakdown').innerHTML=rows.map(r=>'<div class="cost-row"><span>'+r[0]+'<br><small>'+r[2]+'</small></span><strong>'+(r[1]===null?'待补充':'¥'+fmt(r[1],2))+'</strong></div>').join('');
 state.budget={people,exchange,shopping,airport,traveler:t.id,split,unknownFlight:unknown,tower:!!tower,hanbok:!!hanbok,cable:!!cable,market};persist();syncMoney();
}
function restoreBudget(){
 const b=state.budget;
 if([1,2,3,4,5,6].includes(b.people))$('#people').value=b.people;
 if(TRAVELERS.some(t=>t.id===b.traveler))$('#traveler').value=b.traveler;
 if(['stay','equal'].includes(b.split))$('#hotel-split').value=b.split;
 if(b.exchange>=100&&b.exchange<=400)$('#exchange').value=b.exchange;
 if(b.shopping>=0)$('#shopping').value=b.shopping;
 if(b.unknownFlight!==undefined)$('#unknown-flight').value=b.unknownFlight;
 setTravelerBudgetDefaults();
 if([12000,34000,131000].includes(b.airport))$('#airport-mode-budget').value=b.airport;
 $('#market-morning').checked=!!b.market;
 $('#tower-ticket').checked=!!b.tower;$('#hanbok').checked=!!b.hanbok;$('#cablecar').checked=!!b.cable;
}
