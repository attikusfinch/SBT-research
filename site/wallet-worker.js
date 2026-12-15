'use strict';
// The CSV order binds the metrics to the active rows. Verify all inputs before joining.
const N = 2038331, size = 25;
const archive = ['SBT-balances.zip',87052397,'8abd9f7bb16b4693692d735849ee6a7514b5fb452d8ae7d11c2cc1d3eeef4387'];
const metrics = ['SBT-metrics.gz',1427261,'b2148cb3c23d0ed0e930afe11e12e50c2c7b0278374c66bcfeda577c75eaf849'];
const activity = ['SBT-history.gz',47666219,'5080535dae3b79eb981feccc856f6696d5a9d1cb98ad500cde0a90b5c0d8db41'];
const states = ['SBT-walletStates.gz',80391188,'c361190959259177add251c2b859d7420eacc3948fa873f1e9ee8972f2fce155'];
const files = [metrics,archive,states,activity];
const totalBytes = files.reduce((sum,spec)=>sum+spec[1],0);
const kinds = ['', 'wallet v3 r1','wallet v3 r2','wallet v4 r1','wallet v4 r2','wallet v5 beta','wallet v5 r1'];
let lt, seq, kind, stamp, hashes;
const utf = new TextDecoder(), encode = new TextEncoder();
let loaded = 0, active = 0, historyCount = 0;
let addresses, balance, collections, chain, annual, annualIndex, order, orderBy;
let outflow, inflow, tx, first, activated, latest, activeDays, rowIndex, year;
let selection, selected = 0, last;
const exact = new Map();
const cacheName = 'sbt-research-wallets-v2';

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
    postMessage({progress: Math.floor(80 * loaded / totalBytes)});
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
  if (restoreOnly) {
    let missing=spec[1];
    for (const other of files.slice(files.indexOf(spec)+1)) {
      const saved=await cache?.match('../final/'+other[0]).catch(()=>null);
      if (saved?.headers.get('X-Snapshot')!==other[2]) missing+=other[1];
    }
    postMessage({miss:true,missing});
    return null;
  }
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
  const supplement = await input(states, cache, restoreOnly);
  if (!supplement) return false;
  const extra = await input(activity, cache, restoreOnly);
  if (!extra) return false;
  const bytes = await new Response(new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  collections = new Uint16Array(bytes,0,N);
  chain = new Uint16Array(bytes,N*2,N);
  annual = JSON.parse(utf.decode(new Uint8Array(bytes,N*4)));
  annualIndex = new Uint32Array(N);
  for (const row of annual) {
    annualIndex[row[0]] = ++historyCount;
    row[1] = coin(row[1]);
    row.length = 4;
  }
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
  await applyStates(supplement);
  await applyHistory(extra);
  order=new Uint32Array(N);
  selection=new Uint32Array(N);
  for(let i=0;i<N;i++) order[i]=i;
  postMessage({progress:98});
  return true;
}
// Columnar format from build_history.py. Keep monetary values in integer
// nanoTON, including addresses whose totals exceed the safe integer range.
async function applyHistory(compressed) {
  const reader=new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip')).getReader();
  const buffer=new Uint8Array(34*N);
  let pos=0;
  for (;;) {
    const {value,done}=await reader.read();
    if (done) break;
    buffer.set(value,pos);
    pos+=value.length;
  }
  if (pos!==buffer.length) throw Error(activity[0]);
  const data=buffer.buffer;
  outflow=new BigUint64Array(data,0,N);
  inflow=new BigUint64Array(data,8*N,N);
  tx=new Uint32Array(data,16*N,N);
  first=new Uint32Array(data,20*N,N);
  activated=new Uint32Array(data,24*N,N);
  latest=new Uint32Array(data,28*N,N);
  activeDays=new Uint16Array(data,32*N,N);
}
function iso(stamp) {
  return stamp ? new Date(stamp*1000).toISOString().replace('.000Z','Z') : '';
}
// Column offsets and sentinels mirror build_wallet_states.py. Only 6,698 balances changed.
async function applyStates(compressed) {
  const stream=new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'));
  const data=await new Response(stream).arrayBuffer();
  lt=new Float64Array(data,0,N);
  seq=new Uint32Array(data,8*N,N);
  kind=new Uint8Array(data,12*N,N);
  stamp=new Uint8Array(data,13*N,N);
  hashes=new Uint8Array(data,14*N,32*N);
  const changes=new DataView(data,46*N);
  for (let j=0;j<changes.byteLength;j+=16) {
    const i=Number(changes.getBigUint64(j,true)), value=changes.getBigUint64(j+8,true);
    balance[i]=Number(value);
    if (Number.isSafeInteger(balance[i])) exact.delete(i);
    else exact.set(i,String(value));
  }
}
function hashAt(i) {
  return lt[i] ? btoa(String.fromCharCode(...hashes.subarray(i*32,i*32+32))) : '';
}
const times=Array.from({length:133},(_,i)=>i ? new Date(Date.UTC(2026,11,14,18,3,34+i)).toISOString().replace('.000Z','Z') : '');
function coin(n) {
  if (n===null) return '';
  const s=String(n).padStart(10,'0');
  const frac=s.slice(-9).replace(/0+$/,'');
  return s.slice(0,-9)+(frac ? '.'+frac : '');
}
function record(i, forCSV=false) {
  const row=[utf.decode(addresses.subarray(i*48,i*48+48)),coin(exact.get(i) ?? balance[i]),
    seq[i] ? seq[i]-1 : '',kinds[kind[i]]];
  if (forCSV) row.push(lt[i]||'');
  row.push(collections[i],chain[i]&32767);
  if (year) {
    const r=annual[annualIndex[i]-1];
    row.push(r?.[2]??'',r?.[3]??'');
  } else if (tx[i]) {
    row.push(coin(outflow[i]+inflow[i]),tx[i],activeDays[i]);
  } else row.push('','','');
  return row;
}
// Compare the full 48-byte displayed addresses without decoding millions of strings.
function compareAddress(a,b) {
  const start=a*48, other=b*48;
  for (let i=0;i<48;i++) {
    const delta=addresses[start+i]-addresses[other+i];
    if (delta) return delta;
  }
  return a-b;
}
function addressMatches(i,needle) {
  if (!needle.length) return true;
  if (needle.length>48) return false;
  const start=i*48;
  for (let s=0;s<=48-needle.length;s++) {
    let ok=true;
    for (let j=0;j<needle.length;j++) if (addresses[start+s+j]!==needle[j]) { ok=false; break; }
    if (ok) return true;
  }
  return false;
}
function filter(q) {
  const {key,desc,limits}=q;
  year=q.year;
  rowIndex=year ? annualIndex : tx;
  const sortKey=[year,key,desc].join(':');
  if (orderBy!==sortKey) {
    const snapshot=[balance,seq,kind,collections,chain];
    const value=key===4 ? i=>chain[i]&32767 : key<5 ? i=>snapshot[key][i] :
      i=>Number(annual[annualIndex[i]-1][key-3]);
    if (key===-1) {
      order.sort(desc ? (a,b)=>compareAddress(b,a) : compareAddress);
    } else if (key===(year ? 7 : 8)) {
      order.sort((a,b)=>{
        if (!first[a] || !first[b]) return Number(!first[a])-Number(!first[b]) || a-b;
        const diff=first[a]-first[b];
        return diff ? (desc?-diff:diff) : a-b;
      });
    } else if (key>=1 && key<=2) {
      // Missing states sort last. A real seqno of zero is encoded as one.
      const column=snapshot[key];
      order.sort((a,b)=>Number(!column[a])-Number(!column[b]) ||
        (desc ? column[b]-column[a] : column[a]-column[b]) || a-b);
    } else if (key>=5 && !year) {
      const amounts=i=>outflow[i]+inflow[i];
      const values=key===6 ? tx : key===7 ? activeDays : new Float64Array(N);
      if (values instanceof Float64Array) {
        for (let i=0;i<N;i++) values[i]=Number(amounts(i));
      }
      const direction=desc ? -1 : 1;
      order.sort((a,b)=>{
        if (!tx[a] || !tx[b]) return Number(!tx[a])-Number(!tx[b]) || a-b;
        const diff=values[a]-values[b];
        if (diff) return direction*diff;
        if (values[a]>Number.MAX_SAFE_INTEGER) return direction*Number(amounts(a)-amounts(b)) || a-b;
        return a-b;
      });
    } else if (key>=5) {
      // Keep missing activity last in both directions.
      const ids = Uint32Array.from(annual,r=>r[0]);
      ids.sort((a,b)=>(desc ? value(b)-value(a) : value(a)-value(b)) || a-b);
      order.set(ids);
      let p=ids.length;
      for (let i=0;i<N;i++) if (!rowIndex[i]) order[p++]=i;
    } else {
      order.sort((a,b)=>(desc ? value(b)-value(a) : value(a)-value(b)) || a-b);
    }
    orderBy=sortKey;
  }
  const [bal,minSeq,,col,oc,activityA,activityB,activityC]=limits;
  const vol=year?0:activityA, ops=year?activityA:activityB, days=year?activityB:activityC;
  const requireActivity=q.known || limits.slice(5).some(n=>n>0);
  const minBal=Math.round(bal*1e9);
  const minVol=BigInt(Math.round(vol*1e9));
  const needle=encode.encode(q.search||'');
  selected=0;
  let comparable=0, universe=0, collectionsTotal=0;
  for (const i of order) {
    if (!(q.csbt && (chain[i]&32768)) && !(q.sbt && (chain[i]&32767))) continue;
    if (requireActivity && !rowIndex[i]) continue;
    universe++;
    if (!addressMatches(i,needle)) continue;
    if (minSeq && seq[i]<=minSeq) continue;
    if (q.kind==='known' && !seq[i]) continue;
    if (q.kind==='unknown' && (!stamp[i] || kind[i])) continue;
    if (q.kind==='outside' && stamp[i]) continue;
    if (q.kind>0 && kind[i]!==Number(q.kind)) continue;
    if ((bal && balance[i]<=minBal) || collections[i]<col || (chain[i]&32767)<oc) continue;
    if (requireActivity && year) {
      const r=annual[annualIndex[i]-1];
      if (r[2]<ops || r[3]<days) continue;
    } else if (requireActivity) {
      if (tx[i]<ops || activeDays[i]<days ||
          (vol && outflow[i]+inflow[i]<=minVol)) continue;
    }
    if (rowIndex[i]) comparable++;
    collectionsTotal+=collections[i]+(chain[i]&32767);
    selection[selected++]=i;
  }
  last={selected,comparable,year,universe,collectionsTotal,revision:q.revision};
  page(0);
}
function page(offset) {
  postMessage({...last,offset,rows:Array.from(selection.subarray(offset,Math.min(selected,offset+size)),i=>({
    cells:record(i),observed:times[stamp[i]],firstTx:first[i] ? iso(first[i]).slice(0,10) : '',
    dates:!year && activated[i] ? [first[i],activated[i],latest[i]].map(iso) : null
  }))});
}
function exportRows() {
  const columns=year ? 'transactions,active_days' :
    'volume_ton,transactions,active_days';
  const blobs=['\ufeffaddress,balance_gram,seqno,wallet_type,last_transaction_lt,registry_collections,onchain_collections,'+
    columns+',period_utc,balance_date,csbt_estimated,onchain_sbt,status,is_wallet,last_transaction_hash,observed_at_utc,balance_nanoton'+
    (year?'':',activity_source,first_tx_utc,activation_utc,last_tx_utc')+'\r\n'];
  const period=year?'2025-12-12/2026-12-11':'all_history';
  for (let i=0;i<selected;i+=10000) {
    let chunk='';
    for (let j=i;j<Math.min(selected,i+10000);j++) {
      const idx=selection[j];
      chunk+=record(idx,true).join(',')+','+(rowIndex[idx]?period:'')+',2026-12-14,'+Number(!!(chain[idx]&32768))+','+Number(!!(chain[idx]&32767))+
        ',active,'+(stamp[idx]?Number(!!kind[idx]):'')+','+hashAt(idx)+','+times[stamp[idx]]+','+
        (exact.get(idx) ?? balance[idx]);
      if (!year) {
        const source=activated[idx]?'toncenter_v3':first[idx]?'cohort_first_tx':tx[idx]?'cohort_tsv':'';
        chunk+=','+[source,iso(first[idx]),iso(activated[idx]),iso(latest[idx])].join(',');
      }
      chunk+='\r\n';
    }
    blobs.push(new Blob([chunk]));
    postMessage({exported:Math.min(i+10000,selected)});
  }
  postMessage({csv:new Blob(blobs,{type:'text/csv;charset=utf-8'})});
}
onmessage=async ({data})=>{
  try {
    if (data.load && !await load(data.restoreOnly)) return;
    if(data.query) filter(data.query);
    if(data.page!==undefined) page(data.page);
    if(data.csv) exportRows();
  } catch(e) { postMessage({error:e.message}); }
};
