"""Núcleo do ARA 880 Escape Rooms.

Uma sala é uma cadeia de enigmas com dependências: cada enigma só
destrava quando os anteriores foram resolvidos. O núcleo valida a
sala (ids, dependências, ciclos, dicas graduadas), estima o tempo
pelo caminho crítico, entrega dicas em três níveis com custo de
tempo e valida a solução da equipe com pontuação.

Tudo local, só biblioteca padrão, sem rede.
"""
import copy
import unicodedata


class ErroFuga(ValueError):
    """Erro de sala, enigma ou tentativa inválida."""


CUSTO_DICA_MIN = 2          # cada dica pedida soma 2 min ao tempo efetivo
PONTOS_POR_DIFICULDADE = 100
PENALIDADE_DICA_PONTOS = 25
BONUS_MINUTO_RESTANTE = 10
NIVEIS_DICA = ("leve", "média", "entrega")


def normalizar_resposta(texto):
    """Minúsculas, sem acento nem pontuação, espaços colapsados."""
    decomposto = unicodedata.normalize("NFKD", str(texto))
    sem_acento = "".join(c for c in decomposto if not unicodedata.combining(c))
    limpo = "".join(c if c.isalnum() else " " for c in sem_acento.lower())
    return " ".join(limpo.split())


def _compacta(texto):
    return normalizar_resposta(texto).replace(" ", "")


def validar_sala(sala):
    """Confere a estrutura da sala; devolve a lista de enigmas validada."""
    if not isinstance(sala, dict):
        raise ErroFuga("sala deve ser um objeto JSON")
    limite = sala.get("tempo_limite_min")
    if not isinstance(limite, (int, float)) or isinstance(limite, bool) or limite <= 0:
        raise ErroFuga("tempo_limite_min deve ser um número positivo")
    jogadores = sala.get("jogadores", 4)
    if not isinstance(jogadores, int) or isinstance(jogadores, bool) or not 1 <= jogadores <= 12:
        raise ErroFuga("jogadores deve ser um inteiro entre 1 e 12")
    enigmas = sala.get("enigmas")
    if not isinstance(enigmas, list) or not enigmas:
        raise ErroFuga("a sala precisa de pelo menos um enigma")
    ids = set()
    for e in enigmas:
        if not isinstance(e, dict):
            raise ErroFuga("cada enigma deve ser um objeto JSON")
        eid = str(e.get("id") or "").strip()
        if not eid:
            raise ErroFuga("enigma sem id")
        if eid in ids:
            raise ErroFuga(f"id de enigma duplicado: {eid}")
        ids.add(eid)
        dif = e.get("dificuldade")
        if not isinstance(dif, int) or isinstance(dif, bool) or not 1 <= dif <= 5:
            raise ErroFuga(f"enigma {eid}: dificuldade deve ser inteiro de 1 a 5")
        minutos = e.get("minutos")
        if not isinstance(minutos, (int, float)) or isinstance(minutos, bool) or minutos <= 0:
            raise ErroFuga(f"enigma {eid}: minutos deve ser positivo")
        if not _compacta(e.get("resposta") or ""):
            raise ErroFuga(f"enigma {eid}: resposta vazia")
        dicas = e.get("dicas")
        if (not isinstance(dicas, list) or len(dicas) != 3
                or any(not str(d).strip() for d in dicas)):
            raise ErroFuga(f"enigma {eid}: são necessárias exatamente 3 dicas "
                           "graduadas (leve, média, entrega)")
        deps = e.get("depende_de", [])
        if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps):
            raise ErroFuga(f"enigma {eid}: depende_de deve ser lista de ids")
        if eid in deps:
            raise ErroFuga(f"enigma {eid} depende dele mesmo")
    for e in enigmas:
        for dep in e.get("depende_de", []):
            if dep not in ids:
                raise ErroFuga(f"enigma {e['id']} depende de '{dep}', que não existe")
    ordem_sugerida(enigmas)  # levanta ErroFuga se houver ciclo
    return enigmas


