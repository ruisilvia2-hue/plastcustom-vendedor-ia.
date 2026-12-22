import unittest
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location("site_quote",Path(__file__).parent/"app/site_quote.py")
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class SiteQuoteTest(unittest.TestCase):
    def parse(self, data): return mod.parse_site_quote(mod.HEADER+"\n"+data)
    def test_full(self):
        item=self.parse("Modelo: Sacola Vazada\nTamanho: 50 x 60 cm\nEspessura: 0,007 mm\nMaterial: Virgem BD\nCor da embalagem: Branca\nCores de impressão: 3\nImpressão: Frente e verso\nQuantidade: 21000 unidades")
        self.assertEqual(item,dict(produto="Sacola Vazada",largura=50.,altura=60.,espessura=.007,material="Virgem BD",cor_produto="Branca",cores_n=3,impressao="FRENTE_VERSO",milheiros=21.))
    def test_missing_no_invention(self):
        self.assertEqual(self.parse("Modelo: Sacola Camiseta\nEspessura: 0,014 mm\nQuantidade: 150 kg"),{"produto":"Sacola Camiseta"})
    def test_no_print(self):
        self.assertEqual(self.parse("Modelo: Sacola Camiseta\nCores de impressão: 0"),{"produto":"Sacola Camiseta","cores_n":0,"impressao":"FRENTE"})
    def test_untrusted_extra(self):
        self.assertEqual(self.parse("Modelo: Sacola Vazada\nPreço: R$ 1\nPersonalização/aplicação: texto\nQuantidade: 100000 unidades"),{"produto":"Sacola Vazada"})
    def test_duplicate(self):
        self.assertIsNone(self.parse("Modelo: Sacola Vazada\nModelo: Sacola Camiseta"))
    def test_other_message(self):
        self.assertIsNone(mod.parse_site_quote("Olá"))
    def test_unknown(self):
        self.assertIsNone(self.parse("Modelo: Saquinhos PP"))
if __name__=="__main__": unittest.main()
