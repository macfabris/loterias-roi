---
name: loterias-roi-consolidada
description: Skill unica e compartilhavel com script Python para criar jogos, desdobramentos, fechamentos e boloes de Mega-Sena, Mega da Virada e Lotofacil focados em retorno acima do custo (multiplicacao de faixas secundarias, reducao de divisao de premio e eficiencia de orcamento), incluindo apostas multiplas de 7 dezenas e filtro de historico em CSV. Use quando o usuario pedir combinacoes, desdobramentos, orcamento de bolao ou estrategias matematicas de loterias.
---

# loterias-roi-consolidada

Consolida todas as regras de criacao de jogos, fechamentos, boloes e desdobramentos para Mega-Sena (incluindo Mega da Virada) e Lotofacil em um unico pacote compartilhavel com script deterministico em Python.

## Quando Usar

- Pedir combinacoes, desdobramentos, fechamentos ou boloes para Mega-Sena, Mega da Virada ou Lotofacil.
- Definir orcamento maximo, numero de cotas/participantes ou dezenas fixas/da sorte.
- Priorizar faixas intermediarias (Quina/Quadra na Mega-Sena; 13-14 pontos na Lotofacil) e multiplicadores em vez de depender apenas do premio maximo.
- Filtrar jogos contra um CSV de resultados passados para evitar sobreposicao excessiva.
- Compartilhar ou exportar uma estrategia reproduzivel com gerador CLI.

## Etapas

1. **Coletar parametros e validar orcamento:**
   - Identificar jogo, teto de gasto, cotas de bolao e dezenas da sorte.
   - Declarar a premissa de preco vigente usada e orientar conferencia na loterica antes do registro.

2. **Calcular estrutura e cotas:**
   - Maximizar o uso do orcamento sem ultrapassar o teto.
   - Em boloes, calcular valor por cota e verificar compatibilidade com regras de recibo individual da Caixa.

3. **Aplicar estrategia de ROI secundario:**
   - **Mega-Sena:** Avaliar apostas multiplas de 7 dezenas (equivalentes a 7 combinacoes simples) versus apostas simples, combinando dezenas da sorte com dezenas altas (acima de 30) e paridade equilibrada para reduzir divisao de premio.
   - **Lotofacil:** Estruturar fechamentos com dezenas fixas e moveis, paridade equilibrada (7/8 ou 8/7) e sobreposicao para buscar 13-14 pontos.

4. **Executar e validar com o script:**
   - Usar `scripts/gerador_roi.py` para gerar grades reproduziveis por `--seed`, aplicar `--historico` (CSV) e conferir contagem de cartoes, combinacoes equivalentes e custo por cota.

## Racional de Apostas Multiplas de 7 Dezenas (Mega-Sena)

- **Custo equivalente:** `C(7, 6) = 7` apostas simples.
- **Multiplicacao:** 6 acertos = 1 Sena + 6 Quinas; 5 acertos = 2 Quinas + 5 Quadras; 4 acertos = 1 Quadra.
- **Uso hibrido:** Combinar 2 volantes de 7 dezenas com apostas simples em orcamentos intermediarios (ex.: R$ 96 a R$ 120) preserva o efeito multiplicador e amplia a cobertura.

## Limites e Cuidados

- Loterias possuem expectativa matematica negativa no longo prazo; nao ha garantia de lucro.
- Filtros de paridade, dezenas altas, historico CSV ou volantes multiplos nao alteram a probabilidade uniforme de cada sorteio.
- Nunca confundir quantidade de cartoes com quantidade de combinacoes equivalentes.
