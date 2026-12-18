#!/usr/bin/env python3
"""Gerador compartilhavel de desdobramentos (ROI secundario) para Mega-Sena e Lotofacil."""

from __future__ import annotations

import argparse
import csv
import math
import random
from pathlib import Path


PRECOS_PADRAO = {
    "mega-sena": 6.0,
    "lotofacil": 3.5,
}


def paridade(jogo: list[int]) -> tuple[int, int]:
    impares = sum(1 for n in jogo if n % 2 == 1)
    return impares, len(jogo) - impares


def multiplicacao_7_dezenas_mega_sena() -> dict[str, dict[str, int]]:
    """Retorna os multiplicadores exatos de combinacoes de 6 dezenas dentro de um volante de 7."""
    return {
        "6_acertos_no_volante": {"sena": 1, "quina": 6, "quadra": 0},
        "5_acertos_no_volante": {"sena": 0, "quina": 2, "quadra": 5},
        "4_acertos_no_volante": {"sena": 0, "quina": 0, "quadra": 1},
    }


def carregar_historico_csv(caminho: str, jogo: str) -> list[set[int]]:
    """Carrega concursos passados de um CSV e extrai as dezenas validas de cada linha."""
    limite_max = 60 if jogo == "mega-sena" else 25
    dezenas_esperadas = 6 if jogo == "mega-sena" else 15
    concursos: list[set[int]] = []

    with Path(caminho).open("r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(2048)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel

        reader = csv.reader(f, dialect)
        for row in reader:
            nums: list[int] = []
            for cell in row:
                token = cell.strip()
                if token.isdigit():
                    val = int(token)
                    if 1 <= val <= limite_max and val not in nums:
                        nums.append(val)
            if len(nums) >= dezenas_esperadas:
                concursos.append(set(nums[-dezenas_esperadas:]))

    return concursos


def respeita_sobreposicao(
    candidato: list[int],
    historico: list[set[int]],
    max_sobreposicao: int,
) -> bool:
    if not historico or max_sobreposicao < 0:
        return True
    cand_set = set(candidato)
    return all(len(cand_set & sorteio) <= max_sobreposicao for sorteio in historico)


def gerar_mega_sena(
    orcamento: float,
    cotas: int,
    numeros_sorte: list[int],
    seed: int = 42,
    usar_7_dezenas: bool = True,
    historico: list[set[int]] | None = None,
    max_sobreposicao: int = 3,
    max_tentativas: int = 5000,
) -> dict:
    preco_simples = PRECOS_PADRAO["mega-sena"]
    preco_7 = preco_simples * math.comb(7, 6)
    rng = random.Random(seed)
    historico = historico or []

    base = sorted(set(numeros_sorte)) if numeros_sorte else list(range(1, 61))
    altas = [n for n in range(26, 61)]

    restante = orcamento
    cartoes: list[tuple[str, list[int], float]] = []

    def sortear_cartao(tamanho: int, qtd_base: int, idx: int) -> list[int]:
        for _ in range(max_tentativas):
            escolhidos = set()
            if base:
                escolhidos.update(rng.sample(base, k=min(qtd_base, len(base))))
            while len(escolhidos) < tamanho:
                pool = altas if (idx + len(escolhidos)) % 2 == 0 else list(range(1, 61))
                escolhidos.add(rng.choice(pool))
            candidato = sorted(escolhidos)
            if respeita_sobreposicao(candidato, historico, max_sobreposicao):
                return candidato
        raise RuntimeError(
            f"Nao foi possivel gerar volante de {tamanho} dezenas com sobreposicao <= {max_sobreposicao} "
            f"apos {max_tentativas} tentativas."
        )

    if usar_7_dezenas:
        qtd_7 = int(restante // preco_7)
        restante = round(restante - qtd_7 * preco_7, 2)
        for i in range(qtd_7):
            cartoes.append(("7-dezenas", sortear_cartao(7, 4, i), preco_7))

    qtd_simples = int(restante // preco_simples)
    for i in range(qtd_simples):
        cartoes.append(("simples-6", sortear_cartao(6, 3, i), preco_simples))

    combinacoes_6 = sum(math.comb(len(nums), 6) for _, nums, _ in cartoes)
    custo_total = round(sum(custo for _, _, custo in cartoes), 2)
    return {
        "jogo": "mega-sena",
        "custo_total": custo_total,
        "por_cota": round(custo_total / max(cotas, 1), 2),
        "qtd_cartoes": len(cartoes),
        "combinacoes_6_equivalentes": combinacoes_6,
        "multiplicacao_7_dezenas": multiplicacao_7_dezenas_mega_sena(),
        "concursos_filtrados": len(historico),
        "cartoes": cartoes,
    }


def gerar_lotofacil(
    orcamento: float,
    cotas: int,
    numeros_sorte: list[int],
    seed: int = 42,
    historico: list[set[int]] | None = None,
    max_sobreposicao: int = 12,
    max_tentativas: int = 5000,
) -> dict:
    preco = PRECOS_PADRAO["lotofacil"]
    qtd_jogos = int(orcamento // preco)
    rng = random.Random(seed)
    historico = historico or []

    universo = list(range(1, 26))
    fixas = sorted(set(numeros_sorte))[:8]
    if len(fixas) < 8:
        restantes = [n for n in universo if n not in fixas]
        fixas.extend(rng.sample(restantes, k=8 - len(fixas)))
        fixas = sorted(fixas)

    moveis = [n for n in universo if n not in fixas]
    cartoes: list[tuple[str, list[int], float]] = []

    for _ in range(qtd_jogos):
        escolhido: list[int] | None = None
        for _ in range(max_tentativas):
            cand = sorted(set(fixas) | set(rng.sample(moveis, k=7)))
            if respeita_sobreposicao(cand, historico, max_sobreposicao):
                escolhido = cand
                break
        if escolhido is None:
            raise RuntimeError(
                f"Nao foi possivel gerar jogo da Lotofacil com sobreposicao <= {max_sobreposicao} "
                f"apos {max_tentativas} tentativas."
            )
        cartoes.append(("simples-15", escolhido, preco))

    custo_total = round(qtd_jogos * preco, 2)
    return {
        "jogo": "lotofacil",
        "custo_total": custo_total,
        "por_cota": round(custo_total / max(cotas, 1), 2),
        "qtd_cartoes": len(cartoes),
        "combinacoes_15_equivalentes": len(cartoes),
        "concursos_filtrados": len(historico),
        "cartoes": cartoes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Gerador de jogos Mega-Sena / Lotofacil")
    parser.add_argument("--jogo", choices=["mega-sena", "lotofacil"], required=True)
    parser.add_argument("--orcamento", type=float, required=True)
    parser.add_argument("--cotas", type=int, default=1)
    parser.add_argument("--numeros", type=int, nargs="*", default=[])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--sem-7-dezenas", action="store_true")
    parser.add_argument("--historico", type=str, default=None, help="Caminho para CSV com resultados passados")
    parser.add_argument(
        "--max-sobreposicao",
        type=int,
        default=None,
        help="Maximo de dezenas repetidas em relacao a qualquer concurso do CSV (padrao: 3 Mega-Sena, 12 Lotofacil)",
    )
    args = parser.parse_args()

    historico = carregar_historico_csv(args.historico, args.jogo) if args.historico else []
    max_sob = (
        args.max_sobreposicao
        if args.max_sobreposicao is not None
        else (3 if args.jogo == "mega-sena" else 12)
    )

    resultado = (
        gerar_mega_sena(
            args.orcamento,
            args.cotas,
            args.numeros,
            args.seed,
            usar_7_dezenas=not args.sem_7_dezenas,
            historico=historico,
            max_sobreposicao=max_sob,
        )
        if args.jogo == "mega-sena"
        else gerar_lotofacil(
            args.orcamento,
            args.cotas,
            args.numeros,
            args.seed,
            historico=historico,
            max_sobreposicao=max_sob,
        )
    )

    comb_key = "combinacoes_6_equivalentes" if args.jogo == "mega-sena" else "combinacoes_15_equivalentes"
    print(
        f"{resultado['jogo']} | cartoes={resultado['qtd_cartoes']} | "
        f"comb_equivalentes={resultado[comb_key]} | "
        f"custo=R$ {resultado['custo_total']:.2f} | cota=R$ {resultado['por_cota']:.2f} | "
        f"historico={resultado['concursos_filtrados']} (max_sob={max_sob})"
    )
    for idx, (tipo, jogo, custo) in enumerate(resultado["cartoes"], start=1):
        imp, par = paridade(jogo)
        nums = " - ".join(f"{n:02d}" for n in jogo)
        print(f"{idx:02d} [{tipo} R$ {custo:.2f}]: {nums} (I/P {imp}/{par})")


if __name__ == "__main__":
    main()
