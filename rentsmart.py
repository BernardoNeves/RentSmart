"""RentSmart: orçamento de locação da R.M Imóveis."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

D = Decimal
CENTAVO = D('0.01')


def dinheiro(valor):
    """Formata um valor monetário em reais."""
    return f'R$ {valor:,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.')


class Imovel:
    """Reúne os cálculos comuns às categorias de imóveis."""

    def __init__(self, tipo, aluguel_base):
        """Inicializa a categoria e o aluguel-base."""
        self.tipo = tipo
        self.aluguel_base = D(aluguel_base)

    def adicionais(self):
        """Retorna os adicionais contratados."""
        return []

    def desconto(self):
        """Retorna zero quando não há desconto específico."""
        return D('0.00')

    def subtotal(self):
        """Soma o aluguel-base e os adicionais."""
        return self.aluguel_base + sum(valor for _, valor in self.adicionais())

    def aluguel_mensal(self):
        """Calcula o aluguel após o desconto."""
        return self.subtotal() - self.desconto()

    def caracteristicas(self):
        """Retorna as características a apresentar no resumo."""
        return []

    def motivo_desconto(self):
        """Identifica o motivo de não haver desconto."""
        return 'Desconto (não se aplica)'


class ImovelComQuartos(Imovel):
    """Compartilha as regras de quartos e garagem de casas e apartamentos."""
    VALOR_GARAGEM = D('300.00')
    ADICIONAL_QUARTO = D('0.00')

    def __init__(self, tipo, aluguel_base, quartos, garagem):
        """Inicializa e valida as características comuns."""
        super().__init__(tipo, aluguel_base)
        self.quartos = quartos
        self.garagem = garagem

    @property
    def quartos(self):
        """Retorna a quantidade de quartos."""
        return self._quartos

    @quartos.setter
    def quartos(self, valor):
        """Aceita somente um ou dois quartos, inclusive em alterações."""
        if type(valor) is not int or valor not in (1, 2):
            raise ValueError('Escolha um ou dois quartos.')
        self._quartos = valor

    @property
    def garagem(self):
        """Informa se uma vaga de garagem foi contratada."""
        return self._garagem

    @garagem.setter
    def garagem(self, valor):
        """Exige um valor booleano para a garagem."""
        if type(valor) is not bool:
            raise ValueError('Garagem deve ser informada como sim ou não.')
        self._garagem = valor

    def adicionais(self):
        """Calcula os adicionais de quarto e garagem."""
        itens = []
        if self.quartos == 2:
            itens.append(('Segundo quarto', self.ADICIONAL_QUARTO))
        if self.garagem:
            itens.append(('Garagem', self.VALOR_GARAGEM))
        return itens

    def caracteristicas(self):
        """Exibe quartos e quantidade de vagas contratadas."""
        return [('Quartos', self.quartos), ('Vagas', int(self.garagem))]


class Apartamento(ImovelComQuartos):
    """Representa apartamentos e seu desconto comercial."""
    ALUGUEL_BASE = D('700.00')
    ADICIONAL_QUARTO = D('200.00')
    TAXA_DESCONTO = D('0.05')

    def __init__(self, quartos, garagem, possui_criancas):
        """Inicializa o apartamento e a condição de desconto."""
        super().__init__('Apartamento', self.ALUGUEL_BASE, quartos, garagem)
        self.possui_criancas = possui_criancas

    @property
    def possui_criancas(self):
        """Informa se o cliente possui crianças."""
        return self._possui_criancas

    @possui_criancas.setter
    def possui_criancas(self, valor):
        """Valida a condição de desconto como um valor booleano."""
        if type(valor) is not bool:
            raise ValueError('Informe sim ou não para a presença de crianças.')
        self._possui_criancas = valor

    def desconto(self):
        """Aplica 5% ao subtotal somente para clientes sem crianças."""
        if self.possui_criancas:
            return D('0.00')
        return (self.subtotal() * self.TAXA_DESCONTO).quantize(CENTAVO, rounding=ROUND_HALF_UP)

    def caracteristicas(self):
        """Inclui a presença de crianças nas características do imóvel."""
        return super().caracteristicas() + [('Possui crianças', 'Sim' if self.possui_criancas else 'Não')]

    def motivo_desconto(self):
        """Explica a concessão ou ausência do desconto."""
        if self.possui_criancas:
            return 'Desconto (possui crianças)'
        return f'Desconto de {self.TAXA_DESCONTO * 100:.0f}% (sem crianças)'


class Casa(ImovelComQuartos):
    """Representa casas com valores próprios de aluguel e quarto adicional."""
    ALUGUEL_BASE = D('900.00')
    ADICIONAL_QUARTO = D('250.00')

    def __init__(self, quartos, garagem):
        """Inicializa a casa com as regras compartilhadas."""
        super().__init__('Casa', self.ALUGUEL_BASE, quartos, garagem)


class Estudio(Imovel):
    """Representa estúdios com estacionamento em pacote."""
    ALUGUEL_BASE = D('1200.00')
    VAGAS_PACOTE = 2
    VALOR_PACOTE = D('250.00')
    VALOR_VAGA_EXTRA = D('60.00')

    def __init__(self, vagas):
        """Inicializa o estúdio e valida as vagas."""
        super().__init__('Estúdio', self.ALUGUEL_BASE)
        self.vagas = vagas

    @property
    def vagas(self):
        """Retorna a quantidade de vagas contratadas."""
        return self._vagas

    @vagas.setter
    def vagas(self, valor):
        """Aceita zero ou pelo menos duas vagas, mesmo após a criação."""
        if type(valor) is not int or (valor != 0 and valor < self.VAGAS_PACOTE):
            raise ValueError('Escolha zero ou pelo menos duas vagas.')
        self._vagas = valor

    def adicionais(self):
        """Calcula o pacote inicial e as vagas excedentes."""
        itens = []
        if self.vagas >= self.VAGAS_PACOTE:
            itens.append(('Pacote de duas vagas', self.VALOR_PACOTE))
            if self.vagas > self.VAGAS_PACOTE:
                extras = self.vagas - self.VAGAS_PACOTE
                itens.append(('Vagas adicionais', self.VALOR_VAGA_EXTRA * extras))
        return itens

    def caracteristicas(self):
        """Informa a quantidade de vagas do estúdio."""
        return [('Vagas', self.vagas)]


class Contrato:
    """Controla a taxa contratual e seu parcelamento."""
    TAXA = D('2000.00')
    MAX_PARCELAS = 5

    def __init__(self, parcelas):
        """Inicializa a quantidade de parcelas."""
        self.parcelas = parcelas

    @property
    def parcelas(self):
        """Retorna o número de parcelas."""
        return self._parcelas

    @parcelas.setter
    def parcelas(self, valor):
        """Valida o parcelamento de uma a cinco vezes."""
        if type(valor) is not int or not 1 <= valor <= self.MAX_PARCELAS:
            raise ValueError('O parcelamento deve ser de 1 a 5 vezes.')
        self._parcelas = valor

    def valor_parcela(self, mes):
        """Calcula a parcela do mês, ajustando os centavos na última."""
        if not 1 <= mes <= self.parcelas:
            return D('0.00')
        valor = (self.TAXA / self.parcelas).quantize(CENTAVO, rounding=ROUND_HALF_UP)
        if mes == self.parcelas:
            return self.TAXA - valor * (self.parcelas - 1)
        return valor


class Orcamento:
    """Consolida imóvel, contrato, resumo e projeção anual."""

    def __init__(self, imovel, contrato):
        """Recebe os objetos que compõem o orçamento."""
        self.imovel = imovel
        self.contrato = contrato

    def projecao(self):
        """Monta as doze linhas de pagamentos previstos."""
        aluguel = self.imovel.aluguel_mensal()
        linhas = []
        for mes in range(1, 13):
            parcela = self.contrato.valor_parcela(mes)
            linhas.append((mes, aluguel, parcela, aluguel + parcela))
        return linhas

    def gerar_csv(self, caminho='projecao_12_meses.csv'):
        """Grava a projeção em CSV e retorna o caminho absoluto."""
        caminho = Path(caminho)
        with caminho.open('w', encoding='utf-8-sig', newline='') as arquivo:
            escritor = csv.writer(arquivo, delimiter=';')
            escritor.writerow(['Mes', 'Aluguel (R$)', 'Taxa contratual (R$)', 'Total (R$)'])
            for mes, aluguel, parcela, total in self.projecao():
                escritor.writerow([mes] + [f'{v:.2f}'.replace('.', ',')
                                            for v in (aluguel, parcela, total)])
        return caminho.resolve()

    def exibir(self):
        """Apresenta características, cálculos e pagamentos ao cliente."""
        print('\n' + '=' * 48)
        print('RESUMO DO ORÇAMENTO -', self.imovel.tipo)
        print('=' * 48)
        for nome, valor in self.imovel.caracteristicas():
            print(f'{nome}: {valor}')
        print('Aluguel-base:', dinheiro(self.imovel.aluguel_base))
        for nome, valor in self.imovel.adicionais():
            print(f'{nome}: {dinheiro(valor)}')
        print('Subtotal:', dinheiro(self.imovel.subtotal()))
        print(f'{self.imovel.motivo_desconto()}: {dinheiro(self.imovel.desconto())}')
        print('Aluguel mensal:', dinheiro(self.imovel.aluguel_mensal()))
        print('\nTaxa contratual:', dinheiro(self.contrato.TAXA))
        print('Parcelamento:', self.contrato.parcelas, 'vez(es)')
        for mes in range(1, self.contrato.parcelas + 1):
            print(f'  Parcela {mes}: {dinheiro(self.contrato.valor_parcela(mes))}')
        print('\nMês | Aluguel | Parcela contratual | Total')
        linhas = self.projecao()
        for mes, aluguel, parcela, total in linhas:
            print(f'{mes:02d} | {dinheiro(aluguel)} | {dinheiro(parcela)} | {dinheiro(total)}')
        print('Total anual:', dinheiro(sum(linha[3] for linha in linhas)))


def ler_inteiro(pergunta, valido, aviso):
    """Repete a leitura até receber um inteiro válido."""
    while True:
        try:
            numero = int(input(pergunta).strip())
            if valido(numero):
                return numero
        except ValueError:
            pass
        print(aviso)


def ler_sim_nao(pergunta):
    """Converte uma resposta válida de sim ou não em booleano."""
    while True:
        resposta = input(pergunta + ' (s/n): ').strip().lower()
        if resposta in ('s', 'sim'):
            return True
        if resposta in ('n', 'nao', 'não'):
            return False
        print('Digite s para sim ou n para não.')


def main():
    """Coordena o menu, a criação dos objetos e a exportação."""
    try:
        executar()
    except (KeyboardInterrupt, EOFError):
        print('\nOperação cancelada pelo usuário.')


def executar():
    """Coleta as escolhas e processa um orçamento completo."""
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
        vagas = ler_inteiro('Vagas (0 ou 2 ou mais): ', lambda n: n == 0 or n >= Estudio.VAGAS_PACOTE,
                            'Informe zero ou pelo menos duas vagas.')
        imovel = Estudio(vagas)
    parcelas = ler_inteiro(f'Parcelas da taxa de {dinheiro(Contrato.TAXA)} (1 a 5): ',
                           lambda n: 1 <= n <= Contrato.MAX_PARCELAS, 'Escolha de 1 a 5.')
    orcamento = Orcamento(imovel, Contrato(parcelas))
    orcamento.exibir()
    try:
        caminho = orcamento.gerar_csv()
        print('\nProjeção CSV gerada em:', caminho)
    except OSError as erro:
        print('\nNão foi possível gravar o CSV:', erro)


if __name__ == '__main__':
    main()