def ordem_sugerida(enigmas):
    """Ordem topológica: dependências primeiro; desempate por dificuldade e id."""
    por_id = {e["id"]: e for e in enigmas}
    restantes = {e["id"]: set(e.get("depende_de", [])) for e in enigmas}
    ordem = []
    while restantes:
        prontos = [eid for eid, deps in restantes.items() if not deps]
        if not prontos:
            raise ErroFuga("ciclo de dependências entre enigmas: "
                           + ", ".join(sorted(restantes)))
        prontos.sort(key=lambda eid: (por_id[eid]["dificuldade"], eid))
        escolhido = prontos[0]
        ordem.append(escolhido)
        del restantes[escolhido]
        for deps in restantes.values():
            deps.discard(escolhido)
    return ordem


def _caminho_critico(enigmas, ordem):
    """Maior cadeia de minutos seguindo as dependências (programação dinâmica)."""
    por_id = {e["id"]: e for e in enigmas}
    melhor = {}   # id -> (minutos acumulados até ele, caminho)
    for eid in ordem:
        deps = por_id[eid].get("depende_de", [])
        if deps:
            base_min, base_caminho = max((melhor[d] for d in deps),
                                         key=lambda t: t[0])
        else:
            base_min, base_caminho = 0, []
        melhor[eid] = (base_min + por_id[eid]["minutos"], base_caminho + [eid])
    total, caminho = max(melhor.values(), key=lambda t: t[0])
    return total, caminho


def analisar_sala(sala):
    """Tempo estimado, caminho crítico, gargalo e veredito da sala."""
    enigmas = validar_sala(sala)
    ordem = ordem_sugerida(enigmas)
    por_id = {e["id"]: e for e in enigmas}
    soma = sum(e["minutos"] for e in enigmas)
    critico, caminho = _caminho_critico(enigmas, ordem)
    jogadores = sala.get("jogadores", 4)
    limite = sala["tempo_limite_min"]
    # Ramificações fora do caminho crítico podem ser atacadas em paralelo
    # pela equipe dividida; o caminho crítico, não.
    estimado = round(critico + (soma - critico) / jogadores, 1)
    folga = round(limite - estimado, 1)
    if folga < 0:
        veredito = "estoura o relógio"
    elif folga < 0.15 * limite:
        veredito = "apertado"
    else:
        veredito = "folgado"
    gargalo = max((por_id[eid] for eid in caminho), key=lambda e: e["minutos"])
    media = round(sum(e["dificuldade"] for e in enigmas) / len(enigmas), 2)
    if media < 2:
        nivel = "iniciante"
    elif media < 3:
        nivel = "intermediário"
    elif media < 4:
        nivel = "avançado"
    else:
        nivel = "mestre dos cadeados"
    return {
        "sala": str(sala.get("nome") or "Sala sem nome"),
        "enigmas": len(enigmas),
        "jogadores": jogadores,
        "tempo_limite_min": limite,
        "ordem_sugerida": ordem,
        "soma_sequencial_min": soma,
        "caminho_critico": caminho,
        "caminho_critico_min": critico,
        "tempo_estimado_min": estimado,
        "folga_min": folga,
        "veredito": veredito,
        "gargalo": {"id": gargalo["id"], "titulo": gargalo.get("titulo", gargalo["id"]),
                    "minutos": gargalo["minutos"],
                    "dificuldade": gargalo["dificuldade"]},
        "dificuldade_media": media,
        "nivel": nivel,
        "dicas_disponiveis": 3 * len(enigmas),
        "custo_por_dica_min": CUSTO_DICA_MIN,
    }


