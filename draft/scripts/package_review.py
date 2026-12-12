import csv, duckdb, zipfile, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
db=duckdb.connect()
db.read_parquet(str(ROOT/'items.parquet')).create_view('t')
db.read_csv(str(ROOT/'mint_samples.csv')).create_view('samples')
db.read_csv(str(ROOT/'payouts.csv')).create_view('payments')
db.read_csv(str(ROOT/'junior_pilot.csv')).create_view('junior')
db.read_csv(str(ROOT/'collections.csv')).create_view('catalog')
def one(sql):
    return db.sql(sql).fetchone()[0]
def num(n):return f'{n:,}'.replace(',',' ')
def ton(n):return f'{n:,.3f}'.replace(',',' ').replace('.',',')
rows=list(csv.DictReader((ROOT/'cohorts.csv').open()))
def r(metric,lo,col='wallets'):
    return int(next(x[col] for x in rows if x['metric']==metric and x['from_inclusive']==str(lo) and not x['to_inclusive']))
n=r('society_items',50)
badges=r('society_items',50,'units')
assert one('select count(*) from payments')==1742
assert one('select count(distinct wallet) from payments')==1737
assert one('select count(*) from junior where junior_pilot>0 and sent_ton>0')==1732
assert one('select count(*) from samples where sender_is_owner and direct_to_collection and sent_nanoton=85000000')==54
assert one("select count(*) from samples where cohort like '0:%' and not sender_is_owner")==14
assert one("select count(distinct address) from t")==one("select count(*) from t")
assert one("select count(*) from t where scope='society' and wallet is not null")==r('society_items',1,'units')
assert one('select count(*) from catalog where issued>0')==one('select count(distinct collection_address) from t')
notes=f"""# TON Society, TON ID и The Open League
Срез по 11 декабря 2026 года включительно, UTC. Расчёт по публичным данным.

## Возможный бюджет
Основная выборка — {num(r('society_items',1,'units'))} отдельных токена с владельцем, {num(r('society_items',1))} адресов, {one("select count(distinct collection_address) from t where scope='society'")} коллекций с токенами в архиве. Из них у {n} адресов есть 50 и более токенов, у {r('society_items',100)} — 100 и более, у {r('society_items',200)} — 200 и более. Группы вложены. Если считать разные коллекции, порог 50 проходят {r('society_collections',50)} адресов. Всего у группы 50+ есть {num(badges)} токенов, из её адресов {r('society_items',50,'junior_wallets')} также имеют Junior Pilot.

* По 10 TON каждому адресу с 50+ получится {num(n*10)} TON. Это пример по размеру одного перевода пилота. Критерий 50+ выбран для сценария и не входил в условия пилота.
* Если компенсировать отправленные при выпуске суммы по 0,085 TON за каждый из этих бейджей, получится {ton(badges*0.085)} TON. С мая 2024 по июль 2026 для каждого месяца выбраны два выпуска с наименьшими значениями MD5 адреса токена. В 54 из 54 трасс отправитель совпал с владельцем и передал контракту коллекции 0,085 TON. Не учитываются прочие комиссии, возвраты и чужие расходы. Проверены отдельные транзакции, сумма для всей группы модельная. В 14 выпусках пилотных токенов отправителем был другой адрес.
* Сценарии альтернативные. Ни один не устанавливает задолженность, курс SBT, количество XP или требования участников чата. Адрес может быть контрактом. У одного человека может быть несколько адресов. Сопоставления с аккаунтами Telegram нет.

## Проверка Junior Pilot
Из семи пилотных коллекций выделена Junior Pilot. 1 746 токенов, 1 732 адреса. На всех 1 732 адресах есть хотя бы одно совпадение с переводом из двух раздач. Из них 1 729 получили по одному переводу, 3 — по два. Суммарно на эти адреса отправлено 17 350 TON. Ещё 7 переводов на 5 адресов без совпадения на 70 TON.
22 марта 2024 — 1 619 исходящих сообщений по 10 TON. 28 марта — ещё 123. В сумме 17 420 TON на 1 737 уникальных адресов. Учтены успешные отправляющие транзакции и исходящие сообщения с точным текстом Thank You Open League Believers. Повторные адреса сохранены. Нет проверки каждой входящей транзакции адресата. Сравнение по всему периоду, часть бейджей появилась после первой выплаты. Даты и хеши в payouts.csv. В публикации от 22 марта указано 16 222 TON, на 32 TON больше найденной первой партии. Причина разницы неизвестна.

## Что входит
В архиве AWS взяты все {len(json.loads((ROOT/'nft_items.json').read_text()))} файлов nft_items с 07.02.2022 по 11.12.2026. Контракты сверены с двумя адресами владельцев коллекций через TON Center. В society попали URI society.ton.org и id.ton.org с проверкой кода коллекции в URI и индекса предмета. В pilot входят семь контрактов cdn.joincommunity.xyz, в legacy — ранние sbt-bot-minter того же издателя. Для обоих старых наборов количество токенов сверено с next_item_index каждого контракта. Тестовый домен исключён. Значение -1 в next_index коллекций cSBT не сообщает объём выпуска.
По адресу токена выбрана последняя найденная запись с соответствующим URI по lt. Отсутствующий и нулевой владелец исключены из расчётов по адресам. В расширенной выборке с pilot и legacy всего {num(r('total_items',1))} адресов, {num(r('total_items',50))} с 50+. Смешивать эти серии для расчёта цены выпуска нельзя.

В статистике сезона 6 указано около 1,8 млн Normie и 217,7 тыс. Degen. В этом архиве найдено {num(one("select issued from catalog where name='Normie Airdrop'"))} и {num(one("select issued from catalog where name='Degen Airdrop'"))} отдельных токенов соответственно. Сжатые cSBT без отдельного контракта не учтены. Экстраполировать эти пропорции на все серии или активные адреса нельзя. Реестр XP в архиве отсутствует.

## Файлы
* report.html — локальный калькулятор. Можно изменить порог и сумму на адрес.
* wallets.csv.gz — все адреса. active.csv — адреса с 50 и более бейджами в основной выборке (society_items >= 50). Временные поля с суффиксом ts — Unix-секунды.
* cohorts.csv — группы адресов по выбранному показателю. Пустая верхняя граница означает «и более».
* collections.csv — каталог с именами, ссылками и счётчиками. Нулевой issued означает отсутствие наблюдений в выгрузке.
* junior_pilot.csv — объединение держателей и получателей. payouts.csv — переводы в нанотонах. mint_samples.csv — выборка выпусков, root_tx и mint_tx можно открыть на https://tonviewer.com/transaction/ с хешем в конце пути.
* items.parquet — отдельные токены, URI, исходные владельцы и последние наблюдения. first_seen и last_seen — Unix-секунды, last_lt — логическое время TON.
* Для пересчёта из готовых файлов запустите python analysis_sbt.py и python report.py с DuckDB 1.5.6 и requests. Для полной повторной загрузки в отдельной папке нужны манифест nft_items.json, скрипты и свободные 14 ГБ. Команды — python download.py nft_items 2022-01-01 2026-12-11 12, python extract.py, python analysis_sbt.py. Дополнительные скрипты catalog.py, collections_check.py, payouts.py и sample_mints.py обращаются к публичным сервисам. Результаты последующих запросов могут измениться.

## Источники
* https://github.com/ton-studio/ton-etl/blob/main/datalake/README.md
* https://docs.ton.org/ecosystem/api/toncenter/v3/overview
* https://tonviewer.com/EQCp6YF2tTY9C0qeuACuncDrSzUPVCFTKWhTWam-sVwtW_Vi
* https://tonviewer.com/0:e468b2af13caa08cbbe6948ca75084bcde34a8ae381bb774b83647952aa02baa
* https://t.me/s/toncoin/1190
* https://gramnews.org/ton-blog/the-open-league-pilot-season-is-now-live
* https://gramnews.org/ton-blog/open-league-season-6-recap
* https://github.com/ton-society/the-open-league/blob/main/backends/sbt_enrollment.py
"""
(ROOT/'README.md').write_text(notes,'utf8')
names=['README.md','report.html','wallets.csv.gz','active.csv','cohorts.csv','collections.csv','junior_pilot.csv','payouts.csv','mint_samples.csv','items.parquet','metadata.json','catalog.json','nft_items.json','analysis_sbt.py','catalog.py','collections_check.py','download.py','extract.py','payouts.py','sample_mints.py','report.py','package_review.py']
with zipfile.ZipFile(ROOT/'sbt-review.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for name in names: z.write(ROOT/name,name)
    z.writestr('SHA256SUMS.txt',''.join(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()+'  '+name+'\n' for name in names))
with zipfile.ZipFile(ROOT/'sbt-review.zip') as z:
    assert z.testzip() is None
print(notes[:890],(ROOT/'sbt-review.zip').stat().st_size)
