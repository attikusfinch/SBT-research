# TON SBT · скрипты исследования

Срез по 11 декабря 2026 года, UTC. [Готовые отчёты, таблицы и карта](../) находятся на уровень выше. Код охватывает загрузку архива, сверку выплат, активность кошельков, поиск цепочек, проверку пополнений и сборку отчётов.

В основной выборке 226 432 бейджа с известным владельцем на 78 277 адресах. Учтены отдельные контракты из TON ETL. Полный реестр сжатых cSBT и данные о начислениях XP в архиве отсутствуют. Скрипты не определяют личность владельца или факт автоматизации.

## Подготовка

Команды ниже выполняются из `draft/scripts`. Для исходной сборки использовался Python 3.10. Установите зависимости в отдельное окружение. На Windows удобно включить UTF-8 через `$env:PYTHONUTF8 = '1'`. Для превью PDF можно установить Poppler и добавить `pdftoppm` в PATH.

```sh
python -m pip install -r requirements.txt
```

Ключи и локальные базы не входят в репозиторий. Основной сборщик читает ключ TON Center из файла, путь к которому задан переменной `TC_FILE`. Храните файл за пределами репозитория. В нём должна быть одна строка с ключом. В PowerShell можно задать путь так.

```powershell
$env:TC_FILE = Join-Path $HOME '.config/toncenter.key'
$env:TC_RPS = '19'
```

Выберите частоту в пределах своего тарифа. Без ключа сборщик ограничивает скорость одним запросом в секунду. Скрипты, обращающиеся к публичным API без ключа, имеют собственные паузы. Полный сбор требует много запросов и десятков гигабайт трафика. Включённый в Git манифест `nft_items.json` содержит только публичные пути AWS и размеры 2 719 файлов.

В коде остались проверки чисел из исходного среза. Не используйте `python -O`, он отключает эти проверки. Повторный запрос текущих метаданных, меток сервисов и состояния кошельков может дать другие результаты. При расхождении проверьте входные данные и дату среза.

## 1. Контракты, держатели и выплаты

```sh
python collections_check.py
python catalog.py
python download.py nft_items 2022-01-01 2026-12-11 12
python extract.py
python payouts.py
python analysis_sbt.py
python sample_mints.py
python check_csbt.py
```

