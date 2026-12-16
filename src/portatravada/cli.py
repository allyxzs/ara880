import argparse
import json
import sys

from . import __version__, core
from .server import servir


def _carregar(caminho):
    with open(caminho, encoding="utf-8") as f:
        dados = json.load(f)
    if isinstance(dados, dict) and "sala" in dados:
        return dados["sala"], dados
    return dados, {}


def _imprimir_analise(a):
    print(f"Sala: {a['sala']} ({a['enigmas']} enigmas, {a['jogadores']} jogadores, "
          f"limite {a['tempo_limite_min']} min)")
    print(f"  ordem sugerida: {' → '.join(a['ordem_sugerida'])}")
    print(f"  soma sequencial {a['soma_sequencial_min']} min · caminho crítico "
          f"{a['caminho_critico_min']} min ({' → '.join(a['caminho_critico'])})")
    print(f"  tempo estimado {a['tempo_estimado_min']} min · folga "
          f"{a['folga_min']} min · veredito: {a['veredito']}")
    print(f"  gargalo: {a['gargalo']['titulo']} ({a['gargalo']['minutos']} min, "
          f"dificuldade {a['gargalo']['dificuldade']}/5) · nível {a['nivel']} "
          f"(média {a['dificuldade_media']})")
    print(f"  dicas: {a['dicas_disponiveis']} graduadas, "
          f"+{a['custo_por_dica_min']} min cada")


def _imprimir_validacao(v):
    print(f"Partida em '{v['sala']}': cadeados {v['cadeados_abertos']}/"
          f"{v['cadeados_total']} abertos")
    for eid, estado in v["estado_por_enigma"].items():
        print(f"  {eid}: {estado}")
    print(f"  dicas usadas {v['dicas_usadas_total']} "
          f"(+{v['penalidade_dicas_min']} min) · tempo efetivo "
          f"{v['tempo_efetivo_min']}/{v['tempo_limite_min']} min · "
          f"restante {v['tempo_restante_min']} min")
    print(f"  pontos: base {v['pontos_base']} − dicas "
          f"{v['penalidade_dicas_pontos']} + bônus {v['bonus_tempo_pontos']} "
          f"= {v['pontuacao']}")
    print("  ESCAPOU! A porta se abriu." if v["escapou"]
          else f"  ainda trancado; próximo enigma: {v['proximo_enigma']}")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara880",
        description="ARA 880 Escape Rooms — enigmas, cadeados e fuga "
                    "cronometrada, 100% local.")
    p.add_argument("--version", action="version",
                   version=f"ARA 880 Escape Rooms {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    an = sub.add_parser("analisar", help="analisa uma sala JSON (tempo, gargalo)")
    an.add_argument("arquivo")
    an.add_argument("--json", action="store_true")
    va = sub.add_parser("validar", help="valida respostas de um arquivo JSON")
    va.add_argument("arquivo")
    va.add_argument("--json", action="store_true")
    di = sub.add_parser("dica", help="dica graduada de um enigma (nível 1-3)")
    di.add_argument("arquivo")
    di.add_argument("enigma")
    di.add_argument("nivel", type=int)
    g = sub.add_parser("grafico", help="gera o SVG de minutos por enigma")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="porta trancada em 127.0.0.1:8800")
    s.add_argument("--porta", type=int, default=8800)
    args = p.parse_args(argv)
    try:
        if args.comando == "demo":
            d = core.demo()
            _imprimir_analise(d["analise"])
            _imprimir_validacao(d["partida_simulada"])
        elif args.comando == "analisar":
            sala, _ = _carregar(args.arquivo)
            a = core.analisar_sala(sala)
            print(json.dumps(a, ensure_ascii=False, indent=2)) if args.json \
                else _imprimir_analise(a)
        elif args.comando == "validar":
            sala, extra = _carregar(args.arquivo)
            v = core.validar_solucao(
                sala, respostas=extra.get("respostas"),
                dicas_usadas=extra.get("dicas_usadas"),
                tempo_gasto_min=extra.get("tempo_gasto_min", 0))
            print(json.dumps(v, ensure_ascii=False, indent=2)) if args.json \
                else _imprimir_validacao(v)
        elif args.comando == "dica":
            sala, _ = _carregar(args.arquivo)
            d = core.dica_graduada(sala, args.enigma, args.nivel)
            print(f"Dica {d['rotulo']} ({d['nivel']}/3, +{d['custo_min']} min) "
                  f"para '{d['titulo']}': {d['dica']}")
        elif args.comando == "grafico":
            with open(args.arquivo, "w", encoding="utf-8", newline="\n") as f:
                f.write(core.grafico_svg())
            print(f"gráfico escrito em {args.arquivo}")
        elif args.comando == "serve":
            servir(args.porta)
        else:
            p.print_help()
            return 2
    except (core.ErroFuga, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
