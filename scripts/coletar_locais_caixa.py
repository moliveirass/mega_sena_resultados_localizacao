#!/usr/bin/env python3
"""
Resultados da mega-sena
Coleta auditavel de locais da Mega-Sena. Nao altera index_resultados.json.
Uso: python coletar_locais_caixa.py --pasta . --inicio 1 --fim 3099
Requer: pip install requests
"""
import argparse, datetime as dt, json, os, random, re, time
from pathlib import Path
import requests

API='https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena/{}'
ESTADOS={'AC':'Acre','AL':'Alagoas','AP':'Amapá','AM':'Amazonas','BA':'Bahia','CE':'Ceará','DF':'Distrito Federal','ES':'Espírito Santo','GO':'Goiás','MA':'Maranhão','MT':'Mato Grosso','MS':'Mato Grosso do Sul','MG':'Minas Gerais','PA':'Pará','PB':'Paraíba','PR':'Paraná','PE':'Pernambuco','PI':'Piauí','RJ':'Rio de Janeiro','RN':'Rio Grande do Norte','RS':'Rio Grande do Sul','RO':'Rondônia','RR':'Roraima','SC':'Santa Catarina','SP':'São Paulo','SE':'Sergipe','TO':'Tocantins'}

def read(path):
 with path.open(encoding='utf-8') as f:return json.load(f)
def save(path,obj):
 tmp=path.with_suffix(path.suffix+'.tmp')
 with tmp.open('w',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,separators=(',',':'));f.flush();os.fsync(f.fileno())
 tmp.replace(path)
def normalize_date(v):return dt.datetime.strptime(v,'%d/%m/%Y').strftime('%Y-%m-%d')
def parse_location(raw):
 if not isinstance(raw,str) or not raw.strip():return None
 clean=' '.join(raw.replace('\x00','').split());m=re.fullmatch(r'(.+?)\s*,\s*([A-Za-z]{2})',clean)
 if not m:return None
 city=m.group(1).strip();uf=m.group(2).upper()
 if not city or uf not in ESTADOS:return None
 return city,uf

def main():
 ap=argparse.ArgumentParser(description='Coleta locais oficiais e registra divergencias')
 ap.add_argument('--pasta',default='.',help='Pasta dos arquivos JSON')
 ap.add_argument('--inicio',type=int,default=1);ap.add_argument('--fim',type=int,default=None)
 ap.add_argument('--intervalo',type=float,default=1.5,help='Segundos entre requisicoes (minimo 1)')
 ap.add_argument('--max-requisicoes',type=int,default=None,help='Limite opcional por execucao')
 a=ap.parse_args();p=Path(a.pasta);r=read(p/'index_resultados.json')['concursos'];loc=read(p/'index_local.json');fontes=read(p/'index_fontes.json')
 if set(r)!=set(loc) or set(r)!=set(fontes):raise SystemExit('Indices com chaves diferentes: corrija antes de coletar')
 end=a.fim or max(map(int,r));interval=max(1.0,a.intervalo)
 errors_path=p/'coleta_erros.json';errors=read(errors_path) if errors_path.exists() else {}
 session=requests.Session();session.headers.update({'User-Agent':'MegaSenaHistoricoAberto/0.1 (coleta moderada para pesquisa)'})
 count=0;ok=0;skipped=0
 for n in range(max(1,a.inicio),end+1):
  k=str(n)
  if k not in r:continue
  if loc[k].get('status')=='confirmado_fonte_oficial':skipped+=1;continue
  if a.max_requisicoes is not None and count>=a.max_requisicoes:break
  url=API.format(n);count+=1
  try:
   response=session.get(url,timeout=25)
   if response.status_code in (429,500,502,503,504):
    raise RuntimeError(f'HTTP {response.status_code}; coleta interrompida para evitar sobrecarga')
   response.raise_for_status();data=response.json()
   if data.get('numero')!=n:raise ValueError('Numero do concurso divergente')
   if normalize_date(data['dataApuracao'])!=r[k]['data']:raise ValueError('Data divergente')
   asc=[int(x) for x in data['listaDezenas']]
   if asc!=r[k]['dezenas_ordem_crescente']:raise ValueError('Dezenas crescentes divergentes')
   ordem=[int(x) for x in data.get('dezenasSorteadasOrdemSorteio') or []]
   if ordem and r[k].get('dezenas_ordem_sorteio') and ordem!=r[k]['dezenas_ordem_sorteio']:raise ValueError('Ordem do sorteio divergente')
   place=data.get('localSorteio');parsed=parse_location(data.get('nomeMunicipioUFSorteio'))
   if not parsed or not place or not str(place).strip():raise ValueError('Local oficial ausente ou formato de municipio nao reconhecido')
   city,uf=parsed
   previous=loc[k]
   if previous.get('cidade') and previous['cidade'].casefold()!=city.casefold():
    raise ValueError(f'Divergencia com cidade existente: {previous["cidade"]} vs {city}')
   if previous.get('uf') and previous['uf']!=uf:raise ValueError('UF divergente com registro existente')
   loc[k]={'pais':'Brasil','estado':ESTADOS[uf],'uf':uf,'cidade':city,'bairro':previous.get('bairro'),'endereco':previous.get('endereco'),'estabelecimento':place.strip(),'status':'confirmado_fonte_oficial'}
   source={'url':url,'tipo':'oficial','consultadoEm':dt.datetime.now(dt.timezone.utc).isoformat(),'campos':['nomeMunicipioUFSorteio','localSorteio']}
   arr=fontes[k].setdefault('Locais',[])
   arr[:]=[x for x in arr if x.get('url')!=url];arr.insert(0,source)
   errors.pop(k,None);ok+=1
  except Exception as e:
   errors[k]={'url':url,'erro':str(e),'consultadoEm':dt.datetime.now(dt.timezone.utc).isoformat()}
   print(f'{n}: {e}')
   if 'coleta interrompida' in str(e):
    save(p/'index_local.json',loc);save(p/'index_fontes.json',fontes);save(errors_path,errors);break
  save(p/'index_local.json',loc);save(p/'index_fontes.json',fontes);save(errors_path,errors)
  time.sleep(interval+random.uniform(0,0.3))
 print(f'Requisicoes: {count}; atualizados: {ok}; pulados por ja confirmados: {skipped}; pendencias registradas: {len(errors)}')
if __name__=='__main__':main()
