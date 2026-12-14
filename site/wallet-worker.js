'use strict';
// The CSV order binds the metrics to the active rows. Verify both inputs before joining.
const N = 2038331, size = 25;
const archive = ['SBT-balances.zip',87052397,'8abd9f7bb16b4693692d735849ee6a7514b5fb452d8ae7d11c2cc1d3eeef4387'];
const metrics = ['SBT-metrics.gz',1427261,'b2148cb3c23d0ed0e930afe11e12e50c2c7b0278374c66bcfeda577c75eaf849'];
const utf = new TextDecoder(), encode = new TextEncoder();
let loaded = 0, active = 0, historyCount = 0;
let addresses, balance, collections, chain, annual, annualIndex, order, orderBy;
let selection, selected = 0, last;
const exact = new Map();
const cacheName = 'sbt-research-wallets-v1';

async function verifiedBytes(response, [file, length, digest]) {
  if (!response.ok) throw Error(file + ' · HTTP ' + response.status);
  const out = new Uint8Array(length);
  let pos = 0;
  const reader = response.body.getReader();
  for (;;) {
    const {done, value} = await reader.read();
    if (done) break;
    out.set(value, pos);
    pos += value.length;
    loaded += value.length;
    postMessage({progress: Math.floor(80 * loaded / (metrics[1] + archive[1]))});
  }
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', out));
  if (pos !== length || Array.from(hash,b=>b.toString(16).padStart(2,'0')).join('') !== digest)
    throw Error(file + ' · SHA-256');
  return out;
}
// A page visit may restore verified files, but only an explicit click can fetch them.
async function input(spec, cache, restoreOnly) {
  const url = '../final/' + spec[0];
  const before = loaded;
  if (cache) {
    try {
      const saved = await cache.match(url);
      if (saved && saved.headers.get('X-Snapshot') === spec[2]) {
        return await verifiedBytes(saved, spec);
      }
    } catch {
      // Read failures and damaged entries are cache misses.
      loaded = before;
    }
  }
  if (restoreOnly) return null;
  const bytes = await verifiedBytes(await fetch(url), spec);
  if (cache) {
    try {
      await cache.put(url, new Response(bytes, {headers:{'X-Snapshot':spec[2]}}));
    } catch {
      // Storage can be full or unavailable in private browsing. Keep the current session usable.
    }
  }
  return bytes;
}
function member(zip) {
  const v = new DataView(zip.buffer);
  for (let pos=0; v.getUint32(pos,true)===0x04034b50;) {
    const len=v.getUint32(pos+18,true), n=v.getUint16(pos+26,true);
    const start=pos+30+n+v.getUint16(pos+28,true);
    if (utf.decode(zip.subarray(pos+30,pos+30+n))==='csbt-balances.csv')
      return zip.subarray(start,start+len);
    pos=start+len;
  }
  throw Error('csbt-balances.csv');
}
async function load(restoreOnly) {
  let cache;
  try {
    cache = await self.caches.open(cacheName);
  } catch {
    // Storage can be disabled by the browser.
  }
  const compressed = await input(metrics, cache, restoreOnly);
  if (!compressed) return false;
  const zip = await input(archive, cache, restoreOnly);
  if (!zip) return false;
  const bytes = await new Response(new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  collections = new Uint16Array(bytes,0,N);
  chain = new Uint16Array(bytes,N*2,N);
  annual = JSON.parse(utf.decode(new Uint8Array(bytes,N*4)));
  annualIndex = new Uint32Array(N);
  for (const row of annual) annualIndex[row[0]] = ++historyCount;
  addresses = new Uint8Array(N*48);
  balance = new Float64Array(N);
  const stream = new Blob([member(zip)]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
  const reader=stream.getReader();
  let rest='';
  function parse(line) {
    if (line.slice(48,56)!==',active,') return;
    const val=line.slice(56).trim();
    const nanos=Number(val);
    if (!Number.isSafeInteger(nanos)) exact.set(active,val);
    balance[active]=nanos;
    encode.encodeInto(line.slice(0,48),addresses.subarray(active*48,active*48+48));
    if (++active%100000===0) postMessage({progress:80+Math.floor(17*active/N)});
  }
  for (;;) {
    const {value,done}=await reader.read();
    if (done) break;
    const lines=(rest+utf.decode(value)).split('\n');
    rest=lines.pop();
    for (const line of lines) parse(line);
  }
  if (rest) parse(rest);
  if (active!==N || historyCount!==60845) throw Error('CSV · '+active);
  order=new Uint32Array(N);
  selection=new Uint32Array(N);
  for(let i=0;i<N;i++) order[i]=i;
  postMessage({progress:98});
  return true;
}
function coin(n) {
  if (n===null) return '';
  const s=String(n).padStart(10,'0');
  const frac=s.slice(-9).replace(/0+$/,'');
  return s.slice(0,-9)+(frac ? '.'+frac : '');
}
function record(i) {
  const row=annual[annualIndex[i]-1];
  return [utf.decode(addresses.subarray(i*48,i*48+48)),coin(exact.get(i) ?? balance[i]),collections[i],chain[i]&32767,
    row?coin(row[1]):'',row?.[2]??'',row?.[3]??'',row?.[4]??''];
}
function filter(q) {
  const {key,desc,limits}=q;
  if (orderBy!==key+':'+desc) {
    const value=key===0 ? i=>balance[i] : key===1 ? i=>collections[i] : key===2 ? i=>(chain[i]&32767) :
      i=>annualIndex[i] ? annual[annualIndex[i]-1][key-2] : (desc ? -1 : Infinity);
    if (key>=3) {
      // Annual histories are sparse. Sort the known rows and append missing values last.
      const ids = Uint32Array.from(annual,r=>r[0]);
      ids.sort((a,b)=>(desc ? value(b)-value(a) : value(a)-value(b)) || a-b);
      order.set(ids);
      let p=historyCount;
      for (let i=0;i<N;i++) if (!annualIndex[i]) order[p++]=i;
    } else {
      order.sort((a,b)=>(desc ? value(b)-value(a) : value(a)-value(b)) || a-b);
    }
    orderBy=key+':'+desc;
  }
  const [bal,col,oc,vol,ops,days,peers]=limits;
  const year=q.known || vol>0 || ops>0 || days>0 || peers>0;
  const minBal=Math.round(bal*1e9),minVol=Math.round(vol*1e9);
  selected=0;
  let comparable=0, universe=0;
  for (const i of order) {
    if (!(q.csbt && (chain[i]&32768)) && !(q.sbt && (chain[i]&32767))) continue;
    if (!year || annualIndex[i]) universe++;
    if ((bal && balance[i]<=minBal) || collections[i]<col || (chain[i]&32767)<oc) continue;
    if (annualIndex[i]) comparable++;
    if (year) {
      const r=annual[annualIndex[i]-1];
      if (!r || (vol && r[1]<=minVol) || r[2]<ops || r[3]<days || r[4]<peers) continue;
    }
    selection[selected++]=i;
  }
  last={selected,comparable,year,universe,revision:q.revision};
  page(0);
}
function page(offset) {
  postMessage({...last,offset,rows:Array.from(selection.subarray(offset,Math.min(selected,offset+size)),record)});
}
function exportRows() {
  const blobs=['\ufeffaddress,balance_gram,registry_collections,onchain_collections,outgoing_ton,transactions,active_days,recipients,period_utc,balance_date,csbt_estimated,onchain_sbt\r\n'];
  for (let i=0;i<selected;i+=10000) {
    let chunk='';
    for (let j=i;j<Math.min(selected,i+10000);j++) {
      const idx=selection[j];
      chunk+=record(idx).join(',')+','+(annualIndex[idx]?'2025-12-12/2026-12-11':'')+',2026-12-14,'+Number(!!(chain[idx]&32768))+','+Number(!!(chain[idx]&32767))+'\r\n';
    }
    blobs.push(new Blob([chunk]));
    postMessage({exported:Math.min(i+10000,selected)});
  }
  postMessage({csv:new Blob(blobs,{type:'text/csv;charset=utf-8'})});
}
onmessage=async ({data})=>{
  try {
    if (data.load && !await load(data.restoreOnly)) {
      postMessage({miss:true});
      return;
    }
    if(data.query) filter(data.query);
    if(data.page!==undefined) page(data.page);
    if(data.csv) exportRows();
  } catch(e) { postMessage({error:e.message}); }
};
