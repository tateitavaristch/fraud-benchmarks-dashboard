"use strict";
// Dashboard estático sem dependências. Lê data/benchmarks.json quando servido
// por HTTP; em file:// usa a cópia embutida de data/benchmarks.js.
const CATEGORIAS = {
  taxa_global: "Taxa global", sofisticacao: "Sofisticação",
  comportamento: "Comportamento", setor: "Setores",
  setor_crescimento: "Setores — crescimento",
  tipologia_primeira_parte: "Tipologias — primeira parte",
  tipologia_terceira_parte: "Tipologias — terceira parte",
  tipologia_geral: "Tipologias — geral (2024)",
  crescimento_tipologia: "Tipologias — crescimento",
  documento: "Documentos", regiao_variacao: "Regiões — variação",
  pais: "Países", pais_crescimento: "Países — crescimento",
  deepfake_regiao: "Deepfake — crescimento regional",
  deepfake_brasil: "Deepfake — Brasil", pesquisa: "Pesquisa (autorrelato)",
  cripto: "Cripto", cripto_pesquisa: "Cripto — pesquisa",
  igaming: "iGaming", igaming_etapa: "iGaming — etapas",
  igaming_ameaca: "iGaming — ameaças", igaming_regiao: "iGaming — regiões",
  verificacao: "Verificação", apac: "APAC", apac_setor: "APAC — setores",
  apac_pais: "APAC — países",
};

const fmt = (r) => {
  const v = Number(r.valor).toLocaleString("pt-BR", { maximumFractionDigits: 2 });
  return `${v} ${r.unidade}`;
};
const esc = (s) => String(s).replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function barChart(el, rows, labelFn) {
  const max = Math.max(...rows.map((r) => Math.abs(r.valor)), 1);
  el.innerHTML = rows.map((r) => `
    <div class="bar-row">
      <div class="bar-label">${esc(labelFn(r))}</div>
      <div class="bar-track"><div class="bar-fill${r.valor < 0 ? " neg" : ""}"
        style="width:${Math.max(Math.abs(r.valor) / max * 100, 1)}%"></div></div>
      <div class="bar-value">${esc(fmt(r))}</div>
    </div>`).join("");
}

function renderKpis(data) {
  const pick = (id) => data.find((r) => r.id === id);
  const cards = [
    ["bm-004", "Taxa global de fraude de identidade (2025)"],
    ["bm-006", "Ataques em múltiplas etapas (2025)"],
    ["bm-010", "Fraude depois do KYC (2024)"],
    ["bm-069", "Deepfake no Brasil vs. EUA (Q1/2025)"],
  ];
  document.getElementById("kpis").innerHTML = cards.map(([id, label]) => {
    const r = pick(id);
    return `<div class="kpi"><div class="value">${esc(fmt(r))}</div>
      <div class="label">${esc(label)}</div>
      <div class="src">Fonte: <a href="${esc(r.fonte_url)}">${esc(r.relatorio)}</a></div></div>`;
  }).join("");
}

function init(data) {
  renderKpis(data);
  barChart(document.getElementById("chart-global"),
    data.filter((r) => r.categoria === "taxa_global"),
    (r) => String(r.ano_referencia));

  const selCat = document.getElementById("f-categoria");
  const selAno = document.getElementById("f-ano");
  const busca = document.getElementById("f-busca");
  selCat.innerHTML = `<option value="">Todas</option>` +
    [...new Set(data.map((r) => r.categoria))].sort()
      .map((c) => `<option value="${esc(c)}">${esc(CATEGORIAS[c] || c)}</option>`).join("");
  selCat.value = "setor";
  selAno.innerHTML = `<option value="">Todos</option>` +
    [...new Set(data.map((r) => r.ano_referencia))].sort()
      .map((a) => `<option value="${a}">${a}</option>`).join("");

  function apply() {
    const q = busca.value.trim().toLowerCase();
    const rows = data.filter((r) =>
      (!selCat.value || r.categoria === selCat.value) &&
      (!selAno.value || r.ano_referencia === Number(selAno.value)) &&
      (!q || `${r.dimensao} ${r.metrica}`.toLowerCase().includes(q)));
    document.getElementById("count").textContent =
      `${rows.length} de ${data.length} registros`;
    // Gráfico só quando a unidade é única, para não misturar escalas.
    const units = new Set(rows.map((r) => r.unidade));
    const chart = document.getElementById("chart-explore");
    if (rows.length && units.size === 1 && rows.length <= 30) {
      chart.style.display = "";
      barChart(chart, [...rows].sort((a, b) => b.valor - a.valor),
        (r) => `${r.dimensao} (${r.periodo})`);
    } else {
      chart.style.display = "none";
      chart.innerHTML = "";
    }
    document.getElementById("rows").innerHTML = rows.map((r) => `<tr>
      <td>${esc(r.metrica)}</td><td>${esc(r.dimensao)}</td><td>${esc(r.periodo)}</td>
      <td class="valor">${esc(fmt(r))}</td>
      <td><a href="${esc(r.fonte_url)}">${esc(r.relatorio)}</a></td>
      <td>${esc(r.nota_metodo)}</td></tr>`).join("");
  }
  [selCat, selAno].forEach((el) => el.addEventListener("change", apply));
  busca.addEventListener("input", apply);
  apply();
}

fetch("data/benchmarks.json")
  .then((res) => { if (!res.ok) throw new Error(res.status); return res.json(); })
  .then((payload) => init(payload.registros))
  .catch(() => init(window.BENCHMARKS || []));
