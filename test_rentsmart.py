import csv
import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

from rentsmart import Apartamento, Casa, Estudio, Contrato, Orcamento, ImovelComQuartos, main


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


    def test_heranca_compartilhada(self):
        self.assertIsInstance(Casa(2, True), ImovelComQuartos)
        self.assertIsInstance(Apartamento(2, True, False), ImovelComQuartos)
        self.assertIs(Casa.adicionais, Apartamento.adicionais)
        generico = ImovelComQuartos('Genérico', '800.00', 2, True)
        self.assertEqual(generico.aluguel_mensal(), D('1100.00'))

    def test_alteracao_validada(self):
        estudio = Estudio(2)
        casa = Casa(1, False)
        apartamento = Apartamento(1, False, False)
        contrato = Contrato(5)
        for objeto, atributo, invalido, original in [
            (estudio, 'vagas', 1, 2), (estudio, 'vagas', -1, 2),
            (casa, 'quartos', 3, 1), (casa, 'garagem', 'sim', False),
            (apartamento, 'possui_criancas', None, False),
            (contrato, 'parcelas', 0, 5), (contrato, 'parcelas', True, 5)
        ]:
            with self.subTest(atributo=atributo, invalido=invalido):
                with self.assertRaises(ValueError):
                    setattr(objeto, atributo, invalido)
                self.assertEqual(getattr(objeto, atributo), original)
        estudio.vagas = 5
        self.assertEqual(estudio.aluguel_mensal(), D('1630'))
        casa.quartos = 2
        casa.garagem = True
        self.assertEqual(casa.aluguel_mensal(), D('1450'))

    def test_resumo_caracteristicas(self):
        with redirect_stdout(StringIO()) as saida:
            Orcamento(Apartamento(2, True, False), Contrato(5)).exibir()
            Orcamento(Estudio(5), Contrato(3)).exibir()
            Orcamento(Apartamento(1, False, True), Contrato(1)).exibir()
        for trecho in ('Quartos: 2', 'Vagas: 1', 'Vagas: 5',
                       'Desconto de 5% (sem crianças): R$ 60,00',
                       'Desconto (possui crianças): R$ 0,00'):
            self.assertIn(trecho, saida.getvalue())

    def test_cancelamento(self):
        for erro in (KeyboardInterrupt, EOFError):
            with patch('builtins.input', side_effect=erro), \
                 patch.object(Orcamento, 'gerar_csv') as gravar, \
                 redirect_stdout(StringIO()) as saida:
                main()
            self.assertIn('Operação cancelada pelo usuário.', saida.getvalue())
            gravar.assert_not_called()


if __name__ == '__main__':
    unittest.main()
