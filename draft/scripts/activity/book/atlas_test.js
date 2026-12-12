(async()=>{
 let passed=0;
 for(let f of ['primary','extra','merge','all','nets']){$('filter').value=f;menu();console.log(f,$('list').children.length)}
 for(const m of D.groups){
 selectGroup(m.id);if ($('network').querySelectorAll('rect').length!==m.n || $('network').innerHTML.includes('NaN'))throw Error('map '+m.id);
 for(let k=0;k<links.length;k++){choose(k);if(!$('detail').textContent.includes(links[k].sender.toString()))throw Error('bad tx');passed++}
 }
 selectGroup(3);$('language').click();play();stop();
 console.log('checked',passed,document.body.scrollWidth);
 await lookup(66992);console.log('loaded',db.reg.length,db.catalog.length,db.moves.length,db.reg.slice(1).reduce((s,r)=>s+r[3].length,0),$('card').innerText.slice(0,160));
 await lookup(M[35066].address);console.log('raw',$('card').innerText.slice(0,35))
 await lookup(1);console.log('largest',$('card').innerText.slice(0,36))
})().catch(e=>console.error('FAIL',e.message))
