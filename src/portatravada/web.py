"""Página web: uma porta de madeira trancada, cadeados e relógio regressivo."""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 880 Escape Rooms — O Cofre do Relojoeiro</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Georgia, "Times New Roman", serif;
         background:#171008; color:#efe3c8;
         background-image: repeating-linear-gradient(90deg,#1c1209 0 118px,#171008 118px 122px); }
  header { text-align:center; padding:18px 12px 4px; }
  h1 { margin:0; font-size:30px; letter-spacing:3px; color:#e8c87a; }
  header p { margin:4px 0 0; color:#cbb894; font-style:italic; }
  main { display:flex; gap:26px; justify-content:center; align-items:flex-start;
         flex-wrap:wrap; padding:18px 16px 34px; }
  /* ---------- relógio regressivo ---------- */
  .relogio { text-align:center; }
  .mostrador { width:196px; height:196px; margin:0 auto; border-radius:50%;
    background:radial-gradient(circle at 50% 42%, #f6ecd2, #e3d3a8 72%, #c9b078);
    border:12px solid #4a2f18; box-shadow:0 0 0 4px #c9973f, 0 14px 30px rgba(0,0,0,.6);
    position:relative; }
  .mostrador .num { position:absolute; font-weight:bold; color:#3a2612; font-size:19px; }
  .ponteiro { position:absolute; left:50%; bottom:50%; transform-origin:50% 100%;
              background:#3a2612; border-radius:4px; }
  #ponteiro-min { width:6px; height:70px; margin-left:-3px; }
  #ponteiro-seg { width:3px; height:82px; margin-left:-1.5px; background:#b3402e; }
  .eixo { position:absolute; left:50%; top:50%; width:14px; height:14px;
          margin:-7px; border-radius:50%; background:#c9973f; border:2px solid #3a2612; }
  #tempo { font-size:42px; font-weight:bold; letter-spacing:4px; color:#e8c87a;
           margin-top:12px; font-variant-numeric:tabular-nums; }
  #tempo.urgente { color:#e05a41; }
  .botoes button, .placa button { font-family:inherit; cursor:pointer;
    background:#4a2f18; color:#f6ecd2; border:2px solid #c9973f; border-radius:6px;
    padding:8px 16px; font-size:15px; margin:4px 2px; }
  .botoes button:hover, .placa button:hover { background:#5d3c1f; }
  /* ---------- a porta ---------- */
  .batente { background:#120b05; padding:14px; border:6px solid #3a2612;
             box-shadow:0 18px 44px rgba(0,0,0,.7); }
  .porta { width:340px; height:560px; position:relative; overflow:hidden;
    background:repeating-linear-gradient(90deg,#5a3a20 0 64px,#4c3018 64px 68px);
    transition:transform 1.6s ease; transform-origin:left center; }
  .porta.aberta { transform:perspective(900px) rotateY(-72deg); }
  .ferro { position:absolute; left:0; right:0; height:34px; background:#2b2b2e;
           border-top:3px solid #45454a; border-bottom:3px solid #141416; }
  .ferro::after { content:""; position:absolute; inset:8px 14px;
    background:radial-gradient(circle at 8px 50%, #8a8a90 5px, transparent 6px);
    background-size:52px 100%; background-repeat:repeat-x; }
  .macaneta { position:absolute; right:34px; top:272px; width:52px; height:52px;
    border-radius:50%; border:7px solid #c9973f; background:rgba(0,0,0,.25); }
  .fechadura { position:absolute; right:44px; top:338px; width:32px; height:46px;
    background:#c9973f; border-radius:6px 6px 14px 14px; border:2px solid #7a5a1e; }
  .fechadura::before { content:""; position:absolute; left:50%; top:10px;
    width:10px; height:10px; margin-left:-5px; border-radius:50%; background:#241a12; }
  .fechadura::after { content:""; position:absolute; left:50%; top:17px;
    width:6px; height:16px; margin-left:-3px; background:#241a12; }
  .corrente { position:absolute; left:-10px; right:-10px; height:16px;
    background:repeating-radial-gradient(circle at 10px 50%, transparent 0 6px, #55555c 7px 9px, transparent 10px);
    background-size:22px 100%; transform:rotate(-7deg); }
  .cadeado { position:absolute; width:56px; text-align:center; cursor:pointer;
             transition:transform .5s ease; }
  .cadeado .arco { width:34px; height:34px; margin:0 auto -8px; border:8px solid #9a9aa2;
    border-bottom:none; border-radius:20px 20px 0 0; transform-origin:6px 100%;
    transition:transform .6s ease; position:relative; z-index:1; }
  .cadeado .corpo { background:linear-gradient(#e0aa4e,#b57f27); border:2px solid #7a5a1e;
    border-radius:8px; padding:9px 0 7px; color:#3a2612; font-weight:bold; font-size:15px;
    box-shadow:0 6px 12px rgba(0,0,0,.55); }
  .cadeado.selecionado .corpo { outline:3px solid #f6ecd2; }
  .cadeado.aberto .arco { transform:rotate(-38deg) translateY(-4px); }
  .cadeado.aberto { transform:rotate(10deg) translateY(14px); opacity:.85; }
  .cadeado.bloqueado { filter:grayscale(.55) brightness(.75); }
  /* ---------- placa de enigmas ---------- */
  .placa { width:360px; background:#f0e4c4; color:#3a2612; border:8px solid #4a2f18;
           box-shadow:0 14px 34px rgba(0,0,0,.6); padding:16px 20px 20px; }
  .placa h2 { margin:0 0 2px; font-size:21px; }
  .placa .sub { color:#7a5a1e; font-style:italic; margin:0 0 12px; }
  .enigma { padding:8px 10px; border-bottom:1px dashed #b89b5e; cursor:pointer; }
  .enigma:hover { background:#e7d7ab; }
  .enigma.selecionado { background:#e7d7ab; border-left:5px solid #b3402e; }
  .enigma .titulo { font-weight:bold; }
  .enigma .meta { font-size:13px; color:#7a5a1e; }
  .enigma .estado { float:right; font-size:13px; font-weight:bold; }
  #pista { background:#fff8e2; border:1px solid #b89b5e; padding:10px 12px;
           min-height:64px; margin:14px 0 10px; }
  #resposta { width:100%; font-family:inherit; font-size:18px; padding:9px 10px;
              border:2px solid #4a2f18; background:#fffdf4; color:#3a2612; }
  #recado { min-height:44px; font-style:italic; margin-top:10px; }
  #placar { text-align:center; font-size:17px; color:#e8c87a; padding-bottom:26px; }
  @media (max-width:760px){ .porta{width:300px;height:500px} .placa{width:320px} }
</style>
</head>
<body>
<header>
  <h1>ARA 880 · ESCAPE ROOMS</h1>
  <p>O Cofre do Relojoeiro — seis cadeados, sessenta minutos, uma porta.</p>
</header>
<main>
  <section class="relogio" aria-label="Relógio regressivo">
    <div class="mostrador" id="mostrador">
      <div class="ponteiro" id="ponteiro-min"></div>
      <div class="ponteiro" id="ponteiro-seg"></div>
      <div class="eixo"></div>
    </div>
    <div id="tempo">60:00</div>
    <div class="botoes">
      <button id="btn-iniciar">▶ iniciar a fuga</button>
      <button id="btn-pausar">⏸ pausar</button>
      <button id="btn-reiniciar">↺ reiniciar</button>
    </div>
  </section>

  <section class="batente" aria-label="Porta trancada com cadeados">
    <div class="porta" id="porta">
      <div class="ferro" style="top:52px"></div>
      <div class="ferro" style="top:262px"></div>
      <div class="ferro" style="bottom:52px"></div>
      <div class="corrente" style="top:150px"></div>
      <div class="corrente" style="top:392px; transform:rotate(6deg)"></div>
      <div class="macaneta"></div>
      <div class="fechadura"></div>
      <div id="cadeados"></div>
    </div>
  </section>

  <section class="placa" aria-label="Enigmas da sala">
    <h2>Placa dos enigmas</h2>
    <p class="sub">Clique num cadeado ou num enigma. Dica custa +2 min.</p>
    <div id="lista"></div>
    <div id="pista">Carregando a sala…</div>
    <input id="resposta" type="text" placeholder="sua resposta para o enigma escolhido"
           autocomplete="off">
    <div>
      <button id="btn-tentar">🔓 tentar o cadeado</button>
      <button id="btn-dica">💡 pedir dica</button>
    </div>
    <div id="recado"></div>
  </section>
</main>
<div id="placar"></div>

<script>
"use strict";
const POSICOES = [[36,108],[140,86],[238,116],[52,330],[152,356],[244,322]];
let enigmas = [], selecionado = null, respostas = {}, dicasUsadas = {};
let restante = 3600, relogio = null, iniciadoEm = null, gastoBase = 0;

// números do mostrador
const mostrador = document.getElementById("mostrador");
for (let n = 1; n <= 12; n++) {
  const a = n * Math.PI / 6, s = document.createElement("span");
  s.className = "num"; s.textContent = n * 5;
  s.style.left = (86 + 72 * Math.sin(a)) + "px";
  s.style.top = (82 - 72 * Math.cos(a)) + "px";
  mostrador.appendChild(s);
}
function desenharRelogio() {
  const mm = String(Math.floor(restante / 60)).padStart(2, "0");
  const ss = String(restante % 60).padStart(2, "0");
  const el = document.getElementById("tempo");
  el.textContent = mm + ":" + ss;
  el.className = restante <= 300 ? "urgente" : "";
  document.getElementById("ponteiro-min").style.transform =
    "rotate(" + (restante / 10) + "deg)";
  document.getElementById("ponteiro-seg").style.transform =
    "rotate(" + ((restante % 60) * 6) + "deg)";
}
function tempoGastoMin() {
  return Math.round(((3600 - restante) / 60) * 10) / 10;
}
async function post(rota, corpo) {
  const r = await fetch(rota, {method: "POST",
    headers: {"Content-Type": "application/json"}, body: JSON.stringify(corpo)});
  return r.json();
}
function selecionar(id) {
  selecionado = id;
  const e = enigmas.find(x => x.id === id);
  document.getElementById("pista").textContent = e.titulo + " — " + e.pista;
  document.querySelectorAll(".enigma").forEach(el =>
    el.classList.toggle("selecionado", el.dataset.id === id));
  document.querySelectorAll(".cadeado").forEach(el =>
    el.classList.toggle("selecionado", el.dataset.id === id));
  document.getElementById("resposta").focus();
}
function montar(estados) {
  const lista = document.getElementById("lista"), cad = document.getElementById("cadeados");
  lista.innerHTML = ""; cad.innerHTML = "";
  enigmas.forEach((e, i) => {
    const estado = estados ? estados[e.id] : (e.depende_de.length ? "bloqueado" : "aguardando");
    const div = document.createElement("div");
    div.className = "enigma" + (e.id === selecionado ? " selecionado" : "");
    div.dataset.id = e.id;
    div.innerHTML = "<span class='estado'>" + estado + "</span>" +
      "<span class='titulo'>" + (i + 1) + ". " + e.titulo + "</span><br>" +
      "<span class='meta'>" + e.minutos + " min · dificuldade " + e.dificuldade +
      "/5" + (e.depende_de.length ? " · depende de " + e.depende_de.join(", ") : "") +
      "</span>";
    div.onclick = () => selecionar(e.id);
    lista.appendChild(div);
    const c = document.createElement("div");
    c.className = "cadeado" + (estado === "resolvido" ? " aberto" : "") +
                  (estado === "bloqueado" ? " bloqueado" : "") +
                  (e.id === selecionado ? " selecionado" : "");
    c.dataset.id = e.id;
    c.style.left = POSICOES[i][0] + "px"; c.style.top = POSICOES[i][1] + "px";
    c.title = e.titulo;
    c.innerHTML = "<div class='arco'></div><div class='corpo'>" +
                  (estado === "resolvido" ? "🔓" : "🔒") + " " + (i + 1) + "</div>";
    c.onclick = () => selecionar(e.id);
    cad.appendChild(c);
  });
}
async function tentar() {
  if (!selecionado) return;
  const texto = document.getElementById("resposta").value.trim();
  if (!texto) return;
  const antes = Object.assign({}, respostas);
  respostas[selecionado] = texto;
  const v = await post("/api/validar", {respostas: respostas,
    dicas_usadas: dicasUsadas, tempo_gasto_min: tempoGastoMin()});
  const recado = document.getElementById("recado");
  if (v.erro) { recado.textContent = v.erro; respostas = antes; return; }
  const estado = v.estado_por_enigma[selecionado];
  if (estado === "resolvido") {
    recado.textContent = "Clac! O cadeado abriu. " + v.cadeados_abertos +
      "/" + v.cadeados_total + " abertos · " + v.pontuacao + " pontos.";
    document.getElementById("resposta").value = "";
    if (v.proximo_enigma) selecionar(v.proximo_enigma);
  } else if (estado === "bloqueado") {
    recado.textContent = "Esse cadeado ainda está preso pela corrente: " +
      "resolva os enigmas anteriores primeiro.";
    respostas = antes;
  } else {
    recado.textContent = "A chave girou e nada… resposta incorreta. Tente de novo.";
    respostas = antes;
  }
  montar(v.estado_por_enigma);
  document.getElementById("placar").textContent =
    "cadeados " + v.cadeados_abertos + "/" + v.cadeados_total +
    " · dicas " + v.dicas_usadas_total + " (+" + v.penalidade_dicas_min +
    " min) · tempo efetivo " + v.tempo_efetivo_min + "/" +
    v.tempo_limite_min + " min · " + v.pontuacao + " pontos";
  if (v.escapou) {
    document.getElementById("porta").classList.add("aberta");
    clearInterval(relogio); relogio = null;
    recado.textContent = "A PORTA SE ABRIU! Vocês escaparam com " +
      v.tempo_restante_min + " min de folga e " + v.pontuacao + " pontos.";
  }
}
async function pedirDica() {
  if (!selecionado) return;
  const nivel = (dicasUsadas[selecionado] || 0) + 1;
  if (nivel > 3) {
    document.getElementById("recado").textContent =
      "As três dicas deste enigma já foram usadas.";
    return;
  }
  const d = await post("/api/dica", {enigma: selecionado, nivel: nivel});
  if (d.erro) { document.getElementById("recado").textContent = d.erro; return; }
  dicasUsadas[selecionado] = nivel;
  restante = Math.max(0, restante - d.custo_min * 60);
  desenharRelogio();
  document.getElementById("recado").textContent =
    "Dica " + d.rotulo + " (" + nivel + "/3, −" + d.custo_min +
    " min no relógio): " + d.dica;
}
document.getElementById("btn-tentar").onclick = tentar;
document.getElementById("btn-dica").onclick = pedirDica;
document.getElementById("resposta").addEventListener("keydown", e => {
  if (e.key === "Enter") tentar();
});
document.getElementById("btn-iniciar").onclick = () => {
  if (relogio) return;
  relogio = setInterval(() => {
    if (restante > 0) { restante--; desenharRelogio(); }
    if (restante === 0) {
      clearInterval(relogio); relogio = null;
      document.getElementById("recado").textContent =
        "O relógio zerou. O relojoeiro volta amanhã…";
    }
  }, 1000);
};
document.getElementById("btn-pausar").onclick = () => {
  clearInterval(relogio); relogio = null;
};
document.getElementById("btn-reiniciar").onclick = () => location.reload();

fetch("/api/demo").then(r => r.json()).then(d => {
  enigmas = d.enigmas;
  restante = d.tempo_limite_min * 60;
  montar(null);
  selecionar(enigmas[0].id);
  desenharRelogio();
  document.getElementById("placar").textContent =
    "caminho crítico " + d.analise.caminho_critico_min + " min · estimado " +
    d.analise.tempo_estimado_min + " min para " + d.jogadores +
    " jogadores · gargalo: " + d.analise.gargalo.titulo;
});
</script>
</body>
</html>
"""
