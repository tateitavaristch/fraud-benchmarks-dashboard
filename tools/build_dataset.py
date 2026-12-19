#!/usr/bin/env python3
"""Gera data/benchmarks.csv, .json e .js a partir dos registros curados abaixo.

Cada registro é um número público dos relatórios Sumsub, transcrito de páginas
oficiais (ver docs/metodo-e-fontes.md). Nenhum texto ou gráfico foi copiado.
Rodar: python3 tools/build_dataset.py
"""
import csv
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

R2025 = ("Identity Fraud Report 2025–2026", 2025, "https://sumsub.com/fraud-report-2025/")
R2024 = ("Identity Fraud Report 2024", 2024, "https://sumsub.com/fraud-report-2024/")
CRYPTO = ("Crypto Industry Report 2025", 2025, "https://sumsub.com/lp/crypto-report/")
IGAMING = ("State of Identity Verification in the iGaming Industry 2025", 2025,
           "https://sumsub.com/igaming-report-2025/")
APAC = ("APAC Identity Fraud Report 2024", 2024,
        "https://sumsub.com/files/apac_identity_fraud_report_2024.pdf")

BASE = "Base de verificações da Sumsub; não é estatística nacional."
SURVEY25 = "Pesquisa Fraud Exposure Survey 2025 (300+ profissionais, 1.200+ usuários); autorrelato."
SURVEY24 = "Pesquisa Fraud Exposure Survey 2024 (200+ profissionais, 1.000+ usuários); autorrelato."
SHARE = "Participação dentro do recorte indicado; participação não é probabilidade."
GROWTH = "Variação percentual ano a ano publicada pelo relatório."

