import csv, json, sys
from datetime import datetime,timezone
from pathlib import Path
root=Path(__file__).resolve().parent
folder=root.parent/('preview' if '--partial' in sys.argv else 'results')
labels={'both':'До и после','before_only':'Только до','after_only':'Только после','between_only':'В период сбора','sbt_mints_only':'Только SBT','sbt_and_nft_mints':'SBT и другие NFT','unverified_address':'Нет истории','mint_unverified':'Неясный выпуск','pending_check':'Нужна проверка','no_outgoing':'Нет исходящих','no_matching_mint':'Выпуск не найден','self_transfer_review':'Перевод себе'}
def dt(s):
    if not s:return None
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()/86400 +25569
data=[]
with (folder/'all_wallets.csv').open(encoding='utf-8-sig') as inp:
    for r in csv.DictReader(inp):
        data.append([r['wallet'],int(r['sbt']),labels[r['group']],{'0':'Нет','1':'Да','':'Н/Д'}[r['before']],{'0':'Нет','1':'Да','':'Н/Д'}[r['after']],r['other_tx_band'] or 'Н/Д',dt(r['first_sbt_utc']),dt(r['last_sbt_utc']),dt(r['example_before_utc']),dt(r['example_after_utc']),r['matching_mint_tx'],int(r['only_collectibles']),int(r['extra_calls_excl_activation'] or 0)])
(root/'records.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),'utf8')
