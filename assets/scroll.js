
"use strict";
(() => {
const $ = s => document.querySelector(s);
const feed=$("#feed"), overlay=$("#overlay"), sheetBody=$("#sheetBody");
const BASE="https://charlesskidd.github.io/analisis-teknikal/";
const MARKETS={idx:"IDX",us:"US",crypto:"Kripto",fx:"Forex",global:"Global"};
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const html=(parts,...vals)=>parts.reduce((s,p,i)=>s+p+(i<vals.length?(Array.isArray(vals[i])?vals[i].join(""):vals[i]):""),"");
const store={
 get(k,f){try{const v=localStorage.getItem(k);return v===null?f:JSON.parse(v);}catch{return f;}},
 set(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch{}}
};
let all=[],byId=new Map(),view=[],current=0,tab="untukmu",meta={};
let filters={market:"",bias:"",type:""},lastFocus=null,toastTimer,scrollRaf=0;
const savedRaw=store.get("teknikal-scroll-saved",[]);
const saved=new Set(Array.isArray(savedRaw)?savedRaw:[]);
const modes=new Map();

function num(v,p=2){
 if(v===null||v===undefined||!Number.isFinite(Number(v)))return "—";
 return new Intl.NumberFormat("id-ID",{minimumFractionDigits:p,maximumFractionDigits:p}).format(v);
}
function price(c,v=c.price){
 if(v===null||v===undefined)return "—";
 return num(v,Math.min(8,Math.max(0,c.p??2)));
}
function small(v){
 if(v===null||v===undefined)return "—";
 const a=Math.abs(v);
 if(a===0)return "0";
 const p=a>=100?1:a>=1?2:Math.min(8,Math.max(3,Math.ceil(-Math.log10(a))+1));
 return num(v,p);
}
const pct=v=>v==null?"—":(v>0?"+":"")+num(v,2)+"%";
function date(v,short=false){
 if(!v)return "—";
 const d=new Date(v+"T00:00:00Z");
 if(isNaN(d))return v;
 return new Intl.DateTimeFormat("id-ID",{day:"numeric",month:"short",...(short?{}:{year:"numeric"}),timeZone:"UTC"}).format(d);
}
const cls=b=>["Bullish","Bearish","Netral"].includes(b)?b:"Netral";
const changeClass=v=>v>0?"Bullish":v<0?"Bearish":"Netral";
const ICONS={
 save:'<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8z"/>',
 detail:'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
 copy:'<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>',
 open:'<path d="M7 17 17 7M7 7h10v10"/>',
 random:'<rect x="3" y="3" width="18" height="18" rx="4"/><path d="M8 8h.01M16 8h.01M12 12h.01M8 16h.01M16 16h.01" stroke-width="3"/>'
};
const ico=k=>html`<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">${ICONS[k]}</svg>`;
function rail(c){
 const on=saved.has(c.id);
 return html`<div class="rail">
 <button class="action" data-act="save" aria-label="${on?"Hapus dari simpanan":"Simpan kartu"}" aria-pressed="${on}"><span class="bubble">${ico("save")}</span>${on?"Tersimpan":"Simpan"}</button>
 <button class="action" data-act="detail"><span class="bubble">${ico("detail")}</span>Detail</button>
 <button class="action" data-act="copy"><span class="bubble">${ico("copy")}</span>Salin</button>
 <a class="action" href="${esc(c.url)}" target="_blank" rel="noopener" aria-label="Buka di Analisis Teknikal"><span class="bubble">${ico("open")}</span>Buka</a>
 <button class="action" data-act="random"><span class="bubble">${ico("random")}</span>Acak</button>
 </div>`;
}
const indicator=(label,value)=>html`<div class="ind"><span>${esc(label)}</span><strong title="${esc(value)}">${esc(value)}</strong></div>`;

function render(el,i){
 if(!el||el.dataset.rendered==="1")return;
 const c=view[i];if(!c)return;
 const count=html`<span class="counter">${i+1} / ${view.length}</span>`;
 let body;
 if(c.type==="signal"){
  const d=c.tf["1d"]||{},bb=c.bb||{};
  let bbLabel="—";
  if(bb.u!=null&&bb.l!=null)bbLabel=c.price>bb.u?"Di atas pita":c.price<bb.l?"Di bawah pita":c.price>=bb.m?"Atas tengah":"Bawah tengah";
  body=html`<div class="badge-row"><span class="badge b-market">${esc(c.market)}</span><span class="badge ${cls(c.bias)}">${esc(c.bias)}</span><span class="date">Data ${esc(date(c.date))}</span></div>
  <div class="asset-head">
   <div class="asset-title"><h2>${esc(c.tick)}</h2><span class="asset-name" title="${esc(c.name)}">${esc(c.name)}</span></div>
   <div class="price-row"><span class="price">${esc(price(c))}</span>${c.cur?html`<span class="currency">${esc(c.cur)}</span>`:""}<span class="change ${changeClass(c.chg)}">${esc(pct(c.chg))}</span></div>
  </div>
  <div class="chart-panel">
   <div class="chart-meta"><span class="legend"><span><i></i>EMA 21</span><span><i class="second"></i>EMA 50</span></span>
   <button class="chart-switch" data-act="chart" title="Ganti tampilan grafik">${(modes.get(c.id)||"candle")==="candle"?"Candlestick":"Garis"} ⇄</button></div>
   <div class="chart-body"></div>
   <div class="candle-readout">${esc(date(c.candles[0][0],true))} – ${esc(date(c.candles[c.candles.length-1][0],true))} · ${c.candles.length} candle harian</div>
  </div>
  <div class="indicators">
   ${indicator("RSI 14",num(d.rsi,1))}
   ${indicator("MACD 12/26",d.macd!=null&&d.sig!=null?small(d.macd)+(d.macd>d.sig?" ▲":d.macd<d.sig?" ▼":""):"—")}
   ${indicator("ADX 14",num(d.adx,1))}
   ${indicator("EMA 21",price(c,d.e21))}
   ${indicator("EMA 50",price(c,d.e50))}
   ${indicator("Bollinger 20",bbLabel)}
  </div>
  <p class="takeaway">${esc(c.takeaway)}</p>
  <div class="card-bottom"><a class="primary" href="${esc(c.url)}" target="_blank" rel="noopener">↗ Buka Chart</a>${count}</div>`;
 }else{
  body=html`<div class="badge-row"><span class="badge b-market">Panduan</span><span class="badge">${esc(c.cat)}</span></div>
  <h2 class="guide-title">${esc(c.title)}</h2>
  <div class="chart-panel"><div class="chart-meta"><span>Ilustrasi edukatif</span><span>Bukan data pasar</span></div><div class="chart-body">${c.svg}</div></div>
  <p class="guide-desc">${esc(c.desc)}</p>
  <div class="guide-note"><h3>Kapan Dipakai / Sinyal Kunci</h3><p>${esc(c.when)}</p></div>
  <div class="guide-note trap"><h3>Jebakan Umum</h3><p>${esc(c.trap)}</p></div>
  <div class="card-bottom"><a class="primary" href="${esc(c.url)}" target="_blank" rel="noopener">↗ Buka Analisis</a>${count}</div>`;
 }
 el.innerHTML=html`<div class="content">${body}</div>${rail(c)}`;
 el.dataset.rendered="1";
 if(c.type==="signal")draw(el,c);
}

function draw(el,c,selected=null){
 const box=el.querySelector(".chart-body");if(!box)return;
 const W=Math.max(200,Math.round(box.clientWidth)),H=Math.max(90,Math.round(box.clientHeight));
 const rows=c.candles,n=rows.length;
 const vals=[...rows.flatMap(r=>[r[2],r[3]]),...c.e21,...c.e50].filter(v=>v!=null&&Number.isFinite(v));
 let lo=Math.min(...vals),hi=Math.max(...vals);
 const pad=(hi-lo)*.07||Math.abs(hi)*.01||1;
 lo-=pad;hi+=pad;
 const labelW=Math.min(66,Math.max(39,...[hi,lo].map(v=>price(c,v).length*5.8+6)));
 const right=W-labelW,left=3,top=5;
 const hasVol=Array.isArray(c.vol)&&c.vol.some(v=>v>0);
 const volH=hasVol&&H>145?Math.min(30,H*.14):0;
 const bottom=H-19-volH,step=(right-left)/n;
 const X=i=>left+step*(i+.5),Y=v=>top+(hi-v)/(hi-lo)*(bottom-top);
 const f=v=>v.toFixed(1);
 let s=html`<svg xmlns="http://www.w3.org/2000/svg" class="chart-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Grafik ${esc(c.tick)}, ${n} candle harian hingga ${esc(date(c.date))}">`;
 for(let j=0;j<4;j++){
  const v=hi-(hi-lo)*(j+.5)/4,y=Y(v);
  s+=html`<line class="gridline" x1="${left}" x2="${right}" y1="${f(y)}" y2="${f(y)}"/><text x="${W-1}" y="${f(y+3)}" text-anchor="end" font-size="9" fill="var(--muted)">${esc(price(c,v))}</text>`;
 }
 if((modes.get(c.id)||"candle")==="candle"){
  rows.forEach((r,i)=>{
   const color=r[4]>=r[1]?"var(--up)":"var(--down)";
   const x=X(i),bw=Math.max(1.5,step*.64);
   s+=html`<path d="M${f(x)} ${f(Y(r[2]))}V${f(Y(r[3]))}" stroke="${color}" stroke-width="1"/><rect class="candle" x="${f(x-bw/2)}" y="${f(Math.min(Y(r[1]),Y(r[4])))}" width="${f(bw)}" height="${f(Math.max(1,Math.abs(Y(r[1])-Y(r[4]))))}" fill="${color}"/>`;
  });
 }else{
  const pts=rows.map((r,i)=>f(X(i))+","+f(Y(r[4]))).join(" ");
  const color=c.chg>=0?"var(--up)":"var(--down)";
  s+=html`<polygon points="${X(0)},${bottom} ${pts} ${X(n-1)},${bottom}" fill="${color}" opacity=".10"/><polyline class="price-line" points="${pts}" fill="none" stroke="${color}" stroke-width="2"/>`;
 }
 for(const [arr,color] of [[c.e21,"var(--accent)"],[c.e50,"var(--gold)"]]){
  let path="",open=false;
  arr.forEach((v,i)=>{if(v==null){open=false;return;}path+=(open?"L":"M")+f(X(i))+" "+f(Y(v));open=true;});
  s+=html`<path d="${path}" fill="none" stroke="${color}" stroke-width="1.6" stroke-linejoin="round"/>`;
 }
 s+=html`<line x1="${left}" x2="${right}" y1="${f(Y(rows[n-1][4]))}" y2="${f(Y(rows[n-1][4]))}" stroke="var(--muted)" stroke-dasharray="3 3" opacity=".7"/>`;
 if(volH){
  const max=Math.max(...c.vol);
  c.vol.forEach((v,i)=>{
   const h=v/max*(volH-4);
   s+=html`<rect x="${f(X(i)-step*.32)}" y="${f(H-19-h)}" width="${f(Math.max(1.5,step*.64))}" height="${f(h)}" fill="${rows[i][4]>=rows[i][1]?"var(--up)":"var(--down)"}" opacity=".35"/>`;
  });
 }
 [0,Math.floor((n-1)/2),n-1].forEach((i,j)=>{
  s+=html`<text x="${j===0?left:j===2?right:f(X(i))}" y="${H-4}" text-anchor="${j===0?"start":j===2?"end":"middle"}" font-size="9" fill="var(--muted)">${esc(date(rows[i][0],true))}</text>`;
 });
 if(selected!=null){
  s+=html`<line x1="${f(X(selected))}" x2="${f(X(selected))}" y1="${top}" y2="${bottom}" stroke="var(--muted)"/><circle cx="${f(X(selected))}" cy="${f(Y(rows[selected][4]))}" r="3" fill="var(--text)"/>`;
 }
 box.innerHTML=s+"</svg>";
}

let initialQuery=(new URLSearchParams(location.search).get("q")||"").trim();
const foldQuery=s=>String(s??"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
function filtered(){
 if(initialQuery&&/^#kartu=/.test(location.hash))initialQuery="";
 const want=tab==="sinyal"?"signal":tab==="panduan"?"guide":"";
 return all.filter(c=>{
  if(initialQuery){
   const hay=foldQuery([c.id,c.title,c.tick,c.sym,c.name,c.market,c.bias,c.cat,c.desc,c.takeaway].filter(Boolean).join(" "));
   if(!foldQuery(initialQuery).split(/\s+/).every(term=>hay.includes(term)))return false;
  }
  if(want&&c.type!==want)return false;
  if(filters.type&&c.type!==filters.type)return false;
  if(tab==="saved"&&!saved.has(c.id))return false;
  if(c.type==="signal"){
   if(filters.market&&c.m!==filters.market)return false;
   if(filters.bias&&c.bias!==filters.bias)return false;
   return true;
  }
  if(filters.market||filters.bias)return filters.type==="guide"||tab==="panduan";
  return true;
 });
}
function buildFeed(startId=null){
 view=filtered();feed.innerHTML="";
 $("#filterDot").hidden=!Object.values(filters).some(Boolean);
 document.querySelectorAll("[data-tab]").forEach(b=>b.setAttribute("aria-selected",String(b.dataset.tab===tab)));
 if(!view.length){
  current=0;
  feed.innerHTML=html`<div class="state"><h2>${tab==="saved"?"Belum ada simpanan":"Tidak ada kartu yang cocok"}</h2><p>${tab==="saved"?"Ketuk Simpan pada kartu untuk membacanya kembali di sini.":"Coba ubah pasar, bias, atau jenis kartu."}</p><button class="primary" id="emptyReset">${tab==="saved"?"Kembali ke Untukmu":"Atur ulang filter"}</button></div>`;
  $("#emptyReset").onclick=()=>{initialQuery="";filters={market:"",bias:"",type:""};if(tab==="saved")tab="untukmu";buildFeed();};
  updateCounter();return;
 }
 const frag=document.createDocumentFragment();
 view.forEach((c,i)=>{
  const el=document.createElement("article");
  el.className="slide";el.dataset.index=String(i);el.dataset.id=c.id;
  el.setAttribute("aria-label",c.type==="signal"?c.tick+" "+c.name:c.title);
  frag.appendChild(el);
 });
 feed.appendChild(frag);
 current=startId?Math.max(0,view.findIndex(c=>c.id===startId)):0;
 feed.scrollTop=current*feed.clientHeight;
 updateVisible();
}
function updateVisible(){
 for(let i=Math.max(0,current-1);i<=Math.min(view.length-1,current+1);i++)render(feed.children[i],i);
 [...feed.querySelectorAll('.slide[data-rendered="1"]')].forEach(el=>{
  if(Math.abs(Number(el.dataset.index)-current)>3){el.innerHTML="";delete el.dataset.rendered;}
 });
 updateCounter();
}
function updateCounter(){
 $("#desktopCount").textContent=view.length?(current+1)+" / "+view.length:"0 / 0";
 $("#prevBtn").disabled=!view.length||current===0;
 $("#nextBtn").disabled=!view.length||current>=view.length-1;
}
function go(i,instant=false){
 if(!view.length)return;
 i=Math.max(0,Math.min(view.length-1,i));
 const far=Math.abs(i-current)>1;
 current=i;updateVisible();
 const reduced=matchMedia("(prefers-reduced-motion: reduce)").matches;
 feed.scrollTo({top:i*feed.clientHeight,behavior:instant||far||reduced?"instant":"smooth"});
}
feed.addEventListener("scroll",()=>{
 if(scrollRaf)return;
 scrollRaf=requestAnimationFrame(()=>{
  scrollRaf=0;if(!view.length)return;
  const i=Math.max(0,Math.min(view.length-1,Math.round(feed.scrollTop/feed.clientHeight)));
  if(i!==current){current=i;updateVisible();}
 });
},{passive:true});
function toast(msg){
 const t=$("#toast");t.textContent=msg;t.classList.add("show");
 clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.classList.remove("show"),2200);
}
function updateSaved(){
 $("#savedCount").textContent=String([...saved].filter(id=>byId.has(id)).length);
 document.querySelectorAll(".slide[data-rendered]").forEach(el=>{
  const on=saved.has(el.dataset.id),b=el.querySelector('[data-act="save"]');
  if(b){b.setAttribute("aria-pressed",String(on));b.setAttribute("aria-label",on?"Hapus dari simpanan":"Simpan kartu");b.lastChild.textContent=on?"Tersimpan":"Simpan";}
 });
}
function toggleSave(c){
 if(saved.has(c.id)){saved.delete(c.id);toast("Dihapus dari Simpanan");}
 else{saved.add(c.id);toast("Kartu disimpan");}
 store.set("teknikal-scroll-saved",[...saved]);updateSaved();
}
function openSheet(title,content){
 if(overlay.hidden)lastFocus=document.activeElement;
 $("#sheetTitle").textContent=title;sheetBody.innerHTML=content;overlay.hidden=false;
 sheetBody.scrollTop=0;feed.inert=true;
 $("#closeSheet").focus({preventScroll:true});
}
function closeSheet(){
 if(overlay.hidden)return;
 overlay.hidden=true;sheetBody.innerHTML="";feed.inert=false;
 if(lastFocus&&document.contains(lastFocus))lastFocus.focus({preventScroll:true});
}
const external=(url,label,secondary=true)=>html`<a class="${secondary?"secondary":"primary"}" href="${esc(url)}" target="_blank" rel="noopener">${esc(label)} ↗</a>`;

function details(c){
 if(c.type==="guide"){
  openSheet(c.title,html`<p>${esc(c.desc)}</p>
   <h3>Kapan Dipakai / Sinyal Kunci</h3><p>${esc(c.when)}</p>
   <h3>Jebakan Umum</h3><p>${esc(c.trap)}</p>
   ${c.sections.map(s=>html`<h3>${esc(s.title)}</h3><ul>${s.items.map(x=>html`<li>${esc(x)}</li>`)}</ul>`)}
   <div class="sheet-actions">${external(c.url,"Buka Analisis Teknikal",false)}<button type="button" class="secondary" data-detail-copy="${esc(c.url)}">Salin Tautan</button></div>
   ${c.refs.length?html`<h3>Bacaan lanjutan</h3>${c.refs.map(r=>html`<a class="list-item" href="${esc(r.url)}" target="_blank" rel="noopener"><strong>${esc(r.label)}</strong><span class="go">↗</span></a>`)}`:""}
   <p class="muted" style="margin-top:18px">Materi edukasi, bukan rekomendasi investasi.</p>`);
  return;
 }
 const keys=["4h","1d","1w","1M"].filter(k=>c.tf[k]);
 const names={"4h":"4H","1d":"1D","1w":"1W","1M":"1 Bulan"};
 const rows=[
 ["Status",t=>html`<span class="badge ${cls(t.s)}">${esc(t.s)}</span>`],
 ["Penutupan",t=>price(c,t.c)],["EMA 21",t=>price(c,t.e21)],["EMA 50",t=>price(c,t.e50)],
 ["RSI 14",t=>num(t.rsi,1)],["MACD",t=>small(t.macd)],["Signal",t=>small(t.sig)],
 ["Histogram",t=>small(t.hist)],["ADX 14",t=>num(t.adx,1)],["+DI",t=>num(t.pdi,1)],
 ["−DI",t=>num(t.mdi,1)],["Senkou A",t=>price(c,t.sa)],["Senkou B",t=>price(c,t.sb)],
 ["Periode",t=>esc(t.t||"—")]
 ];
 const d=c.tf["1d"]||{},bb=c.bb,last=c.candles[c.candles.length-1];
 const voteNames=["Harga vs EMA 21 & 50","DI Cross JT","MACD","RSI 14","Ichimoku"];
 const voteText={"+":"Bullish","-":"Bearish","0":"Netral"};
 openSheet(c.tick+" · "+c.name,html`
 <div class="badge-row" style="margin-bottom:12px"><span class="badge b-market">${esc(c.market)}</span><span class="badge ${cls(c.bias)}">Konsensus ${esc(c.bias)}</span></div>
 <p><strong>${esc(price(c))} ${esc(c.cur)}</strong> · ${esc(pct(c.chg))} · Data ${esc(date(c.date))}</p>
 <p class="muted">${c.votes[0]} indikator bullish · ${c.votes[1]} bearish · ${c.votes[2]} netral, sesuai konsensus Analisis Teknikal.</p>
 <h3>Indikator multi-timeframe</h3>
 <table class="tf-table"><thead><tr><th>Indikator</th>${keys.map(k=>html`<th>${names[k]}</th>`)}</tr></thead>
 <tbody>${rows.map(([label,fn])=>html`<tr><td>${label}</td>${keys.map(k=>html`<td>${fn(c.tf[k])}</td>`)}</tr>`)}</tbody></table>
 <h3>Suara indikator harian</h3>
 <table><tbody>${(d.v||[]).map((v,i)=>html`<tr><td>${voteNames[i]||"Indikator"}</td><td>${esc(voteText[v]||"Tidak tersedia")}</td></tr>`)}</tbody></table>
 <h3>Bollinger Bands &amp; rentang harga</h3>
 <table><tbody>
 ${bb?html`<tr><td>Pita atas</td><td>${price(c,bb.u)}</td></tr><tr><td>Pita tengah</td><td>${price(c,bb.m)}</td></tr><tr><td>Pita bawah</td><td>${price(c,bb.l)}</td></tr><tr><td>Bandwidth</td><td>${num(bb.bw,2)}%</td></tr>`:""}
 <tr><td>Terendah ${c.candles.length} candle</td><td>${price(c,c.support)}</td></tr>
 <tr><td>Tertinggi ${c.candles.length} candle</td><td>${price(c,c.resistance)}</td></tr>
 <tr><td>Candle terakhir: O / H / L / C</td><td>${[last[1],last[2],last[3],last[4]].map(v=>price(c,v)).join(" / ")}</td></tr>
 </tbody></table>
 <h3>Sinyal screener terbaru</h3>
 ${c.signals.length?c.signals.map(s=>html`<div class="detail-row"><div><strong>${esc(s.label)}</strong><span class="badge ${cls(s.s)}">${esc(date(s.d))}</span></div><p>${esc(s.note)}</p></div>`).join(""):'<p class="muted">Tidak ada sinyal baru dalam jendela pemindaian.</p>'}
 ${c.dash.length?html`<h3>Catatan dashboard indikator</h3>${c.dash.map(x=>html`<div class="detail-row"><div><a href="${BASE}dashboard/${esc(x.k)}.html" target="_blank" rel="noopener"><strong>${esc(x.label)} ↗</strong></a><span class="badge ${cls(x.v)}">${esc(x.v)}</span></div><p>${esc(x.note)}</p></div>`)}`:""}
 <div class="sheet-actions">${external(c.url,"Buka Chart",false)}${external(c.conclusion,"Kesimpulan Multi-Timeframe")}<button type="button" class="secondary" data-detail-copy="${esc(c.url)}">Salin Tautan</button></div>
 <p class="muted" style="margin-top:18px;font-size:11px">Sumber: Analisis Teknikal, data Yahoo Finance. Grafik menampilkan tanggal lokal pasar. Garis EMA dan Bollinger yang tidak tersedia di dashboard dihitung dari riwayat harga asli. Untuk edukasi, bukan rekomendasi investasi.</p>`);
}

function filterSheet(){
 const draft={...filters};
 const group=(key,title,opts)=>html`<h3>${title}</h3><div class="chips" data-filter="${key}">${opts.map(([v,l])=>html`<button class="chip" data-value="${v}" aria-pressed="${draft[key]===v}">${l}</button>`)}</div>`;
 openSheet("Filter kartu",
 group("market","Pasar",[["","Semua"],...Object.entries(MARKETS)])+
 group("bias","Bias",[["","Semua"],["Bullish","Bullish"],["Bearish","Bearish"],["Netral","Netral"]])+
 group("type","Tipe",[["","Semua"],["signal","Sinyal"],["guide","Panduan"]])+
 '<p class="muted" style="margin-top:16px;font-size:12px">Pasar dan bias berlaku untuk kartu sinyal. Pilih tab Panduan untuk membaca seluruh materi edukasi.</p><div class="sheet-actions"><button class="secondary" id="resetFilter">Atur ulang</button><button class="primary grow" id="applyFilter">Terapkan</button></div>');
 sheetBody.querySelectorAll("[data-filter]").forEach(g=>g.addEventListener("click",e=>{
  const b=e.target.closest("[data-value]");if(!b)return;
  draft[g.dataset.filter]=b.dataset.value;
  g.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));
 }));
 $("#resetFilter").onclick=()=>{
  Object.assign(draft,{market:"",bias:"",type:""});
  sheetBody.querySelectorAll("[data-filter]").forEach(g=>g.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.value===""))));
 };
 $("#applyFilter").onclick=()=>{
  filters={...draft};
  if(filters.type==="guide"&&tab==="sinyal")tab="panduan";
  if(filters.type==="signal"&&tab==="panduan")tab="sinyal";
  if((filters.market||filters.bias)&&tab==="panduan"&&!filters.type)tab="untukmu";
  closeSheet();buildFeed();toast(view.length+" kartu ditampilkan");
 };
}
function openCard(id){
 closeSheet();
 const i=view.findIndex(c=>c.id===id);
 if(i<0){initialQuery="";tab="untukmu";filters={market:"",bias:"",type:""};buildFeed(id);}
 else go(i,true);
}
function savedSheet(){
 const list=all.filter(c=>saved.has(c.id));
 openSheet("Simpanan ("+list.length+")",list.length?
 '<button class="primary" style="width:100%;margin-bottom:14px" id="playSaved">Gulir semua simpanan</button>'+
 list.map(c=>html`<button class="list-item" data-open="${esc(c.id)}"><span><strong>${esc(c.type==="signal"?c.tick+" · "+c.name:c.title)}</strong><small>${esc(c.type==="signal"?c.market+" · "+c.bias+" · "+date(c.date):"Panduan · "+c.cat)}</small></span><span class="go">›</span></button>`).join(""):
 '<p class="muted">Belum ada kartu tersimpan. Ketuk ♥ Simpan pada kartu sinyal atau panduan untuk menyimpannya di perangkat ini.</p>');
 if(list.length)$("#playSaved").onclick=()=>{closeSheet();tab="saved";filters={market:"",bias:"",type:""};buildFeed();};
 sheetBody.querySelectorAll("[data-open]").forEach(b=>b.onclick=()=>openCard(b.dataset.open));
}
function menuSheet(){
 const links=[
 ["Beranda Koleksi Pustaka","https://charlesskidd.github.io/","Semua situs dalam satu tempat"],
 ["Analisis Teknikal",BASE,"Chart lengkap dan dashboard indikator"],
 ["Esai Scroll","https://charlesskidd.github.io/esai-scroll/","Intisari esai publik"],
 ["Baihe Scroll","https://charlesskidd.github.io/baihe-scroll/","Temukan novel dengan menggulir"],
 ["Baihe Gacha","https://charlesskidd.github.io/baihe-gacha/","Jelajahi koleksi novel"]
 ];
 openSheet("Koleksi Pustaka",links.map(([n,u,d])=>html`<a class="list-item" href="${u}"><span><strong>${n}</strong><small>${d}</small></span><span class="go">↗</span></a>`).join("")+
 html`<h3>Tentang data</h3><p class="muted">Data pasar ${esc(date(meta.dateFrom))} – ${esc(date(meta.dateTo))}. ${meta.signals||0} kartu sinyal dan ${meta.guides||0} panduan. Sumber data: Yahoo Finance melalui Analisis Teknikal. Untuk edukasi, bukan rekomendasi investasi.</p>`);
}
async function copy(c){
 const base=location.protocol==="file:"?"https://charlesskidd.github.io/teknikal-scroll/":location.origin+location.pathname;
 const url=base+"#kartu="+encodeURIComponent(c.id);
 try{
  if(!navigator.clipboard||!window.isSecureContext)throw new Error("fallback");
  await navigator.clipboard.writeText(url);toast("Tautan kartu disalin");return;
 }catch{}
 const ta=document.createElement("textarea");ta.value=url;ta.style.position="fixed";ta.style.opacity="0";
 document.body.appendChild(ta);ta.select();
 let ok=false;try{ok=document.execCommand("copy");}catch{}
 ta.remove();
 if(ok)toast("Tautan kartu disalin");
 else{
  openSheet("Salin tautan",html`<p>Salin tautan kartu berikut:</p><input class="copy-field" readonly value="${esc(url)}" aria-label="Tautan kartu">`);
  sheetBody.querySelector("input").select();
 }
}
function random(){
 if(view.length<2){toast("Hanya ada satu kartu dalam pilihan ini");return;}
 let i=Math.floor(Math.random()*(view.length-1));
 if(i>=current)i++;
 go(i,true);
}
feed.addEventListener("click",e=>{
 const el=e.target.closest(".slide");if(!el)return;
 const c=byId.get(el.dataset.id);if(!c)return;
 const b=e.target.closest("[data-act]");
 if(b){
  const act=b.dataset.act;
  if(act==="save")toggleSave(c);
  if(act==="detail")details(c);
  if(act==="copy")copy(c);
  if(act==="random")random();
  if(act==="chart"){
   const mode=(modes.get(c.id)||"candle")==="candle"?"line":"candle";
   modes.set(c.id,mode);b.textContent=(mode==="candle"?"Candlestick":"Garis")+" ⇄";draw(el,c);
  }
  return;
 }
 const box=e.target.closest(".chart-body");
 if(box&&c.type==="signal"){
  const rect=box.getBoundingClientRect(),svg=box.querySelector("svg");
  const grid=svg&&svg.querySelector(".gridline");
  const right=grid?Number(grid.getAttribute("x2")):rect.width;
  const i=Math.max(0,Math.min(c.candles.length-1,Math.floor((e.clientX-rect.left-3)/(right-3)*c.candles.length)));
  draw(el,c,i);
  const r=c.candles[i];
  el.querySelector(".candle-readout").textContent=date(r[0],true)+" · O "+price(c,r[1])+" H "+price(c,r[2])+" L "+price(c,r[3])+" C "+price(c,r[4]);
 }
});
document.querySelectorAll("[data-tab]").forEach(b=>b.addEventListener("click",()=>{
 tab=b.dataset.tab;
 if(tab==="sinyal"||tab==="panduan")filters.type="";
 buildFeed();
}));
$("#filterBtn").onclick=filterSheet;
$("#savedBtn").onclick=savedSheet;
$("#menuBtn").onclick=menuSheet;
$("#closeSheet").onclick=closeSheet;
overlay.addEventListener("click",e=>{if(e.target===overlay)closeSheet();});
function updateTheme(){
 const light=document.documentElement.dataset.theme==="light";
 const label=light?"Ganti ke mode gelap":"Ganti ke mode terang";
 $("#themeBtn").setAttribute("aria-label",label);$("#themeBtn").title=label;
 $("#themeBtn").innerHTML=light?'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>':'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
 document.querySelector('meta[name="theme-color"]').content=light?"#F8FAFC":"#0B0F17";
}
$("#themeBtn").onclick=()=>{
 const t=document.documentElement.dataset.theme==="light"?"dark":"light";
 document.documentElement.dataset.theme=t;
 try{localStorage.setItem("teknikal-scroll-theme",t);}catch{}
 updateTheme();
};
$("#prevBtn").onclick=()=>go(current-1);
$("#nextBtn").onclick=()=>go(current+1);
document.addEventListener("keydown",e=>{
 if(!overlay.hidden){
  if(e.key==="Escape"){closeSheet();return;}
  if(e.key==="Tab"){
   const items=[...$("#sheet").querySelectorAll('button,a[href],input,[tabindex="0"]')].filter(x=>!x.disabled);
   if(items.length){
    const first=items[0],last=items[items.length-1];
    if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
    else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
   }
  }
  return;
 }
 if(e.altKey||e.ctrlKey||e.metaKey)return;
 if(["INPUT","TEXTAREA","SELECT"].includes(document.activeElement.tagName))return;
 if(["ArrowDown","ArrowRight","PageDown","j"].includes(e.key)){e.preventDefault();go(current+1);}
 else if(["ArrowUp","ArrowLeft","PageUp","k"].includes(e.key)){e.preventDefault();go(current-1);}
 else if(e.key==="Home"){e.preventDefault();go(0,true);}
 else if(e.key==="End"){e.preventDefault();go(view.length-1,true);}
});
let resizeTimer;
window.addEventListener("resize",()=>{
 clearTimeout(resizeTimer);
 resizeTimer=setTimeout(()=>{
  feed.scrollTop=current*feed.clientHeight;
  feed.querySelectorAll(".slide[data-rendered]").forEach(el=>{
   const c=byId.get(el.dataset.id);if(c&&c.type==="signal")draw(el,c);
  });
 },120);
});
function fromHash(){
 const m=location.hash.match(/^#kartu=(.+)$/);
 if(!m)return;
 try{const id=decodeURIComponent(m[1]);if(byId.has(id))openCard(id);}catch{}
}
window.addEventListener("hashchange",fromHash);
async function init(){
 updateTheme();
 try{
  const res=await fetch("data/cards.json",{cache:"no-cache"});
  if(!res.ok)throw new Error("HTTP "+res.status);
  const data=await res.json();
  all=data.cards;meta=data.meta;byId=new Map(all.map(c=>[c.id,c]));
  $("#desktopMeta").textContent="Data "+date(meta.dateFrom)+" – "+date(meta.dateTo)+" · "+meta.signals+" sinyal · "+meta.guides+" panduan";
  updateSaved();buildFeed();fromHash();
 }catch(err){
  console.error(err);
  feed.innerHTML='<div class="state"><h2>Data belum dapat dimuat</h2><p>Periksa koneksi lalu coba muat ulang halaman.</p><button class="primary" onclick="location.reload()">Muat ulang</button></div>';
 }
}
init();

document.addEventListener('click',async function(e){
 const b=e.target.closest&&e.target.closest('[data-detail-copy]');
 if(!b)return;
 const url=b.getAttribute('data-detail-copy');
 let ok=false;
 try{await navigator.clipboard.writeText(url);ok=true;}catch(err){
  const ta=document.createElement('textarea');ta.value=url;ta.setAttribute('readonly','');ta.style.cssText='position:fixed;opacity:0;top:0;left:0';
  document.body.appendChild(ta);ta.select();try{ok=document.execCommand('copy');}catch(_){}ta.remove();
 }
 toast(ok?'Tautan disalin':'Gagal menyalin tautan');
});
})();
