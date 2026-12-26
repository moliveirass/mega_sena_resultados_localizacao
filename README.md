# mega_sena_resultados_localizacao
Reunindo resultados da mega-sena com meteorologia e localização

# Mega-Sena: Arquivo Histórico Aberto (protótipo)

> Os dados são públicos, as fontes são verificáveis e as conclusões pertencem a quem os consulta.

Projeto independente de preservação de resultados, locais de sorteio e contexto meteorológico. Não afirma nem nega irregularidades. **Esta versão é uma amostra técnica, não um histórico completo.**

## Estado
- `data/concursos.json`: 10 concursos com localizações documentadas; nenhum clima foi inventado.
- `scripts/coletar_caixa.py`: consulta individual à API pública da Caixa, valida números e preserva fonte/horário de coleta. Executar apenas respeitando disponibilidade e condições do serviço.
- `scripts/clima_reanalise.py`: exemplo opcional para obter clima histórico modelado por coordenadas previamente verificadas. Não é medição de estação.
- Não inferir endereço físico apenas a partir do nome do estabelecimento.

## Princípios
1. Fonte e data de consulta em cada registro.
2. `null` significa desconhecido, nunca ausência do fenômeno.
3. Dados meteorológicos não comprovam local nem aleatoriedade.
4. Divergências são registradas, não apagadas.
5. Mudanças exigem justificativa e link de evidência.

## Uso
Python 3.10+; instalar `requests` se necessário. Exemplo: `python scripts/coletar_caixa.py 529`.
Não execute uma coleta massiva sem observar limites, termos e autorização de reutilização. Confira licenças das fontes antes de republicar material de terceiros.

## Fontes de referência
- Caixa: https://caixa.gov.br
- Wikipédia: https://pt.wikipedia.org/wiki/Primeiro_concurso_da_Mega-Sena
- Open-Meteo: https://open-meteo.com/en/docs/historical-weather-api

## Publicação
Licença de código e licença de dados ainda **não definidas**; verifique direitos e condições de cada origem antes de publicar. Contribuições devem incluir fonte, data de acesso, valor anterior e valor proposto.