def dica_graduada(sala, enigma_id, nivel):
    """Dica de nível 1 (leve), 2 (média) ou 3 (entrega), com custo."""
    enigmas = validar_sala(sala)
    por_id = {e["id"]: e for e in enigmas}
    if enigma_id not in por_id:
        raise ErroFuga(f"enigma desconhecido: {enigma_id}")
    if nivel not in (1, 2, 3):
        raise ErroFuga("nível de dica deve ser 1, 2 ou 3")
    enigma = por_id[enigma_id]
    return {
        "enigma": enigma_id,
        "titulo": enigma.get("titulo", enigma_id),
        "nivel": nivel,
        "rotulo": NIVEIS_DICA[nivel - 1],
        "dica": enigma["dicas"][nivel - 1],
        "custo_min": CUSTO_DICA_MIN,
        "dicas_restantes_neste_enigma": 3 - nivel,
    }


def validar_solucao(sala, respostas=None, dicas_usadas=None, tempo_gasto_min=0):
    """Valida as respostas da equipe respeitando as dependências.

    Um enigma cujas dependências não foram resolvidas está bloqueado:
    mesmo com a resposta certa, o cadeado não abre antes da hora.
    """
    enigmas = validar_sala(sala)
    ordem = ordem_sugerida(enigmas)
    por_id = {e["id"]: e for e in enigmas}
    respostas = respostas or {}
    dicas_usadas = dicas_usadas or {}
    if not isinstance(respostas, dict) or not isinstance(dicas_usadas, dict):
        raise ErroFuga("respostas e dicas_usadas devem ser objetos por id de enigma")
    for eid in list(respostas) + list(dicas_usadas):
        if eid not in por_id:
            raise ErroFuga(f"enigma desconhecido: {eid}")
    if (not isinstance(tempo_gasto_min, (int, float))
            or isinstance(tempo_gasto_min, bool) or tempo_gasto_min < 0):
        raise ErroFuga("tempo_gasto_min deve ser um número maior ou igual a zero")
    total_dicas = 0
    for eid, qtd in dicas_usadas.items():
        if not isinstance(qtd, int) or isinstance(qtd, bool) or not 0 <= qtd <= 3:
            raise ErroFuga(f"dicas_usadas de {eid} deve ser inteiro de 0 a 3")
        total_dicas += qtd

    estado = {}
    for eid in ordem:
        enigma = por_id[eid]
        deps = enigma.get("depende_de", [])
        desbloqueado = all(estado[d] == "resolvido" for d in deps)
        tentativa = respostas.get(eid)
        if not desbloqueado:
            estado[eid] = "bloqueado"
        elif tentativa is None or not str(tentativa).strip():
            estado[eid] = "aguardando"
        elif _compacta(tentativa) == _compacta(enigma["resposta"]):
            estado[eid] = "resolvido"
        else:
            estado[eid] = "incorreto"

    resolvidos = [eid for eid in ordem if estado[eid] == "resolvido"]
    proximo = next((eid for eid in ordem if estado[eid] in ("aguardando", "incorreto")),
                   None)
    penalidade_min = total_dicas * CUSTO_DICA_MIN
    tempo_efetivo = round(tempo_gasto_min + penalidade_min, 1)
    limite = sala["tempo_limite_min"]
    escapou = len(resolvidos) == len(enigmas) and tempo_efetivo <= limite
    pontos_base = sum(por_id[eid]["dificuldade"] * PONTOS_POR_DIFICULDADE
                      for eid in resolvidos)
    penalidade_pontos = total_dicas * PENALIDADE_DICA_PONTOS
    bonus = int(round((limite - tempo_efetivo) * BONUS_MINUTO_RESTANTE)) if escapou else 0
    proxima_dica = None
    if proximo is not None:
        nivel = dicas_usadas.get(proximo, 0) + 1
        if nivel <= 3:
            proxima_dica = dica_graduada(sala, proximo, nivel)
    return {
        "sala": str(sala.get("nome") or "Sala sem nome"),
        "estado_por_enigma": {eid: estado[eid] for eid in ordem},
        "cadeados_abertos": len(resolvidos),
        "cadeados_total": len(enigmas),
        "proximo_enigma": proximo,
        "proxima_dica": proxima_dica,
        "dicas_usadas_total": total_dicas,
        "penalidade_dicas_min": penalidade_min,
        "tempo_gasto_min": tempo_gasto_min,
        "tempo_efetivo_min": tempo_efetivo,
        "tempo_limite_min": limite,
        "tempo_restante_min": round(limite - tempo_efetivo, 1),
        "escapou": escapou,
        "pontos_base": pontos_base,
        "penalidade_dicas_pontos": penalidade_pontos,
        "bonus_tempo_pontos": bonus,
        "pontuacao": max(0, pontos_base - penalidade_pontos + bonus),
    }


