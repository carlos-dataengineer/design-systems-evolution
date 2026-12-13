/*
 * Desempenho adaptativo do Design Systems Evolution.
 *
 * Coloque este arquivo INLINE no <head>, antes do CSS, para não haver piscada:
 *   <script>…conteúdo deste arquivo…</script>
 *
 * Ele classifica o aparelho em três níveis e marca o <html>:
 *   data-desempenho="alto"   todos os efeitos (3D, vídeo, vidro, parallax)
 *   data-desempenho="medio"  efeitos leves; sem 3D e sem vídeo de fundo
 *   data-desempenho="leve"   só o essencial: mesma identidade visual, sem efeitos caros
 *
 * Também marca data-movimento="reduzido" quando o sistema pede menos movimento,
 * pausa as animações quando a aba fica escondida e as que estão fora da tela.
 *
 * Teste cada nível na URL: ?desempenho=leve | medio | alto (fica salvo na sessão).
 *
 * No JavaScript do site:
 *   desempenho.nivel()            → "alto" | "medio" | "leve"
 *   desempenho.permite("3d")      → true só no nível alto ("video", "vidro", "parallax", "particulas" também)
 *   desempenho.dpr()              → densidade de pixels limitada para canvas/WebGL (2, 1.5 ou 1)
 *   desempenho.aoMudar(fn)        → chamada quando o nível desce (ex.: desligar o 3D)
 */
(function () {
  "use strict";
  var html = document.documentElement;
  var nav = window.navigator || {};
  var rede = nav.connection || {};
  var ORDEM = ["leve", "medio", "alto"];
  var PERMITE = {
    alto: { "3d": 1, video: 1, vidro: 1, parallax: 1, particulas: 1 },
    medio: { vidro: 1, parallax: 1 },
    leve: {}
  };
  var ouvintes = [];

  function salvo() {
    try {
      var p = new URLSearchParams(window.location.search).get("desempenho");
      if (p && ORDEM.indexOf(p) >= 0) { sessionStorage.setItem("desempenho", p); return p; }
      return sessionStorage.getItem("desempenho");
    } catch (e) { return null; }
  }

  function estimar() {
    var pontos = 0;
    var memoria = nav.deviceMemory || 4;          // GB (Chrome, Edge, Android)
    var nucleos = nav.hardwareConcurrency || 4;
    if (memoria <= 2) pontos += 2; else if (memoria <= 4) pontos += 1;
    if (nucleos <= 2) pontos += 2; else if (nucleos <= 4) pontos += 1;
    if (rede.saveData) pontos += 3;
    if (/(^|-)2g|3g/.test(rede.effectiveType || "")) pontos += 2;
    if (!suportaWebGL()) pontos += 2;
    return pontos >= 4 ? "leve" : pontos >= 2 ? "medio" : "alto";
  }

  function suportaWebGL() {
    try {
      var c = document.createElement("canvas");
      var gl = c.getContext("webgl", { failIfMajorPerformanceCaveat: true }) ||
               c.getContext("experimental-webgl", { failIfMajorPerformanceCaveat: true });
      return !!gl;
    } catch (e) { return false; }
  }

  function aplicar(nivel) {
    if (html.getAttribute("data-desempenho") === nivel) return;
    html.setAttribute("data-desempenho", nivel);
    for (var i = 0; i < ouvintes.length; i++) { try { ouvintes[i](nivel); } catch (e) {} }
  }

  var fixo = salvo();
  aplicar(fixo || estimar());

  var reduzido = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)");
  function movimento() { html.setAttribute("data-movimento", reduzido && reduzido.matches ? "reduzido" : "normal"); }
  movimento();
  if (reduzido && reduzido.addEventListener) reduzido.addEventListener("change", movimento);

  // Medição real: conta os quadros por 2 segundos depois que a página carrega.
  // Se o aparelho não sustentar a fluidez, o nível só desce (nunca sobe sozinho).
  function medir() {
    if (fixo || document.hidden || !window.requestAnimationFrame) return;
    var quadros = 0, inicio = performance.now(), lentos = 0, anterior = inicio;
    function passo(agora) {
      quadros++;
      if (agora - anterior > 50) lentos++;            // quadro acima de 50 ms = engasgo visível
      anterior = agora;
      if (agora - inicio < 2000) { requestAnimationFrame(passo); return; }
      var fps = quadros * 1000 / (agora - inicio);
      var atual = ORDEM.indexOf(html.getAttribute("data-desempenho"));
      if ((fps < 30 || lentos > 8) && atual > 0) aplicar("leve");
      else if ((fps < 48 || lentos > 3) && atual > 1) aplicar("medio");
    }
    requestAnimationFrame(passo);
  }
  if (document.readyState === "complete") setTimeout(medir, 600);
  else window.addEventListener("load", function () { setTimeout(medir, 600); });

  // Aba escondida: pausa tudo.
  document.addEventListener("visibilitychange", function () {
    html.classList.toggle("pausado", document.hidden);
  });

  // Elementos animados fora da tela ficam pausados (marque com data-anima).
  function observar() {
    if (!("IntersectionObserver" in window)) return;
    var io = new IntersectionObserver(function (itens) {
      itens.forEach(function (i) { i.target.classList.toggle("fora-da-tela", !i.isIntersecting); });
    }, { rootMargin: "200px" });
    document.querySelectorAll("[data-anima]").forEach(function (el) { io.observe(el); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", observar);
  else observar();

  window.desempenho = {
    nivel: function () { return html.getAttribute("data-desempenho"); },
    permite: function (efeito) {
      if (html.getAttribute("data-movimento") === "reduzido" && (efeito === "parallax" || efeito === "particulas")) return false;
      return !!PERMITE[this.nivel()][efeito];
    },
    dpr: function () {
      var max = { alto: 2, medio: 1.5, leve: 1 }[this.nivel()];
      return Math.min(window.devicePixelRatio || 1, max);
    },
    aoMudar: function (fn) { if (typeof fn === "function") ouvintes.push(fn); }
  };
})();