`collections_check.py` запрашивает стартовые коллекции через TonAPI. `catalog.py` читает каталоги двух издателей в TON Center. Из [архива TON ETL](https://github.com/ton-studio/ton-etl/blob/main/datalake/README.md) выбираются полные месячные выгрузки. При обрыве повторите загрузку и извлечение. `analysis_sbt.py` создаёт `items.parquet` и агрегаты. `payouts.py` ищет две партии Junior Pilot, `sample_mints.py` сверяет выбранные выпуски.

Для проверки доступности старых адресов API есть отдельная команда `python check_csbt.py --probe`. Она повторяет запрос с корнем дерева из [кода The Open League](https://github.com/ton-society/the-open-league/blob/main/backends/sbt_enrollment.py). Сам корень не раскрывает количество владельцев. Результат проверки доступности не добавляется к итогам.

## 2. История кошельков

Перейдите в `activity` и оставайтесь там до конца инструкции. Рабочий каталог важен для относительных путей.

```sh
cd activity
python fetch.py
python states.py
python recheck_wallets.py
python collect.py
python fallback.py
```

`fetch.py` предварительно собирает данные для адресов с 50+ SBT. `states.py` получает состояния пачками по 80 адресов. `recheck_wallets.py` уточняет неопределённые записи через TonAPI. `collect.py` сохраняет полную историю или достаточные свидетельства операций до и после получения SBT. `fallback.py` дополняет ответы при таймаутах. Проверить полноту перед следующим этапом можно так.

```sh
python -c "import sqlite3; db=sqlite3.connect('file:observations.db?mode=ro',uri=True); print(db.execute('select coverage,count(*) from evidence group by coverage').fetchall()); print(db.execute('select count(*) from errors').fetchone())"
```

В исходном срезе 60 847 полных историй и 17 430 частичных, всего 78 277 адресов без нерешённых ошибок. Если данные неполные, повторите сбор и резервные запросы. `audit.py` ожидает завершения сбора.

```sh
python audit.py
python external_checks.py
python classify.py --partial
python nft_check.py
python classify.py
python export_evidence.py
python validate.py --data
python tx_bands.py --init
python tx_bands.py
python tx_retry.py
```

Первичная классификация формирует список неизвестных контрактов для `nft_check.py`. Итоговый реестр находится в `results/all_wallets.csv`. Подсчёт исходящих транзакций ведётся отдельно, без автоматических возвратов и переводов себе. Для части кошельков после превышения 1 000 сохраняется нижняя граница. Повторный запуск `tx_bands.py` обрабатывает недостающие адреса. `tx_segments.py` содержит резервную разбивку по логическому времени для отдельного случая с таймаутом в исходном срезе.

## 3. Цепочки и источники средств

```sh
python book/network_extract.py
python book/mint_matches.py
python book/network.py
python book/chain_receipts.py
python book/credits.py
python book/check_hops.py
python book/build_links.py
python book/fetch_labels.py
python book/origin.py
python book/extra.py
python book/shared.py
python book/all_prior.py
python book/fund_data.py
python book/cohorts.py
```

Проверка сопоставляет выпуск, перевод от 0,085 TON и следующий выпуск в часовом окне с каждой стороны. `chain_receipts.py` получает трассы TON Center. `credits.py` проверяет зачисления, `check_hops.py` проводит дополнительную сверку через TonAPI. В исходном срезе 445 переводов в 191 группе. Для 39 групп с цепочками от трёх кошельков проверены более ранние пополнения. Публичные метки взяты из [Tonkeeper](https://github.com/tonkeeper/ton-assets/blob/main/accounts.json) и TonAPI.

Группы объединяются, если один обычный кошелёк без известной метки сервиса пополнял минимум два адреса в каждой до их запросов на выпуск. В расширенном списке 34 сети. Порог основного списка — цепочка от пяти кошельков хотя бы в одной группе сети. В него вошли 13 сетей, 173 адреса и 181 SBT. Назначение платежей и общий контроль требуют отдельного подтверждения.

## 4. Сборка и проверка

```sh
python book/ton_fonts.py
python book/brief.py
python book/brief_excel.py RU
python book/brief_excel.py EN
python book/atlas.py
python book/validate_brief.py
```

Результат сохраняется в `activity/results`. Последняя команда проверяет обе версии PDF, строки Excel, сценарии выплат и данные карты, затем собирает ZIP. Скрипты не заменяют файлы публикации в `draft` автоматически. Для проверки карты в браузере выполните `python book/test_pages.py` и откройте `book/atlas_test.html` с консолью разработчика.

## Предыдущие версии

- `report.py` и `package_review.py` готовили первоначальный калькулятор и сводку.
- `book/registry.py`, `book/activity_report.py`, `book/review_*.py`, `book/combined_*.py`, `book/analysis_*.py` и соответствующие проверки относятся к промежуточным отчётам. Часть старых PDF использует системные шрифты Windows.
- `book/prepare.py` и `book/addresses.mjs` сохраняют ранний вариант книги, требовавший Node.js и `@oai/artifact-tool`. Для итоговой книги используется XlsxWriter.
- `book/make_map.py` создаёт предыдущую версию карты. Фрагменты `.inc` сохранены для истории сборки. Финальные генераторы уже включают их содержимое.
- Шрифты Google Sans распространяются по [SIL Open Font License](activity/book/OFL.txt). Источник логотипа — [ton.org](https://ton.org/). Исследование независимое.

@fiscalforever
