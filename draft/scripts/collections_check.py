import requests, time, json, sys, base64, binascii
from pathlib import Path
ROOT = Path(__file__).resolve().parent
PILOT = """0:059F04DF82CECE7C042F685998E6360186C061EFA3A33A05C70E4219A2DDC276
0:7950531CBA7425F0B8E3B54913293C821E346DA1F742EE48A03E2436D6D43F2F
0:43C1ADC02B3391CFACFEBCF46451CB46E8D36BCF18088DBBEE00D0FF7C24FD26
0:D16700CDFB38A8E723AC2B215F108E171B871EB46E879F82526DF3F9694C025F
0:A393E3E39B827885BA673C1775909DDC61687188B46564B789BE08DC1503DB7C
0:FC54DF20B49E23FC145F3374136C45A9D20D945A25B302CF52D815716F43DF64
0:A9E98176B5363D0B4A9EB800AE9DC0EB4B350F54215329685359A9BEB15C2D5B
0:D9F3566FC517EEB639002DC50AD2ADC2BAEB26D57B66844C1488649EBE22E93C
0:2B13AFF7184490A8AC0409C810C3ED7B72E176FCE6ED0CAAA7DFEB00046D6EB9""".splitlines()
def friendly(a):
    b=bytes.fromhex('1100'+a[2:])
    return base64.urlsafe_b64encode(b+binascii.crc_hqx(b,0).to_bytes(2,'big')).decode()
if __name__=='__main__':
    source=ROOT/'metadata.json'
    data=json.loads(source.read_text('utf8')) if source.exists() else {}
    session=requests.Session()
    for a in (PILOT if len(sys.argv)<2 else Path(sys.argv[1]).read_text().splitlines()):
        if a in data: continue
        try:
            url='https://tonapi.io/v2/nfts/collections/'+a
            time.sleep(1.3)
            response=session.get(url,timeout=18)
            response.raise_for_status()
            d=response.json()
            assert d['address'].upper()==a
            time.sleep(1.3)
            response=session.get(url+'/items?limit=1&offset=0',timeout=20)
            response.raise_for_status()
            item=response.json()['nft_items'][0]
            data[a]=dict(name=d.get('metadata',{}).get('name'), owner=d.get('owner',{}).get('address'), index=d['next_item_index'], url=d.get('metadata_status',{}).get('url'), item_name=item.get('metadata',{}).get('name'), verified=item.get('verified'), code_hash=item.get('code_hash'), keys=list(item.get('metadata',{})), link='https://tonviewer.com/'+friendly(a))
            print(a[:9],data[a]['name'],data[a]['verified'],data[a]['code_hash'],flush=True)
            source.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
        except Exception as e:
            print(a[:9],str(e)[:90],flush=True)
