import json, re, pathlib, datetime, os, sys
import requests
from bs4 import BeautifulSoup
ROOT=pathlib.Path(__file__).resolve().parents[1]
FILE=ROOT/'app/src/main/assets/market.json'
def num(s):
 s=s.strip(); return float(s.replace('.','').replace(',','.')) if ',' in s else float(s)
def parse_coopama(html):
 t=' '.join(BeautifulSoup(html,'html.parser').stripped_strings)
 t=t[t.index('Preço Físico Faturado')-120:] if 'Preço Físico Faturado' in t else t
 d=re.search(r'(\d{2}/\d{2}/\d{4})',t); fx=re.search(r'Dólar\s*\$\s*([\d.,]+)',t,re.I); ice=re.search(r'Ice-NY\s*[£$¢]?\s*([\d.,]+)',t,re.I)
 if not d or not fx: raise ValueError('Missing source date or FX')
 day=datetime.datetime.strptime(d[1],'%d/%m/%Y').date().isoformat(); rows={}
 for label in ['Especial','Duro tipo 6','Duro tipo 7']:
  m=re.search(re.escape(label)+r'\s*R\$\s*([\d.,]+)\s*a\s*R\$\s*([\d.,]+)',t,re.I)
  if not m: raise ValueError('Missing '+label)
  a,b=map(num,m.groups()); rows[label]=[a,b]
 rate=num(fx[1]); assert 0<rate<100 and all(0<a<=b for a,b in rows.values())
 return dict(date=day,fx=rate,grades=rows,ice_reference=num(ice[1]) if ice else None)
def main():
 data=json.loads(FILE.read_text()); errors=[]
 try:
  r=requests.get('https://www.coopama.com.br/',timeout=30);r.raise_for_status(); row=parse_coopama(r.text); data['coopama']=[x for x in data['coopama'] if x['date']!=row['date']]+[row]
 except Exception as e: errors.append('COOPAMA: '+str(e))
 # Licensed Barchart OnDemand API only; no bot protection bypass.
 key=os.getenv('BARCHART_API_KEY'); symbol=os.getenv('BARCHART_SYMBOL','KCH27')
 if key:
  try:
   r=requests.get('https://ondemand.websol.barchart.com/getHistory.json',params={'apikey':key,'symbol':symbol,'type':'daily','startDate':(datetime.date.today()-datetime.timedelta(days=30)).strftime('%Y%m%d')},timeout=30);r.raise_for_status(); rows=r.json().get('results') or []
   if not rows: raise ValueError('No licensed API results')
   for x in rows:
    day=str(x['tradingDay'])[:10]; datetime.date.fromisoformat(day); price=float(x['close']); assert price>0
    data['barchart']=[y for y in data['barchart'] if (y['date'],y['symbol'])!=(day,symbol)]+[dict(date=day,symbol=symbol,price=price,source='Barchart API close')]
  except Exception: errors.append('Barchart API unavailable; check key, entitlement and symbol')
 else: errors.append('Barchart API key not configured; manual entry available')
 for k in ['coopama','barchart']: data[k].sort(key=lambda x:x['date'])
 data['status']=errors; data['checked']=datetime.datetime.now(datetime.timezone.utc).isoformat(); FILE.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n'); print('\n'.join(errors))
if __name__=='__main__': main()
