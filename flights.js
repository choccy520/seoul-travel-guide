const TRAVELERS=[
 {id:'pa',name:'同行者A',flight:2463,meals:265000,city:25000,arrival:'12/30 13:55 · ICN T1',stay:'12/30–1/3 · 4 晚',
 outbound:[['12/30 周三','09:35','SZX 深圳 T3','13:55','ICN 仁川 T1','ZH633 · 深圳航空']],
 inbound:[['1/3 周日','13:10','ICN 仁川 T1','14:20','PEK 北京首都 T3','CA124 · 中国国航'],['1/3 周日','16:00','PEK 北京首都 T3','19:40','SZX 深圳 T3','CA1337 · 中国国航']],
 note:'北京转机 100 分钟。订单写行李直达，仍需向国航确认国际转国内的入境、海关和行李处理流程。票价来自图一。'},
 {id:'pb',name:'同行者B',flight:2935,meals:125000,city:12000,arrival:'1/1 12:25 · ICN T1',stay:'1/1–1/3 · 2 晚',
 outbound:[['1/1 周五','09:00','HGH 杭州萧山 T4','12:25','ICN 仁川 T1','CA139 · 中国国航']],
 inbound:[['1/3 周日','13:35','ICN 仁川 T1','14:55','HGH 杭州萧山 T4','CA140 · 中国国航']],
 note:'1 月 1 日才抵达，先到酒店放行李，再与大家会合；参加 D3 下午／晚间、D4 全天和 D5 返程。票价来自图二。'},
 {id:'pc',name:'同行者C',flight:null,meals:230000,city:25000,arrival:'12/30 约21:00 · 航站楼待确认',stay:'12/30–1/3 · 4 晚',
 outbound:[['12/30 周三','待补充','CAN 广州白云 · 航站楼待确认','约21:00','ICN 仁川 · 航站楼待确认','广州 → 仁川 · 航班号待补充']],
 inbound:[['1/3 周日','约14:00','ICN 仁川 · 航站楼待确认','待补充','TAO 青岛胶东 · 航站楼待确认','仁川 → 青岛 · 航班号待补充'],['1/3 周日','待补充','TAO 青岛胶东 · 航站楼待确认','待补充','CAN 广州白云 · 航站楼待确认','青岛 → 广州 · 航班号待补充']],
 note:'依据口述录入；约21:00按韩国当地时间理解。航班号、航站楼、票价、青岛中转及后段时间待客票确认。12/30 晚上直接去酒店，不再赶明洞游览。'}
];
function renderFlights(){
 const active=state.flightPerson||'pa';
 $('#flight-tabs').innerHTML=TRAVELERS.map(t=>`<button type="button" data-flight-person="${t.id}" aria-pressed="${t.id===active}">${t.name}<small>${t.id==='pb'?'1/1 到达':'12/30 到达'}</small></button>`).join('');
 const leg=l=>`<div class="flight-leg"><p class="mini-label">${l[0]} · ${l[5]}</p><div class="flight-row compact"><div><strong>${l[1]}</strong><span>${l[2]}</span></div><span class="flight-line">→</span><div><strong>${l[3]}</strong><span>${l[4]}</span></div></div></div>`;
 $('#flight-panels').innerHTML=TRAVELERS.map(t=>`<section class="person-flight" id="flight-${t.id}" ${t.id===active?'':'hidden'}><h3>${t.name}的机票行程</h3><p class="small muted">${t.stay} · 起降均为当地时间</p><p class="mini-label flight-direction">去程</p>${t.outbound.map(leg).join('')}<hr><p class="mini-label flight-direction">返程</p>${t.inbound.map(leg).join('')}<p class="flight-fare">${t.flight===null?'机票金额待补充':'往返机票 ¥'+t.flight.toLocaleString('zh-CN')}</p><p class="small muted">${t.note}</p></section>`).join('');
 syncMoney($('#flight-panels'));
 const fallback=$('#flight-fallback');if(fallback)fallback.hidden=true;
}
