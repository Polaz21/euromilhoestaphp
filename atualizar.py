import json,re,datetime,urllib.request
from html.parser import HTMLParser
from pathlib import Path
class Texto(HTMLParser):
 def __init__(self): super().__init__(); self.parts=[]; self.skip=False
 def handle_starttag(self,tag,attrs):
  if tag in ('script','style'): self.skip=True
 def handle_endtag(self,tag):
  if tag in ('script','style'): self.skip=False
 def handle_data(self,data):
  if not self.skip: self.parts.append(data)
def extrair(html):
 p=Texto(); p.feed(html); t=' '.join(' '.join(p.parts).split())
 m=re.search(r'Sorteio\s*:\s*(\d+)/([0-9]{4})\s*[-–]\s*[^ ]+\s+Data do Sorteio\s*[-–:]\s*(\d{2}/\d{2}/\d{4})',t,re.I)
 if not m: raise ValueError('Sorteio não encontrado')
 k=re.search(r'(?<!\d)(\d{1,2}(?:\s+\d{1,2}){4})\s*\+\s*\d{1,2}\s+\d{1,2}',t[m.end():],re.I)
 if not k: raise ValueError('Chave não encontrada')
 n=list(map(int,k[1].split())); assert len(set(n))==5 and all(1<=x<=50 for x in n)
 return int(m[1]),int(m[2]),datetime.datetime.strptime(m[3],'%d/%m/%Y').date(),sorted(n)
def main():
 path=Path(__file__).with_name('resultados.json'); j=json.loads(path.read_text()); req=urllib.request.Request('https://www.jogossantacasa.pt/web/ResultsBoard/euromilhoes',headers={'User-Agent':'Mozilla/5.0'});
 with urllib.request.urlopen(req,timeout=30) as r: html=r.read().decode(r.headers.get_content_charset() or 'utf-8',errors='replace')
 num,ano,data,n=extrair(html); last=j['sorteios'][-1]; old=datetime.date.fromisoformat(j['data']);
 if ano!=j['ano']: raise ValueError('Mudança de ano: revisão necessária')
 if num==last[0] and n!=last[1:]: raise ValueError('Resultado divergente')
 if num<=last[0]: return
 if num!=last[0]+1 or data<=old or data.weekday() not in (1,4): raise ValueError('Histórico incompleto ou data inválida')
 j['sorteios'].append([num,*n]); j['data']=data.isoformat(); path.write_text(json.dumps(j,indent=2)+'\n')
if __name__=='__main__': main()
