{
const $=i=>document.getElementById(i),E=v=>String(v??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const usd=v=>(v<0?'-':'')+'$'+Math.abs(v).toFixed(2),pct=v=>(v>0?'+':'')+(v*100).toFixed(1)+'%',cls=v=>v>.004?'up':v<-.004?'down':'';
const NAMES={SPY:'S&P 500 fund',QQQ:'Nasdaq 100 fund',IWM:'Small companies fund',AAPL:'Apple',MSFT:'Microsoft',NVDA:'Nvidia',AMZN:'Amazon',GOOGL:'Alphabet (Google)',META:'Meta',TSLA:'Tesla',AMD:'AMD',INTC:'Intel',F:'Ford',BAC:'Bank of America',T:'AT&T',PFE:'Pfizer',CCL:'Carnival',SOFI:'SoFi',PLTR:'Palantir',KO:'Coca-Cola',XOM:'Exxon Mobil',JPM:'JPMorgan',WMT:'Walmart',DIS:'Disney',UBER:'Uber'};
const co=x=>NAMES[x]?E(NAMES[x]):E(x);
const dayName=d=>new Date(d+'T12:00:00').toLocaleDateString('en-AU',{weekday:'short',day:'numeric',month:'short'});
// the moment it is h:m in New York on that date
const ny=(d,h,m)=>{for(const off of [4,5]){const t=new Date(d+'T00:00:00Z');t.setUTCHours(h+off,m);if(+new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',hour:'2-digit',hourCycle:'h23'}).format(t)==h)return t}};
const syd=t=>t.toLocaleString('en-AU',{timeZone:'Australia/Sydney',weekday:'long',day:'numeric',month:'short',hour:'numeric',minute:'2-digit'});
let S=null,db=null,mine={},busy=false,fail='',phase0;
const now=()=>new Date();
const phase=()=>{const d=S.today.for_session,t=now();return t<ny(d,9,30)?'before':t<ny(d,16,0)?'during':'after'};
const row=(k,v,s)=>`<div><dt>${k}</dt><dd>${v}${s?`<small>${s}</small>`:''}</dd></div>`;
const why={stop:'the stop was reached',target:'the target was reached','time limit':'time was up','gapped through the stop':'it opened below the stop','early exit':'a confirmed event'};
const list=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a.at(-1);
function record(c){const h=S.card_history||{},q=h[c.setup],a=h.any_day;if(!q?.n)return row('Track record','None yet');
 return row('Track record',`${q.n.toLocaleString('en-AU')} past cards, ${Math.round(q.win*100)}% made money`,`Average ${pct(q.avg/100)} each after very small costs. Buying on any day: ${pct(a.avg/100)}. A broker charging 2% in fees to buy and sell would turn that into about ${pct((q.avg-1.9)/100)}.`)}
const grades={Practice:'No proven edge. Use pretend money only. The council does not buy a card just because it appears here.',Promising:'Passed the tests on past prices, but not yet the live paper test. Pretend money only.',Ready:'Passed the live paper test. Real money is your choice, never a must.',Retired:'This pattern has stopped working.'};
const exits=c=>row('Sell if it falls to',usd(c.stop),'Your stop. A sudden jump past it can cost more.')+row('Sell if it rises to',usd(c.target),'Your target.');
function buttons(c){if(!db)return'';const m=mine[c.id];return`<div class="acts"><button class="btn ${m?.took===true?'':'alt'}" data-c="${E(c.id)}" data-t="1" aria-pressed="${m?.took===true}">I took this</button><button class="btn ${m?.took===false?'':'alt'}" data-c="${E(c.id)}" data-t="0" aria-pressed="${m?.took===false}">I skipped it</button></div><p class="soft" aria-live="polite" style="margin-top:8px">${fail==c.id?'That did not save. Try again.':m?`Saved as ${m.took?'taken':'skipped'}. You can change it until the market opens.`:'Choose before the market opens, so your practice results stay honest.'}</p>`}
function card(c,d,p){const s=co(c.symbol),open=ny(c.for_session,9,30),end=ny(c.sell_by,16,0),by=`By the close on ${dayName(c.sell_by)}`,bys=`That is ${syd(end)} in Sydney.`;let h,b;
 if(d=='BUY'){const late=p!='before';h=late?`Too late to buy ${s}`:`Buy ${s}`;
  b=late?`<p>The US market has opened, so this buy has expired. Do not chase it.${mine[c.id]?.took?' You marked it as taken, and the next update shows whether it was filled.':''}</p>`:`<dl>${row('Share',s,`Its code at a broker is ${E(c.symbol)}.`)+row('When',`At the US open, ${syd(open)} in Sydney`,'Place the order any time before then.')+row('Most to pay',usd(c.cap),'If it opens above this, skip it.')+row('Amount',`${usd(c.amount)} of your $100`,'Sized so that even the worst allowed price risks about $1.')+row('Sell if it falls to',usd(c.stop),`Your stop. You would lose up to about ${usd(c.lose)}, or more if the price jumps past it.`)+row('Sell if it rises to',usd(c.target),`Your target. You would make about ${usd(c.gain)}.`)+row('Sell no matter what',by,bys)+row('Why',E(c.why_buy))+row('Best argument against',E(c.against))+record(c)+row('Grade',c.grade,grades[c.grade])}</dl>${buttons(c)}`}
 else if(d=='CANCEL'){h=`Cancel the ${s} buy`;b=`<p>${E(c.exit_reason)}</p>`}
 else if(d=='HOLD'||p=='after'&&(d=='SELL_CLOSE'||d=='SELL_OPEN')){h=d=='HOLD'?`Hold ${s}`:`${s}: waiting for the result`;b=`<p>${d=='HOLD'?'Change nothing. Leave the stop and target in place.':'The session has ended. The next council update shows the price it sold at.'}</p><dl>${row('Bought at',usd(c.entry),dayName(c.opened))+row('Last close',usd(c.now),`<span class="${cls(c.pnl)}">${(c.pnl>0?'+':'')+usd(c.pnl)}</span> so far on ${usd(c.amount)}`)+exits(c)+row('Sell no matter what',by,bys)}</dl>`}
 else if(d=='SELL_CLOSE'){h=`Sell ${s} by the close`;b=`<p>Time is up. Sell before ${syd(end)} in Sydney, even at a loss. Leave the stop and target in place until then.</p><dl>${row('Bought at',usd(c.entry))+row('Last close',usd(c.now),`<span class="${cls(c.pnl)}">${(c.pnl>0?'+':'')+usd(c.pnl)}</span> so far on ${usd(c.amount)}`)+exits(c)}</dl>`}
 else if(d=='SELL_OPEN'){h=`Sell ${s} at the open`;const u=/^https:\/\//.test(c.exit_source)?` <a href="${E(c.exit_source)}">Read the source</a>.`:'';b=`<p>Exit early, at ${syd(ny(c.exit_day,9,30))} in Sydney: ${E(c.exit_reason)}${u}</p>`}
 else if(d=='SOLD'){h=`Sold ${s}: ${c.pnl>0?'made':'lost'} ${usd(Math.abs(c.pnl))}`;b=`<p>Sold at ${usd(c.exit)} because ${why[c.why]||E(c.why)}. Bought at ${usd(c.entry)}. Nothing more to do.</p>`}
 else{h=`No trade in ${s}`;b=`<p>${E(c.why)}. Nothing was bought, so there is nothing to sell.</p>`}
 return`<article class="sig" id="card-${E(c.id)}"><h3>${h}</h3>${b}</article>`}
function headline(T,p){const it=T.items.map(i=>[i.do,co((S.cards.items.find(c=>c.id==i.id)||{}).symbol)]),of=(...k)=>it.filter(x=>k.includes(x[0])).map(x=>x[1]);
 if(p=='after')return['Waiting for the next council update','The last US session has ended. Leave any stops and targets in place, and do not buy from an old card.'];
 const a=[];if(of('SELL_OPEN').length&&p=='before')a.push('sell '+list(of('SELL_OPEN'))+' at the open');if(of('SELL_CLOSE').length)a.push('sell '+list(of('SELL_CLOSE'))+' by the close');if(of('CANCEL').length&&p=='before')a.push('cancel '+list(of('CANCEL')));if(of('BUY').length&&p=='before')a.push('buy '+list(of('BUY')));
 const hold=of('HOLD');if(a.length){return['Practice: '+list(a),(hold.length?`Keep holding ${list(hold)}. `:'')+'Pretend money only.']}
 if(hold.length)return['Hold '+list(hold)+'. Nothing to buy or sell','Leave the stop and target in place.'];
 return['Nothing to buy or sell today',!T.made?'No cards have been made for the next session yet.':T.paused||(p=='during'&&of('BUY').length?'The US market has opened, so today\'s buys have expired.':`No card passed the checks for ${dayName(T.for_session)}. Doing nothing is a normal day.`)]}
function draw(){if(!S?.today)return;const T=S.today,C=S.cards.items,p=phase0=phase(),[h,sub]=headline(T,p);
 $('title').textContent=new DOMParser().parseFromString(h,'text/html').body.textContent;$('todo').textContent=new DOMParser().parseFromString(sub,'text/html').body.textContent;
 $('cards').innerHTML=T.items.map(i=>card(C.find(c=>c.id==i.id),i.do,p)).join('')||'<p class="soft">When a buy card appears it will be here, with the exact prices and times. <button class="link" id="eg">See an example card</button></p>';
 if($('eg'))$('eg').onclick=()=>window.openLesson(2);
 document.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>save(b.dataset.c,b.dataset.t=='1'));
 const other=C.filter(c=>c.for_session==T.for_session&&c.role!='main'),past=C.filter(c=>c.role=='main'&&['sold','skipped'].includes(c.status)).reverse(),took=C.filter(c=>c.role=='main'&&mine[c.id]?.took&&c.pnl!=null),w=S.card_scores.main,all=C.filter(c=>c.role=='main'&&c.pnl!=null).reduce((a,c)=>a+c.pnl,0);
 let x='';if(other.length)x+=`<details><summary>${other.length} other ${other.length==1?'pattern':'patterns'} not to act on</summary><ul>${other.map(c=>`<li><b>${co(c.symbol)}</b>: ${E(c.blocked||'Both places for open trades were already taken')}</li>`).join('')}</ul></details>`;
 if(past.length||took.length){x+=`<h3 class="h" style="margin-top:26px">Card results so far</h3><p>Every card: <b class="${cls(all)}">${(all>0?'+':'')+usd(all)}</b> on a pretend $100. The ones you took: ${took.length?`<b class="${cls(took.reduce((a,c)=>a+c.pnl,0))}">${usd(took.reduce((a,c)=>a+c.pnl,0))}</b> from ${took.length}`:'none yet'}.${(w.n||0)<100?' Under 100 finished cards, any gain or loss can easily be luck.':''}</p>`;
  if(past.length)x+=`<table class="stack"><thead><tr><th>Share</th><th class="n">Bought</th><th class="n">Finished</th><th class="n">You</th><th class="n">Result</th></tr></thead><tbody>${past.slice(0,30).map(c=>`<tr><td data-l="Share">${co(c.symbol)}</td><td class="n" data-l="Bought">${c.opened?dayName(c.opened):'Not bought'}</td><td class="n" data-l="Finished">${dayName(c.closed)}</td><td class="n" data-l="You">${mine[c.id]?mine[c.id].took?'Took it':'Skipped':'No answer'}</td><td class="n ${cls(c.pnl||0)}" data-l="Result">${c.pnl==null?'No trade':(c.pnl>0?'+':'')+usd(c.pnl)}</td></tr>`).join('')}</tbody></table>`}
 $('cardlog').innerHTML=x}
async function save(id,took){const c=S.cards.items.find(c=>c.id==id);if(!db||busy)return;if(now()>=ny(c.for_session,9,30)){draw();return}busy=true;const old=mine[id];mine[id]={took,at:now().toISOString()};fail='';
 try{await db.doc('mycards/'+id).set(mine[id])}catch{if(old)mine[id]=old;else delete mine[id];fail=id}busy=false;draw();document.querySelector(`[data-c="${id}"][data-t="${took?1:0}"]`)?.focus()}
window.startCards=s=>{S=s;draw()};if(window.ledger)startCards(window.ledger);
setInterval(()=>{if(S?.today&&phase()!=phase0)draw()},15000);
(async()=>{db=await window.claude?.use?.('db');if(!db)return;draw();db.collection('mycards').onSnapshot(q=>{if(busy)return;q.docs.forEach(d=>{const v=d.data();if(typeof v?.took=='boolean')mine[d.id]=v});draw()},()=>{})})();
}
