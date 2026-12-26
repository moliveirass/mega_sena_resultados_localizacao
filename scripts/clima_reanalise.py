#!/usr/bin/env python3
# Exemplo: Exemplo de locais para rastrear clima, as coordenadas DEVEM ser verificadas e fornecidas pelo pesquisador.
import sys,json,requests
from datetime import datetime
if len(sys.argv)!=5:raise SystemExit('Uso: python clima_reanalise.py LAT LON AAAA-MM-DD FONTE_COORDENADAS')
lat,lon=float(sys.argv[1]),float(sys.argv[2]);data=sys.argv[3];origem=sys.argv[4]
if not -90<=lat<=90 or not -180<=lon<=180:raise ValueError('Coordenadas inválidas')
datetime.strptime(data,'%Y-%m-%d')
params={'latitude':lat,'longitude':lon,'start_date':data,'end_date':data,'daily':'temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max','timezone':'America/Sao_Paulo','models':'era5'}
u='https://archive-api.open-meteo.com/v1/archive'
r=requests.get(u,params=params,timeout=30);r.raise_for_status();d=r.json()
print(json.dumps({'tipo':'reanálise_modelada_nao_observacao_de_estacao','coordenadas':[lat,lon],'fonte_coordenadas':origem,'dados':d.get('daily'),'fonte':r.url,'consultado_em_utc':datetime.now(datetime.timezone.utc).isoformat()},ensure_ascii=False))
