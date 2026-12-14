"""RentSmart: orçamento de locação da R.M Imóveis."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

D = Decimal
CENTAVO = D('0.01')


def dinheiro(valor):
    return f'R$ {valor:,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.')


class Imovel:
    def __init__(self, tipo, aluguel_base):
        self.tipo = tipo
        self.aluguel_base = D(aluguel_base)

    def adicionais(self):
        return []

    def desconto(self):
        return D('0.00')

    def subtotal(self):
        return self.aluguel_base + sum(valor for _, valor in self.adicionais())

    def aluguel_mensal(self):
        return self.subtotal() - self.desconto()


class Apartamento(Imovel):
    def __init__(self, quartos, garagem, possui_criancas):
        if quartos not in (1, 2):
            raise ValueError('O apartamento deve ter um ou dois quartos.')
        super().__init__('Apartamento', '700.00')
        self.quartos = quartos
        self.garagem = garagem
        self.possui_criancas = possui_criancas

    def adicionais(self):
        return [('Segundo quarto', D('200.00') if self.quartos == 2 else D('0.00')),
                ('Garagem', D('300.00') if self.garagem else D('0.00'))]

    def desconto(self):
        if self.possui_criancas:
            return D('0.00')
        return (self.subtotal() * D('0.05')).quantize(CENTAVO, rounding=ROUND_HALF_UP)


class Casa(Imovel):
    def __init__(self, quartos, garagem):
        if quartos not in (1, 2):
            raise ValueError('A casa deve ter um ou dois quartos.')
        super().__init__('Casa', '900.00')
        self.quartos = quartos
        self.garagem = garagem

    def adicionais(self):
        return [('Segundo quarto', D('250.00') if self.quartos == 2 else D('0.00')),
                ('Garagem', D('300.00') if self.garagem else D('0.00'))]


class Estudio(Imovel):
    def __init__(self, vagas):
        if not isinstance(vagas, int) or vagas < 0 or vagas == 1:
            raise ValueError('Escolha zero ou pelo menos duas vagas.')
        super().__init__('Estúdio', '1200.00')
        self.vagas = vagas

    def adicionais(self):
        pacote = D('250.00') if self.vagas >= 2 else D('0.00')
        extras = D('60.00') * max(0, self.vagas - 2)
        return [('Pacote de duas vagas', pacote), ('Vagas adicionais', extras)]


class Contrato:
    TAXA = D('2000.00')

    def __init__(self, parcelas):
        if not isinstance(parcelas, int) or not 1 <= parcelas <= 5:
            raise ValueError('O parcelamento deve ser de 1 a 5 vezes.')
        self.parcelas = parcelas

    def valor_parcela(self, mes):
        if not 1 <= mes <= self.parcelas:
            return D('0.00')
        valor = (self.TAXA / self.parcelas).quantize(CENTAVO, rounding=ROUND_HALF_UP)
        if mes == self.parcelas:
            return self.TAXA - valor * (self.parcelas - 1)
        return valor


class Orcamento:
    def __init__(self, imovel, contrato):
        self.imovel = imovel
        self.contrato = contrato

    def projecao(self):
        aluguel = self.imovel.aluguel_mensal()
        linhas = []
        for mes in range(1, 13):
            parcela = self.contrato.valor_parcela(mes)
            linhas.append((mes, aluguel, parcela, aluguel + parcela))
        return linhas

    def gerar_csv(self, caminho='projecao_12_meses.csv'):
        caminho = Path(caminho)
        with caminho.open('w', encoding='utf-8-sig', newline='') as arquivo:
            escritor = csv.writer(arquivo, delimiter=';')
            escritor.writerow(['Mes', 'Aluguel (R$)', 'Taxa contratual (R$)', 'Total (R$)'])
            for mes, aluguel, parcela, total in self.projecao():
                escritor.writerow([mes] + [f'{v:.2f}'.replace('.', ',')
                                            for v in (aluguel, parcela, total)])
        return caminho.resolve()

    def exibir(self):
        print('\n' + '=' * 48)
        print('RESUMO DO ORÇAMENTO -', self.imovel.tipo)
        print('=' * 48)
        print('Aluguel-base:', dinheiro(self.imovel.aluguel_base))
        for nome, valor in self.imovel.adicionais():
            print(f'{nome}: {dinheiro(valor)}')
        print('Subtotal:', dinheiro(self.imovel.subtotal()))
        print('Desconto:', dinheiro(self.imovel.desconto()))
        print('Aluguel mensal:', dinheiro(self.imovel.aluguel_mensal()))
        print('\nTaxa contratual:', dinheiro(self.contrato.TAXA))
        print('Parcelamento:', self.contrato.parcelas, 'vez(es)')
        for mes in range(1, self.contrato.parcelas + 1):
            print(f'  Parcela {mes}: {dinheiro(self.contrato.valor_parcela(mes))}')
        print('\nMês | Aluguel | Parcela contratual | Total')
        for mes, aluguel, parcela, total in self.projecao():
            print(f'{mes:02d} | {dinheiro(aluguel)} | {dinheiro(parcela)} | {dinheiro(total)}')
        print('Total anual:', dinheiro(sum(linha[3] for linha in self.projecao())))


def ler_inteiro(pergunta, valido, aviso):
    while True:
        try:
            numero = int(input(pergunta).strip())
            if valido(numero):
                return numero
        except ValueError:
            pass
        print(aviso)


def ler_sim_nao(pergunta):
    while True:
        resposta = input(pergunta + ' (s/n): ').strip().lower()
        if resposta in ('s', 'sim'):
            return True
        if resposta in ('n', 'nao', 'não'):
            return False
        print('Digite s para sim ou n para não.')


def main():
    print('=' * 48)
    print('RENTSMART | R.M IMÓVEIS')
    print('1 - Apartamento\n2 - Casa\n3 - Estúdio')
    tipo = ler_inteiro('Tipo de imóvel: ', lambda n: n in (1, 2, 3),
                       'Escolha 1, 2 ou 3.')
    if tipo in (1, 2):
        quartos = ler_inteiro('Quantidade de quartos (1 ou 2): ',
                              lambda n: n in (1, 2), 'Escolha 1 ou 2.')
        garagem = ler_sim_nao('Deseja uma vaga de garagem?')
        if tipo == 1:
            criancas = ler_sim_nao('Possui crianças?')
            imovel = Apartamento(quartos, garagem, criancas)
        else:
            imovel = Casa(quartos, garagem)
    else:
        vagas = ler_inteiro('Vagas (0 ou 2 ou mais): ', lambda n: n == 0 or n >= 2,
                            'Informe zero ou pelo menos duas vagas.')
        imovel = Estudio(vagas)
    parcelas = ler_inteiro('Parcelas da taxa de R$ 2.000,00 (1 a 5): ',
                           lambda n: 1 <= n <= 5, 'Escolha de 1 a 5.')
    orcamento = Orcamento(imovel, Contrato(parcelas))
    orcamento.exibir()
    try:
        caminho = orcamento.gerar_csv()
        print('\nProjeção CSV gerada em:', caminho)
    except OSError as erro:
        print('\nNão foi possível gravar o CSV:', erro)


if __name__ == '__main__':
    main()
