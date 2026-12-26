#!/usr/bin/env python3
# Exemplo que puxa dados da api da caixa no endereço https://servicebus2.caixa.gov.br
import sys,json,datetime,requests
from pathlib import Path
if len(sys.argv)!=2 or not sys.argv[1].isdigit() or int(sys.argv[1])<1: raise SystemExit('Uso: python coletar_caixa.py NUMERO')
n=int(sys.argv[1]);url=f'https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena/{n}'
r=requests.get(url,timeout=20,headers={'User-Agent':'ArquivoHistoricoMegaSena/0.1 (pesquisa; uso moderado)'})
r.raise_for_status();d=r.json()
if d.get('numero')!=n:raise ValueError('Número de concurso divergente')
asc=[int(x) for x in d.get('listaDezenas') or []]
ordem=[int(x) for x in d.get('dezenasSorteadasOrdemSorteio') or []]
if len(asc)!=6 or len(set(asc))!=6 or any(not 1<=x<=60 for x in asc):raise ValueError('Dezenas inválidas')
if ordem and sorted(ordem)!=sorted(asc):raise ValueError('Ordem divergente')
from datetime import datetime
raw=d.get('dataApuracao');data=datetime.strptime(raw,'%d/%m/%Y').date().isoformat()
resultado={'concurso':n,'data':data,'dezenas_crescente':asc,'dezenas_sorteio':ordem or None,'local':{'municipio_uf_original':d.get('nomeMunicipioUFSorteio') or None,'estabelecimento_original':d.get('localSorteio') or None},'clima':None,'fonte':{'url':url,'consultado_em_utc':datetime.now(datetime.timezone.utc).isoformat()}}
print(json.dumps(resultado,ensure_ascii=False,separators=(',',':')))