def sala_demo():
    """Sala fictícia fixa da demo (respostas ficam só no servidor/CLI)."""
    return {
        "nome": "O Cofre do Relojoeiro",
        "tempo_limite_min": 60,
        "jogadores": 4,
        "enigmas": [
            {"id": "fechadura-entrada", "titulo": "A fechadura da entrada",
             "dificuldade": 2, "minutos": 6, "depende_de": [],
             "pista": "O sino da torre bateu treze vezes à meia-noite. "
                      "Quantos badalos o cadeado quer ouvir?",
             "resposta": "13",
             "dicas": ["Conte os badalos da pista.",
                       "É um número de dois dígitos, maior que doze.",
                       "Treze: digite 13."]},
            {"id": "relogio-parado", "titulo": "O relógio parado",
             "dificuldade": 3, "minutos": 9, "depende_de": ["fechadura-entrada"],
             "pista": "Todos os relógios pararam um minuto antes da meia-noite. "
                      "Que horas o ponteiro marca?",
             "resposta": "23:59",
             "dicas": ["Um minuto antes da meia-noite.",
                       "Formato de 24 horas, com dois pontos.",
                       "23:59 — é essa a hora."]},
            {"id": "gaveta-secreta", "titulo": "A gaveta secreta",
             "dificuldade": 2, "minutos": 7, "depende_de": ["fechadura-entrada"],
             "pista": "Na gaveta, uma chave do metal amarelo que não enferruja. "
                      "Que metal é esse?",
             "resposta": "latão",
             "dicas": ["Metal amarelo de fechaduras e trompetes.",
                       "Liga de cobre e zinco.",
                       "Latão — pode digitar sem acento."]},
            {"id": "cofre-engrenagens", "titulo": "O cofre de engrenagens",
             "dificuldade": 4, "minutos": 12,
             "depende_de": ["relogio-parado", "gaveta-secreta"],
             "pista": "Gravado na tampa: dois oitos, um quatro, um um. "
                      "Qual é a combinação?",
             "resposta": "8841",
             "dicas": ["Leia a gravação em voz alta, dígito a dígito.",
                       "Começa com dois dígitos iguais.",
                       "8841 abre o cofre."]},
            {"id": "mapa-parede", "titulo": "O mapa na parede",
             "dificuldade": 3, "minutos": 8, "depende_de": ["gaveta-secreta"],
             "pista": "A agulha da bússola aponta para a estrela polar. "
                      "Que ponto cardeal é esse?",
             "resposta": "norte",
             "dicas": ["A estrela polar marca um dos quatro pontos cardeais.",
                       "É o oposto do sul.",
                       "Norte, sem mistério."]},
            {"id": "porta-final", "titulo": "A porta final",
             "dificuldade": 5, "minutos": 10,
             "depende_de": ["cofre-engrenagens", "mapa-parede"],
             "pista": "A última palavra é o que a porta promete a quem escapa. "
                      "Que palavra é essa?",
             "resposta": "liberdade",
             "dicas": ["É o contrário de estar trancado.",
                       "Nove letras; começa com L.",
                       "Liberdade — e a porta se abre."]},
        ],
    }