# (categoria, metrica, dimensao_tipo, dimensao, ano_referencia, periodo, valor, unidade, fonte, nota)
ROWS = [
    # Série global
    ("taxa_global", "Taxa global de fraude de identidade", "global", "Global", 2021, "2021", 1.1, "% das verificações", R2024, BASE),
    ("taxa_global", "Taxa global de fraude de identidade", "global", "Global", 2023, "2023", 2.0, "% das verificações", R2025, BASE),
    ("taxa_global", "Taxa global de fraude de identidade", "global", "Global", 2024, "2024", 2.6, "% das verificações", R2025, BASE),
    ("taxa_global", "Taxa global de fraude de identidade", "global", "Global", 2025, "2025", 2.2, "% das verificações", R2025, BASE),
    ("sofisticacao", "Ataques em múltiplas etapas", "tipologia", "Múltiplas etapas", 2024, "2024", 10, "% da fraude de identidade", R2025, SHARE),
    ("sofisticacao", "Ataques em múltiplas etapas", "tipologia", "Múltiplas etapas", 2025, "2025", 28, "% da fraude de identidade", R2025, SHARE),
    ("sofisticacao", "Crescimento da fraude sofisticada", "tipologia", "Fraude sofisticada", 2025, "2024–2025", 180, "% ano a ano", R2025, GROWTH),
    ("sofisticacao", "Forja documental assistida por IA", "documento", "Documentos falsos", 2024, "2024", 0, "% dos documentos falsos", R2025, SHARE),
    ("sofisticacao", "Forja documental assistida por IA", "documento", "Documentos falsos", 2025, "2025", 2, "% dos documentos falsos", R2025, SHARE),
    ("comportamento", "Fraude depois do KYC (pós-onboarding)", "etapa", "Pós-KYC", 2024, "2023–2024", 76, "% das tentativas de fraude", R2024, SHARE),
    # Setores 2025
    ("setor", "Taxa de fraude de identidade por setor", "setor", "Mídia online e dating", 2025, "2025", 6.3, "% das verificações", R2025, BASE),
    ("setor", "Taxa de fraude de identidade por setor", "setor", "Serviços financeiros", 2025, "2025", 2.7, "% das verificações", R2025, BASE),
    ("setor", "Taxa de fraude de identidade por setor", "setor", "Cripto", 2025, "2025", 2.2, "% das verificações", R2025, BASE),
    ("setor", "Taxa de fraude de identidade por setor", "setor", "Serviços profissionais", 2025, "2025", 1.6, "% das verificações", R2025, BASE),
    ("setor", "Taxa de fraude de identidade por setor", "setor", "Videogames", 2025, "2025", 1.6, "% das verificações", R2025, BASE),
    # Setores 2024
    ("setor", "Taxa de fraude de identidade por setor", "setor", "Dating", 2024, "2024", 8.9, "% das verificações", R2024, BASE + " Categorias de setor mudaram entre relatórios; comparar com cautela."),
    ("setor", "Taxa de fraude de identidade por setor", "setor", "Mídia online", 2024, "2024", 7.7, "% das verificações", R2024, BASE + " Categorias de setor mudaram entre relatórios; comparar com cautela."),
    ("setor", "Taxa de fraude de identidade por setor", "setor", "Bancos e seguros", 2024, "2024", 2.7, "% das verificações", R2024, BASE),
    ("setor", "Taxa de fraude de identidade por setor", "setor", "Videogames", 2024, "2024", 2.3, "% das verificações", R2024, BASE),
    ("setor", "Taxa de fraude de identidade por setor", "setor", "Cripto", 2024, "2024", 2.2, "% das verificações", R2024, BASE),
    ("setor_crescimento", "Crescimento da fraude por setor", "setor", "Dating", 2024, "2023–2024", 265, "% ano a ano", R2024, GROWTH),
    ("setor_crescimento", "Crescimento da fraude por setor", "setor", "Mídia online", 2024, "2023–2024", 180, "% ano a ano", R2024, GROWTH),
    ("setor_crescimento", "Crescimento da fraude por setor", "setor", "Bancos e seguros", 2024, "2023–2024", 162, "% ano a ano", R2024, GROWTH),
    ("setor_crescimento", "Crescimento da fraude por setor", "setor", "Fintech", 2024, "2023–2024", 156, "% ano a ano", R2024, GROWTH),
    ("setor_crescimento", "Crescimento da fraude por setor", "setor", "Edtech", 2024, "2023–2024", 144, "% ano a ano", R2024, GROWTH),
    # Tipologias primeira parte 2025
    ("tipologia_primeira_parte", "Participação na fraude de primeira parte", "tipologia", "Identidade sintética", 2025, "2025", 21, "% da fraude de primeira parte", R2025, SHARE),
    ("tipologia_primeira_parte", "Participação na fraude de primeira parte", "tipologia", "Abuso de chargeback", 2025, "2025", 16, "% da fraude de primeira parte", R2025, SHARE),
    ("tipologia_primeira_parte", "Participação na fraude de primeira parte", "tipologia", "Fraude de aplicação", 2025, "2025", 14, "% da fraude de primeira parte", R2025, SHARE),
    ("tipologia_primeira_parte", "Participação na fraude de primeira parte", "tipologia", "Deepfake", 2025, "2025", 11, "% da fraude de primeira parte", R2025, SHARE),
    ("tipologia_primeira_parte", "Participação na fraude de primeira parte", "tipologia", "Mula de dinheiro", 2025, "2025", 11, "% da fraude de primeira parte", R2025, SHARE),
    # Tipologias terceira parte 2025
    ("tipologia_terceira_parte", "Participação na fraude de terceira parte", "tipologia", "Roubo de identidade", 2025, "2025", 28, "% da fraude de terceira parte", R2025, SHARE),
    ("tipologia_terceira_parte", "Participação na fraude de terceira parte", "tipologia", "Tomada de conta (ATO)", 2025, "2025", 19, "% da fraude de terceira parte", R2025, SHARE),
    ("tipologia_terceira_parte", "Participação na fraude de terceira parte", "tipologia", "Teste de cartão", 2025, "2025", 17, "% da fraude de terceira parte", R2025, SHARE),
    ("tipologia_terceira_parte", "Participação na fraude de terceira parte", "tipologia", "Engenharia social", 2025, "2025", 16, "% da fraude de terceira parte", R2025, SHARE),
    ("tipologia_terceira_parte", "Participação na fraude de terceira parte", "tipologia", "Ataques de bots", 2025, "2025", 12, "% da fraude de terceira parte", R2025, SHARE),
    # Tipologias 2024
    ("tipologia_geral", "Participação nas tentativas de fraude", "tipologia", "Documentos forjados", 2024, "2024", 50, "% das tentativas", R2024, SHARE + " Recorte geral, não comparável direto com primeira/terceira parte de 2025."),
    ("tipologia_geral", "Participação nas tentativas de fraude", "tipologia", "Chargeback", 2024, "2024", 15, "% das tentativas", R2024, SHARE),
    ("tipologia_geral", "Participação nas tentativas de fraude", "tipologia", "Tomada de conta (ATO)", 2024, "2024", 12, "% das tentativas", R2024, SHARE),
    ("tipologia_geral", "Participação nas tentativas de fraude", "tipologia", "Deepfake", 2024, "2024", 7, "% das tentativas", R2024, SHARE),
    ("tipologia_geral", "Participação nas tentativas de fraude", "tipologia", "Rede fraudulenta", 2024, "2024", 4, "% das tentativas", R2024, SHARE),
    ("crescimento_tipologia", "Crescimento de deepfakes detectados", "tipologia", "Deepfake", 2024, "2023–2024", 4, "vezes (x)", R2024, "Múltiplo publicado pelo relatório."),
    ("crescimento_tipologia", "Crescimento de tomadas de conta", "tipologia", "Tomada de conta (ATO)", 2024, "2023–2024", 250, "% ano a ano", R2024, GROWTH),
    ("crescimento_tipologia", "Crescimento de fraude com deepfake (todos os setores)", "tipologia", "Deepfake", 2025, "Q1/2024–Q1/2025", 700, "% ano a ano", IGAMING, GROWTH),
    ("crescimento_tipologia", "Crescimento de documento de identidade sintética", "tipologia", "Identidade sintética", 2025, "Q1/2024–Q1/2025", 195, "% ano a ano", IGAMING, GROWTH),
    # Documentos
    ("documento", "Participação entre documentos forjados", "documento", "Carteira de identidade", 2025, "2025", 72, "% dos documentos forjados", R2025, SHARE),
    ("documento", "Participação entre documentos forjados", "documento", "Passaporte", 2025, "2025", 13, "% dos documentos forjados", R2025, SHARE),
    ("documento", "Participação entre documentos forjados", "documento", "Carteira de motorista", 2025, "2025", 10, "% dos documentos forjados", R2025, SHARE),
    # Regiões 2025 variação
    ("regiao_variacao", "Variação da fraude de identidade por região", "regiao", "Oriente Médio", 2025, "2024–2025", 19.8, "% ano a ano", R2025, GROWTH),
    ("regiao_variacao", "Variação da fraude de identidade por região", "regiao", "APAC", 2025, "2024–2025", 16.4, "% ano a ano", R2025, GROWTH),
    ("regiao_variacao", "Variação da fraude de identidade por região", "regiao", "América Latina e Caribe", 2025, "2024–2025", 13.3, "% ano a ano", R2025, GROWTH),
    ("regiao_variacao", "Variação da fraude de identidade por região", "regiao", "África", 2025, "2024–2025", 9.3, "% ano a ano", R2025, GROWTH),
    ("regiao_variacao", "Variação da fraude de identidade por região", "regiao", "Europa", 2025, "2024–2025", -14.6, "% ano a ano", R2025, GROWTH),
    ("regiao_variacao", "Variação da fraude de identidade por região", "regiao", "América do Norte", 2025, "2024–2025", -5.5, "% ano a ano", R2025, GROWTH),
    # Países 2025
    ("pais", "Taxa de fraude de identidade por país", "pais", "Iraque", 2025, "2025", 9.7, "% das verificações", R2025, BASE + " Reflete também volume de clientes no país."),
    ("pais", "Taxa de fraude de identidade por país", "pais", "Paquistão", 2025, "2025", 5.9, "% das verificações", R2025, BASE),
    ("pais", "Taxa de fraude de identidade por país", "pais", "Tanzânia", 2025, "2025", 5.0, "% das verificações", R2025, BASE),
    ("pais", "Taxa de fraude de identidade por país", "pais", "Argentina", 2025, "2025", 3.8, "% das verificações", R2025, BASE + " Maior taxa da América Latina no relatório."),
    ("pais", "Taxa de fraude de identidade por país", "pais", "Letônia", 2025, "2025", 3.7, "% das verificações", R2025, BASE),
    ("pais", "Taxa de fraude de identidade por país", "pais", "Estados Unidos", 2025, "2025", 1.4, "% das verificações", R2025, BASE),
    ("pais", "Taxa de fraude de identidade por país", "pais", "Indonésia", 2024, "2024", 6.02, "% das verificações", R2024, BASE + " Maior taxa geral em 2024."),
    ("pais_crescimento", "Crescimento da fraude por país", "pais", "Argentina", 2024, "2023–2024", 509, "% ano a ano", R2024, GROWTH + " Maior aumento ano a ano em 2024."),
    # Deepfake crescimento regional 2024
    ("deepfake_regiao", "Crescimento de deepfake por região", "regiao", "Oriente Médio", 2024, "2023–2024", 643, "% ano a ano", R2024, GROWTH),
    ("deepfake_regiao", "Crescimento de deepfake por região", "regiao", "África", 2024, "2023–2024", 393, "% ano a ano", R2024, GROWTH),
    ("deepfake_regiao", "Crescimento de deepfake por região", "regiao", "América Latina e Caribe", 2024, "2023–2024", 255, "% ano a ano", R2024, GROWTH),
    ("deepfake_regiao", "Crescimento de deepfake por região", "regiao", "APAC", 2024, "2023–2024", 194, "% ano a ano", R2024, GROWTH),
    ("deepfake_regiao", "Crescimento de deepfake por região", "regiao", "EUA e Canadá", 2024, "2023–2024", 171, "% ano a ano", R2024, GROWTH),
    ("deepfake_regiao", "Crescimento de deepfake por região", "regiao", "Europa", 2024, "2023–2024", 142, "% ano a ano", R2024, GROWTH),
    ("deepfake_regiao", "Crescimento de deepfake por país", "pais", "Coreia do Sul", 2024, "2023–2024", 735, "% ano a ano", R2024, GROWTH + " Maior crescimento por país."),
    ("deepfake_brasil", "Taxa de deepfake do Brasil vs. Estados Unidos", "pais", "Brasil", 2025, "Q1/2025", 5, "vezes a taxa dos EUA (x)", IGAMING, "Múltiplo relativo publicado; não é taxa absoluta."),
    ("deepfake_brasil", "Taxa de deepfake do Brasil vs. Alemanha", "pais", "Brasil", 2025, "Q1/2025", 10, "vezes a taxa da Alemanha (x)", IGAMING, "Múltiplo relativo publicado; não é taxa absoluta."),
    # Pesquisa
    ("pesquisa", "Empresas vítimas de fraude (autorrelato)", "pesquisa", "Empresas", 2025, "2025", 40, "% dos respondentes", R2025, SURVEY25),
    ("pesquisa", "Usuários vítimas de fraude (autorrelato)", "pesquisa", "Usuários finais", 2025, "2025", 52, "% dos respondentes", R2025, SURVEY25),
    ("pesquisa", "Acreditam que fraude será cada vez mais movida por IA", "pesquisa", "Respondentes", 2025, "2025", 75, "% dos respondentes", R2025, SURVEY25),
    ("pesquisa", "Empresas que relataram aumento de fraude", "pesquisa", "Empresas", 2024, "2024", 67, "% dos respondentes", R2024, SURVEY24),
    ("pesquisa", "Perda média por evento de fraude", "pesquisa", "Empresas", 2024, "2024", 300000, "US$ por evento", R2024, SURVEY24),
    # Cripto
    ("cripto", "Taxa de sucesso de verificação global (cripto)", "verificacao", "Cripto global", 2025, "2023–2024", 93.39, "% de sucesso", CRYPTO, BASE),
    ("cripto", "Melhora média de aprovação com verificação sem documento", "verificacao", "Document-free", 2025, "2023–2024", 3.6, "pontos percentuais (média)", CRYPTO, BASE),
    ("cripto", "Crescimento da fraude no setor cripto", "setor", "Cripto", 2025, "2023–2024", 48, "% no período", CRYPTO, GROWTH),
    ("cripto", "Fraude ligada a forja documental (cripto)", "tipologia", "Forja documental", 2025, "2023–2024", 30.8, "% (recorte do relatório)", CRYPTO, SHARE),
    ("cripto", "Taxa de aprovação de verificação", "pais", "Hong Kong", 2025, "2023–2024", 98, "% de aprovação", CRYPTO, BASE + " Melhor taxa citada na cobertura do relatório."),
    ("cripto_pesquisa", "Empresas que esperavam regulação mais rígida", "pesquisa", "Empresas cripto", 2025, "2025", 60, "% dos respondentes", CRYPTO, "Pesquisa com 300+ empresas do setor; autorrelato."),
    ("cripto_pesquisa", "Empresas que gostariam de ter priorizado KYC robusto mais cedo", "pesquisa", "Empresas cripto", 2025, "2024", 53, "% dos respondentes", CRYPTO, "Pesquisa com 300+ empresas do setor; autorrelato."),
    # iGaming
    ("igaming", "Taxa de fraude de identidade no iGaming", "setor", "iGaming", 2023, "2023", 0.70, "% das verificações", IGAMING, BASE),
    ("igaming", "Taxa de fraude de identidade no iGaming", "setor", "iGaming", 2025, "início de 2025", 1.39, "% das verificações", IGAMING, BASE),
    ("igaming", "Operadores que relataram aumento de tentativas de fraude", "pesquisa", "Operadores iGaming", 2025, "ano anterior", 82.9, "% dos operadores", IGAMING, "Pesquisa com 100+ operadores; autorrelato."),
    ("igaming_etapa", "Etapa mais atacada segundo operadores", "etapa", "Depósito", 2025, "2025", 41.9, "% dos operadores", IGAMING, SHARE),
    ("igaming_etapa", "Etapa mais atacada segundo operadores", "etapa", "Registro/onboarding", 2025, "2025", 23.8, "% dos operadores", IGAMING, SHARE),
    ("igaming_etapa", "Etapa mais atacada segundo operadores", "etapa", "Saque", 2025, "2025", 22.9, "% dos operadores", IGAMING, SHARE),
    ("igaming_etapa", "Etapa mais atacada segundo operadores", "etapa", "Atividade em jogo", 2025, "2025", 11.4, "% dos operadores", IGAMING, SHARE),
    ("igaming_ameaca", "Ameaças mais citadas por operadores", "tipologia", "Fraude de identidade", 2025, "2025", 64.8, "% dos operadores", IGAMING, SHARE),
    ("igaming_ameaca", "Ameaças mais citadas por operadores", "tipologia", "Lavagem de dinheiro", 2025, "2025", 64.8, "% dos operadores", IGAMING, SHARE),
    ("igaming_ameaca", "Ameaças mais citadas por operadores", "tipologia", "Abuso de bônus", 2025, "2025", 63.8, "% dos operadores", IGAMING, SHARE),
    ("igaming_ameaca", "Ameaças mais citadas por operadores", "tipologia", "Fraude de pagamentos", 2025, "2025", 31.4, "% dos operadores", IGAMING, SHARE),
    ("igaming_ameaca", "Ameaças mais citadas por operadores", "tipologia", "Tomada de conta (ATO)", 2025, "2025", 23.8, "% dos operadores", IGAMING, SHARE),
    ("igaming", "Operadores que encontraram crescimento de documentos falsos por IA", "pesquisa", "Operadores iGaming", 2025, "2025", 78, "% dos operadores", IGAMING, "Pesquisa com 100+ operadores; autorrelato."),
    ("igaming_regiao", "Taxa de fraude no iGaming — América Latina", "regiao", "América Latina", 2024, "2024", 0.88, "% das verificações", IGAMING, BASE),
    ("igaming_regiao", "Taxa de fraude no iGaming — América Latina", "regiao", "América Latina", 2025, "2025", 1.16, "% das verificações", IGAMING, BASE),
    ("verificacao", "Tempo médio de verificação (iGaming)", "verificacao", "iGaming", 2023, "2023", 32, "segundos", IGAMING, BASE),
    ("verificacao", "Tempo médio de verificação (iGaming)", "verificacao", "iGaming", 2025, "2025", 25, "segundos", IGAMING, BASE),
    ("verificacao", "Taxa média global de aprovação (iGaming)", "verificacao", "iGaming", 2023, "2023", 78.58, "% de aprovação", IGAMING, BASE),
    ("verificacao", "Taxa média global de aprovação (iGaming)", "verificacao", "iGaming", 2025, "2025", 88.25, "% de aprovação", IGAMING, BASE),
    # APAC
    ("apac", "Crescimento da fraude de identidade na APAC", "regiao", "APAC", 2024, "2024", 121, "% ano a ano", APAC, GROWTH),
    ("apac", "Crescimento da fraude de identidade por país (APAC)", "pais", "Singapura", 2024, "2024", 207, "% ano a ano", APAC, GROWTH),
    ("apac_setor", "Taxa de fraude por setor na APAC", "setor", "Trading (APAC)", 2024, "2024", 4.8, "% das verificações", APAC, BASE),
    ("apac_setor", "Taxa de fraude por setor na APAC", "setor", "Fintech (APAC)", 2024, "2024", 4.5, "% das verificações", APAC, BASE),
    ("apac_setor", "Taxa de fraude por setor na APAC", "setor", "Videogames (APAC)", 2024, "2024", 4.1, "% das verificações", APAC, BASE),
    ("apac_setor", "Taxa de fraude por setor na APAC", "setor", "Cripto (APAC)", 2024, "2024", 3.7, "% das verificações", APAC, BASE),
    ("apac_setor", "Taxa de fraude por setor na APAC", "setor", "iGaming (APAC)", 2024, "2024", 3.3, "% das verificações", APAC, BASE),
    ("apac_pais", "Taxa de fraude por país na APAC", "pais", "Indonésia", 2024, "2024", 6.02, "% das verificações", APAC, BASE),
    ("apac_pais", "Taxa de fraude por país na APAC", "pais", "Bangladesh", 2024, "2024", 4.28, "% das verificações", APAC, BASE),
    ("apac_pais", "Taxa de fraude por país na APAC", "pais", "Paquistão", 2024, "2024", 4.00, "% das verificações", APAC, BASE),
]

