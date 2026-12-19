"""Valida o dataset de benchmarks: fonte em todo número, faixas plausíveis,
sem duplicados e consistência entre CSV, JSON e a cópia JS do dashboard."""
import csv
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["id", "categoria", "metrica", "dimensao_tipo", "dimensao",
          "ano_referencia", "periodo", "valor", "unidade",
          "relatorio", "ano_relatorio", "fonte_url", "nota_metodo"]


def load_csv():
    with open(ROOT / "data" / "benchmarks.csv", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_json():
    payload = json.loads((ROOT / "data" / "benchmarks.json").read_text(encoding="utf-8"))
    return payload["registros"]


class TestDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.csv_rows = load_csv()
        cls.json_rows = load_json()

    def test_tem_registros(self):
        self.assertGreaterEqual(len(self.json_rows), 100)

    def test_todo_numero_tem_fonte(self):
        for r in self.json_rows:
            for campo in FIELDS:
                self.assertIn(campo, r, r)
                self.assertNotIn(r[campo], (None, ""), f"{r['id']}: {campo} vazio")
            self.assertTrue(r["fonte_url"].startswith("https://sumsub.com/"), r["id"])
            self.assertIsInstance(r["valor"], (int, float), r["id"])

    def test_faixas_plausiveis(self):
        for r in self.json_rows:
            v, u = r["valor"], r["unidade"]
            if u.startswith("%") and "ano a ano" not in u and "período" not in u:
                self.assertGreaterEqual(v, 0, r["id"])
                self.assertLessEqual(v, 100, r["id"])
            if "vezes" in u:
                self.assertGreater(v, 0, r["id"])
                self.assertLessEqual(v, 20, r["id"])
            self.assertGreaterEqual(r["ano_referencia"], 2021, r["id"])
            self.assertLessEqual(r["ano_referencia"], 2026, r["id"])

    def test_sem_duplicados(self):
        ids = [r["id"] for r in self.json_rows]
        self.assertEqual(len(ids), len(set(ids)))
        chaves = [(r["categoria"], r["metrica"], r["dimensao"], r["periodo"])
                  for r in self.json_rows]
        self.assertEqual(len(chaves), len(set(chaves)))

    def test_csv_json_consistentes(self):
        self.assertEqual(len(self.csv_rows), len(self.json_rows))
        for c, j in zip(self.csv_rows, self.json_rows):
            self.assertEqual(c["id"], j["id"])
            self.assertAlmostEqual(float(c["valor"]), float(j["valor"]), places=6)
            self.assertEqual(c["fonte_url"], j["fonte_url"])
            self.assertEqual(c["dimensao"], j["dimensao"])

    def test_copia_js_consistente(self):
        texto = (ROOT / "data" / "benchmarks.js").read_text(encoding="utf-8")
        m = re.search(r"window\.BENCHMARKS = (\[.*\]);", texto, re.S)
        self.assertIsNotNone(m)
        js_rows = json.loads(m.group(1))
        self.assertEqual([r["id"] for r in js_rows],
                         [r["id"] for r in self.json_rows])

    def test_dashboard_sem_dependencias_externas(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertNotRegex(html, r'(src|href)="https?://')


if __name__ == "__main__":
    unittest.main()
