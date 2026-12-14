import csv
import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

from rentsmart import Apartamento, Casa, Estudio, Contrato, Orcamento, main


class TestRentSmart(unittest.TestCase):
    def test_apartamentos(self):
        casos = [(1, False, True, '700'), (1, False, False, '665'),
                 (2, True, False, '1140'), (2, True, True, '1200'),
                 (2, False, False, '855'), (1, True, False, '950')]
        for quartos, garagem, criancas, esperado in casos:
            with self.subTest(quartos=quartos, garagem=garagem, criancas=criancas):
                self.assertEqual(Apartamento(quartos, garagem, criancas).aluguel_mensal(), D(esperado))

    def test_casas(self):
        for quartos, garagem, esperado in [(1, False, '900'), (2, False, '1150'),
                                            (1, True, '1200'), (2, True, '1450')]:
            with self.subTest(quartos=quartos, garagem=garagem):
                self.assertEqual(Casa(quartos, garagem).aluguel_mensal(), D(esperado))

    def test_estudios(self):
        for vagas, esperado in [(0, '1200'), (2, '1450'), (3, '1510'), (5, '1630')]:
            with self.subTest(vagas=vagas):
                self.assertEqual(Estudio(vagas).aluguel_mensal(), D(esperado))

    def test_parcelamento(self):
        for n in range(1, 6):
            contrato = Contrato(n)
            with self.subTest(parcelas=n):
                self.assertEqual(sum(contrato.valor_parcela(m) for m in range(1, 13)), D('2000'))
                self.assertEqual(contrato.valor_parcela(n + 1), D('0'))
        self.assertEqual(Contrato(3).valor_parcela(3), D('666.66'))

    def test_entradas_invalidas(self):
        for funcao, args in [(Apartamento, (3, False, True)), (Casa, (0, False)),
                             (Estudio, (1,)), (Estudio, (-1,)), (Contrato, (0,)),
                             (Contrato, (6,)), (Contrato, (2.5,))]:
            with self.subTest(classe=funcao.__name__, args=args):
                with self.assertRaises(ValueError):
                    funcao(*args)

    def test_projecao(self):
        linhas = Orcamento(Apartamento(2, True, False), Contrato(5)).projecao()
        self.assertEqual(len(linhas), 12)
        self.assertEqual(linhas[0], (1, D('1140'), D('400'), D('1540')))
        self.assertEqual(linhas[5], (6, D('1140'), D('0'), D('1140')))
        self.assertEqual(sum(linha[3] for linha in linhas), D('15680'))

    def test_csv(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Orcamento(Casa(1, False), Contrato(1)).gerar_csv(Path(pasta) / 'teste.csv')
            with caminho.open(encoding='utf-8-sig', newline='') as arquivo:
                linhas = list(csv.reader(arquivo, delimiter=';'))
            self.assertEqual(len(linhas), 13)
            self.assertEqual(linhas[1], ['1', '900,00', '2000,00', '2900,00'])
            self.assertEqual(linhas[-1], ['12', '900,00', '0,00', '900,00'])

    def test_menu_com_repeticao(self):
        respostas = ['abc', '4', '1', '0', '2', 'talvez', 's', 'n', '6', '5']
        with patch('builtins.input', side_effect=respostas), \
             patch.object(Orcamento, 'gerar_csv', return_value=Path('teste.csv')), \
             redirect_stdout(StringIO()) as saida:
            main()
        self.assertIn('R$ 1.140,00', saida.getvalue())
        self.assertIn('Escolha 1, 2 ou 3.', saida.getvalue())
        self.assertIn('Digite s para sim ou n para não.', saida.getvalue())
        self.assertIn('Escolha de 1 a 5.', saida.getvalue())


if __name__ == '__main__':
    unittest.main()