def demo():
    """Demonstração determinística offline com dados fictícios fixos."""
    sala = sala_demo()
    analise = analisar_sala(sala)
    partida = validar_solucao(
        sala,
        respostas={"fechadura-entrada": "13", "relogio-parado": "23:59",
                   "gaveta-secreta": "latao", "cofre-engrenagens": "8841",
                   "mapa-parede": "Norte", "porta-final": "LIBERDADE"},
        dicas_usadas={"relogio-parado": 1, "cofre-engrenagens": 2,
                      "porta-final": 1},
        tempo_gasto_min=44)
    enigmas_publicos = []
    for e in sala["enigmas"]:
        publico = {k: copy.deepcopy(v) for k, v in e.items()
                   if k not in ("resposta", "dicas")}
        publico["dicas_total"] = 3
        enigmas_publicos.append(publico)
    return {
        "agente": "ara880",
        "sala": sala["nome"],
        "tempo_limite_min": sala["tempo_limite_min"],
        "jogadores": sala["jogadores"],
        "enigmas": enigmas_publicos,
        "analise": analise,
        "partida_simulada": partida,
    }


def grafico_svg():
    """SVG determinístico: minutos por enigma, caminho crítico em destaque."""
    sala = sala_demo()
    analise = analisar_sala(sala)
    critico = set(analise["caminho_critico"])
    enigmas = sorted(sala["enigmas"],
                     key=lambda e: analise["ordem_sugerida"].index(e["id"]))
    largura, altura = 920, 540
    x0, largura_max = 300, 480
    max_min = max(e["minutos"] for e in enigmas)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#241a12"/>',
    ]
    for i in range(6):  # tábuas da porta
        x = i * 154
        partes.append(f'<rect x="{x}" y="0" width="150" height="{altura}" '
                      f'fill="{"#2e2117" if i % 2 else "#291d14"}"/>')
    partes += [
        '<text x="46" y="58" font-family="Georgia,serif" font-size="30" '
        'fill="#e8c87a">O Cofre do Relojoeiro — minutos por enigma</text>',
    ]
    partes.append(
        f'<text x="46" y="88" font-family="Georgia,serif" font-size="16" '
        f'fill="#cbb894">caminho crítico {analise["caminho_critico_min"]} min · '
        f'estimado p/ {analise["jogadores"]} jogadores '
        f'{analise["tempo_estimado_min"]} min · limite '
        f'{analise["tempo_limite_min"]} min ({analise["veredito"]})</text>')
    y = 128
    for e in enigmas:
        w = round(largura_max * e["minutos"] / max_min)
        cor = "#b3402e" if e["id"] in critico else "#c9973f"
        marca = " ●" if e["id"] in critico else ""
        partes.append(
            f'<text x="46" y="{y + 17}" font-family="Georgia,serif" '
            f'font-size="16" fill="#efe3c8">{e["titulo"]}{marca}</text>')
        partes.append(f'<rect x="{x0}" y="{y}" width="{w}" height="24" '
                      f'rx="4" fill="{cor}"/>')
        partes.append(
            f'<text x="{x0 + w + 12}" y="{y + 17}" font-family="Georgia,serif" '
            f'font-size="16" fill="#efe3c8">{e["minutos"]} min · '
            f'dificuldade {e["dificuldade"]}/5</text>')
        y += 56
    partes.append(
        '<circle cx="58" cy="492" r="8" fill="#b3402e"/>'
        '<text x="76" y="498" font-family="Georgia,serif" font-size="15" '
        'fill="#cbb894">no caminho crítico (não dá para paralelizar)</text>')
    partes.append(
        f'<text x="46" y="524" font-family="Georgia,serif" font-size="15" '
        f'fill="#cbb894">gargalo: {analise["gargalo"]["titulo"]} '
        f'({analise["gargalo"]["minutos"]} min) · nível {analise["nivel"]} · '
        f'folga {analise["folga_min"]} min</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
