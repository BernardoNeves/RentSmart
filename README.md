# RentSmart — Sistema de Orçamento de Locação

Aplicação de terminal em Python para calcular orçamentos de locação da R.M Imóveis. Projeto da disciplina Algorithmic Thinking & Introduction to Object-Oriented Programming, do curso de Análise e Desenvolvimento de Sistemas da UniFECAF.

## Como executar

Requisito: Python 3.8 ou superior, sem bibliotecas externas. Testado com Python 3.13.5.

1. Abra o terminal na pasta que contém `rentsmart.py`.
2. Execute `python rentsmart.py` (ou `python3 rentsmart.py`; no Windows, também é possível usar `py rentsmart.py`).
3. Responda às perguntas exibidas. O sistema repete perguntas quando a entrada é inválida.
4. Consulte o resumo no terminal e o arquivo `projecao_12_meses.csv`, criado na pasta de execução. Cada nova execução substitui esse arquivo. Para cancelar a operação, pressione Ctrl+C.

## Regras comerciais

| Imóvel | Base | Segundo quarto | Estacionamento |
| --- | ---: | ---: | --- |
| Apartamento | R$ 700 | R$ 200 | Uma vaga: R$ 300 |
| Casa | R$ 900 | R$ 250 | Uma vaga: R$ 300 |
| Estúdio | R$ 1.200 | Não se aplica | Duas vagas: R$ 250; cada extra: R$ 60 |

Apartamento sem crianças: desconto de 5% sobre o subtotal, incluindo adicionais. Taxa contratual: R$ 2.000, em 1 a 5 parcelas, sem juros. Premissas: estúdio pode ficar sem estacionamento, mas, se optar por ele, o mínimo é duas vagas; as parcelas iniciam no primeiro mês; o aluguel fica constante nos 12 meses. O enunciado não especifica reajustes, caução ou outros encargos, por isso não são calculados. Quando necessário, o ajuste de centavos é feito na última parcela.

## Estrutura

- `rentsmart.py`: classes `Imovel`, `ImovelComQuartos`, `Apartamento`, `Casa`, `Estudio`, `Contrato` e `Orcamento`, funções de entrada e menu.
- `test_rentsmart.py`: testes automatizados.
- `exemplos/projecao_12_meses.csv`: exemplo produzido pelo programa.
- A documentação teórica em PDF acompanha a entrega acadêmica separadamente (e também está incluída no ZIP de entrega).

Casas e apartamentos compartilham o cálculo de adicionais em `ImovelComQuartos`. Propriedades com validação protegem quartos, garagem, presença de crianças, vagas e parcelas, inclusive após a criação dos objetos.

## Exemplo de execução

Selecione apartamento (1), dois quartos (2), garagem (s), sem crianças (n), cinco parcelas (5). O subtotal é R$ 1.200,00, o desconto é R$ 60,00 e o aluguel mensal fica em R$ 1.140,00. A taxa de R$ 2.000,00 é paga em cinco parcelas de R$ 400,00. O total do primeiro ano é R$ 15.680,00.

O CSV contém 12 linhas de dados e um cabeçalho, com colunas de mês, aluguel, parcela contratual e total. Usa UTF-8 com BOM, ponto e vírgula como delimitador e vírgula decimal.

## Testes

Na pasta do projeto, execute `python -m unittest -v` (ou `python3 -m unittest -v`). Os testes cobrem as três categorias de imóveis, desconto, parcelamentos, entradas inválidas, projeção anual, escrita CSV, repetição de perguntas, herança, alterações inválidas de atributos, detalhes do resumo e cancelamento. São 12 testes automatizados.
