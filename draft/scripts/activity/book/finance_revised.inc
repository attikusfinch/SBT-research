from report_data import foot_labels
 bar(fin,5,t('Each row is a separate estimate. Do not add the budgets. Change a blue cell to test a different rate.','Каждая строка — отдельный расчёт. Бюджеты не складываются. Ставки в голубых ячейках можно менять.'),note,29)
 def cell(sh,j,span,text,style):
  if len(span)==2:sh.merge_range(span[0]+str(j)+':'+span[1]+str(j),text,style)
  else:sh.write(span+str(j),text,style)
 def number(z,edit=False):return fmt(num_format=z,align='center',bold=True,bg_color='#DCF2FF' if edit else '#F3F7FA',font_color='#006BA3' if edit else '#10161F')
 integer=number('#,##0');body=fmt(indent=1,text_wrap=True)
 reg=t('Register','Реестр');ov=s.get_name()
 bar(fin,7,t('A    /    Reimburse the estimated amount sent per badge','А    /    Возместить сумму, которую отправляли за выпуск каждого бейджа'),sub)
 bar(fin,11,t('* Each of 54 holders in the mint sample sent 0.085 TON. This is the gross payment before refunds and additional fees. For 50 badges the estimate is 50 × 0.085 = 4.25 TON.','* В 54 проверенных выпусках владелец каждый раз отправлял 0,085 TON. Возвраты и дополнительные комиссии не учтены. Для 50 бейджей расчёт даёт 50 × 0,085 = 4,25 TON.'),note,37)
 bar(fin,13,t('B    /    Pay a fixed amount once per address, regardless of badge count','Б    /    Перечислить фиксированную сумму один раз на адрес, независимо от числа бейджей'),sub)
 for j,count,rate in [(8,t('Badges','Бейджей'),t('TON per SBT *','TON за SBT *')),(14,t('Addresses','Адресов'),t('TON per address','TON за адрес'))]:
  for span,label in zip(['AD','E','F','GH'],[t('Who receives payment?','Кому платим'),count,rate,t('Total budget in TON','Бюджет в TON')]):cell(fin,j,span,label,h)
 formulas=[f"SUM('{reg}'!B3:B78279)",f"'{ov}'!H12",f"E15-'{ov}'!F12",f"""SUMIF('{reg}'!B3:B78279,">=50")""",f"SUM('{ov}'!H9:H11)","E17"]
 for i,n in enumerate([9,15,16,10,17,18]):
  fin.set_row(n-1,33);cell(fin,n,'AD',foot_labels(t)[i],body)
  fin.write_formula(f'E{n}','='+formulas[i],integer,units[i])
  fin.write_number(f'F{n}',float(rates[i]),number('#,##0.000',True))
  cell(fin,n,'GH','',integer);fin.write_formula(f'G{n}',f'=ROUND(E{n}*F{n},3)',number('#,##0.000'),float(amount[i]))
 for rg in ['F9:F10','F15:F18']:fin.data_validation(rg,{'validate':'decimal','criteria':'>=','value':0})
 bar(fin,19,t('10 TON was the size of one Junior Pilot transfer. The 100 TON option is hypothetical. A wallet with exactly 50 badges receives a single payment under either option.','10 TON — один перевод Junior Pilot. Для сравнения взяли 100 TON. Кошелёк с 50 бейджами получит выбранную сумму один раз.'),note,37)
 bar(fin,20,t('** 442 wallets have 50 or more badges each. Together they hold 50,313 SBTs. We chose this threshold to compare frequent collectors. It is not an eligibility rule.','** У 442 кошельков по 50 и более SBT. Вместе у них 50 313 бейджей. Порог 50 выбрали для сравнения. В правилах программы такого условия для выплат нет.'),note,38)
 bar(fin,21,t('*** 383 addresses sent only SBT or NFT mint requests. Excluding them leaves 78,277 − 383 = 77,894 addresses. This includes seven unresolved cases. At 10 TON per address the difference is 3,830 TON.','*** 383 адреса отправляли только запросы на выпуск SBT или NFT. Остаётся 78 277 − 383 = 77 894 адреса. В том числе семь спорных. При ставке 10 TON разница составит 3 830 TON.'),note,40)
 bar(fin,23,t('C    /    Junior Pilot payments in March 2024','В    /    Переводы Junior Pilot в марте 2024 года'),sub)