FIELDS = ["id", "categoria", "metrica", "dimensao_tipo", "dimensao",
          "ano_referencia", "periodo", "valor", "unidade",
          "relatorio", "ano_relatorio", "fonte_url", "nota_metodo"]


def records():
    out = []
    for i, (cat, met, dt, dim, ano, per, val, uni, (rel, arel, url), nota) in enumerate(ROWS, 1):
        out.append({
            "id": f"bm-{i:03d}", "categoria": cat, "metrica": met,
            "dimensao_tipo": dt, "dimensao": dim, "ano_referencia": ano,
            "periodo": per, "valor": val, "unidade": uni,
            "relatorio": rel, "ano_relatorio": arel, "fonte_url": url,
            "nota_metodo": nota,
        })
    return out


def main():
    recs = records()
    data = ROOT / "data"
    data.mkdir(exist_ok=True)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(recs)
    (data / "benchmarks.csv").write_text(buf.getvalue(), encoding="utf-8")
    payload = {
        "dataset": "fraud-benchmarks-dashboard",
        "versao": "0.1.0",
        "gerado_em": "2026-12-19",
        "descricao": "Benchmarks públicos dos relatórios Sumsub, transcritos de páginas oficiais com atribuição. Base de verificações da Sumsub; não é estatística nacional.",
        "registros": recs,
    }
    (data / "benchmarks.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (data / "benchmarks.js").write_text(
        "// Gerado por tools/build_dataset.py — cópia do dataset para abrir via file://\n"
        "window.BENCHMARKS = " + json.dumps(recs, ensure_ascii=False) + ";\n",
        encoding="utf-8")
    print(f"{len(recs)} registros escritos em data/")


if __name__ == "__main__":
    main()
