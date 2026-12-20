# MVP - Sprint Qualidade de Software, Segurança e Sistemas Inteligentes

**Willian Pedroso Moraes**  
PUC-Rio | Engenharia de Software | IDESE dos municípios do Rio Grande do Sul

[Abrir o estudo no Colab](https://colab.research.google.com/github/Metagnaisse/MVP-Qualidade-de-Software-Seguranca-e-Sistemas-Inteligentes/blob/main/IDESE.ipynb) · [Consultar o notebook](IDESE.ipynb) · [Baixar os dados](https://raw.githubusercontent.com/Metagnaisse/MVP-Qualidade-de-Software-Seguranca-e-Sistemas-Inteligentes/main/base_idese.csv)

Em 2023, Tapera e Itatiba do Sul tinham praticamente o mesmo Índice de Desenvolvimento Socioeconômico (IDESE). Um ano depois, o índice de Tapera chegou a 0,669 e o de Itatiba do Sul ficou em 0,619.

Neste trabalho, usei os índices de Educação, Renda e Saúde de 2023 para estimar quais municípios gaúchos atingiram pelo menos 0,650 em 2024. O valor de 0,650 é o ponto de corte que escolhi para o exercício. A aplicação estima a faixa em que o município ficou. Os valores observados podem ser consultados no [IdeseVis](https://idesevis.dee.rs.gov.br/).

## Como executar a aplicação

O repositório já inclui o modelo treinado. Para rodar a aplicação no Linux com Python 3.12, abra o terminal na pasta do projeto e execute os comandos abaixo.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q -s
python app.py
```

Abra [http://127.0.0.1:5000](http://127.0.0.1:5000) e experimente os dois exemplos da tabela. O formulário aceita vírgula ou ponto decimal. Para encerrar o servidor, pressione Ctrl+C no terminal.

| Município | Educação | Renda | Saúde | Resultado esperado no formulário |
|---|---:|---:|---:|---|
| Tapera | 0,6661 | 0,5242 | 0,6578 | Classe 1 (IDESE ≥ 0,650) |
| Itatiba do Sul | 0,7131 | 0,3679 | 0,7676 | Classe 0 (IDESE < 0,650) |

Para consultar a API diretamente, abra outro terminal com o servidor em execução. Este exemplo usa os dados de Tapera e retorna `{"classe":1}`.

```bash
curl -X POST http://127.0.0.1:5000/classificar \
  -H 'Content-Type: application/json' \
  -d '{"Bloco_Educacao":0.6661,"Bloco_Renda":0.5242,"Bloco_Saude":0.6578}'
```

## Como reproduzir o estudo

Abra o notebook no Colab e execute todas as células em ordem. O notebook lê o arquivo `base_idese.csv` diretamente do GitHub e informa a fonte utilizada. Se a conexão falhar, ele usa uma cópia compactada dos registros necessários, incluída na primeira célula de código.

Dos 497 municípios, 397 entraram no treino e 100 ficaram reservados para o teste. Comparei KNN, árvore de decisão, Naive Bayes e SVM por validação cruzada em cinco partes. O Naive Bayes gaussiano obteve o maior F1 macro médio (0,9384). No teste, acertou 90 dos 100 municípios, com F1 macro de 0,8949. Repetir a faixa de 2023 teria rendido 82 acertos.

A última célula gera dois arquivos. O primeiro, `modelo.joblib`, reúne a normalização e o classificador. O segundo, `teste.csv`, contém os dados usados para avaliar o modelo.

O notebook mostra a execução no Colab com Scikit-learn 1.6.1. O modelo distribuído com a aplicação foi treinado localmente com a versão 1.8.0, indicada em `requirements.txt`. As duas execuções produziram as mesmas métricas. Ao substituir o modelo, use no servidor a mesma versão do Scikit-learn usada para gerá-lo.

## Testes e segurança

Os indicadores publicados pelo [Departamento de Economia e Estatística do RS](https://dee.rs.gov.br/idese) são públicos e agregados por município. A base utilizada não contém dados pessoais. A seção 9 do notebook explica por que a anonimização não se aplica a esse recorte.

A API aceita apenas os três índices, com valores numéricos de 0 a 1. A aplicação não salva as consultas. Os testes em `test_modelo.py` verificam as duas classes, a rejeição de entradas inválidas e o desempenho do modelo.

Ao iniciar, a aplicação calcula a acurácia e o F1 macro em `teste.csv`. Se qualquer uma das métricas ficar abaixo de 0,80, o servidor não inicia. Como essa verificação ocorre depois da leitura do arquivo, use apenas modelos de procedência conhecida. O [Joblib pode executar código durante a leitura](https://joblib.readthedocs.io/en/stable/generated/joblib.load.html).
