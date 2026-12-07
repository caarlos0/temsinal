# Tem Sinal?

Mapa e estatísticas de torres de telecomunicação de todo o Brasil.

## Fontes

- **[ANATEL](https://sistemas.anatel.gov.br)** — Dados de torres
- **[IBGE](https://www.ibge.gov.br)** — Dados de população

## Cobertura

Apenas as três grandes operadoras são incluídas: **Vivo**, **Claro** e **TIM**.
A Oi Móvel não é incluída pois sua rede está sendo desativada e transferida
para as demais operadoras desde 2022.

Somente torres de acesso ao usuário final são exibidas (2G, 3G, 4G e 5G).
Torres de backhaul, backbone, enlaces ponto-a-ponto e outras tecnologias de
infraestrutura são excluídas.

O mapa mostra apenas a localização das torres — não é possível estimar o raio
de cobertura pois a ANATEL não disponibiliza dados de potência de transmissão,
altura da antena ou ganho.

## Desenvolvimento

Instale as dependências e copie os arquivos de vendor antes de abrir o site
localmente — sem isso a página abre em branco:

```bash
npm install
npm run build
```

### Atualizando dados

Os dados são coletados e processados por scripts Python no diretório `updater/`.
Instale [uv](https://docs.astral.sh/uv/) e [tippecanoe](https://github.com/felt/tippecanoe)
antes de executar:

```bash
npm run update
```

Depois, abra `index.html` para ver o mapa.
