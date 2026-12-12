let passed=0;
for(const m of D.groups){
 selectGroup(m.id);
 if ($('network').querySelectorAll('rect').length!==m.n)throw Error('lost node '+m.id)
 if ($('network').innerHTML.includes('NaN'))throw Error('invalid layout '+m.id)
 for(let k=0;k<links.length;++k){choose(k);if(!$('detail').innerText.includes(links[k].sender.toString())||!$('detail').innerText.includes('Исходящих'))throw Error('wrong address');passed++}
}
$('filter').value='checked';menu();
if($('list').children.length!==27)throw Error('filter');
$('search').value='66992';menu();
if(current!==3)throw Error('search');
$('language').click();if($('filter').value!=='checked')throw Error('switch');
$('search').value='';menu();selectGroup(1);choose(18);$('description').querySelector('button').click();if(index!==0)throw Error('shortcut');
console.log('CHECK',passed,$('network').querySelectorAll('rect').length,document.body.scrollWidth,$('count').innerText)
