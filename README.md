# IDESE RS · Classificação municipal

**Willian Pedroso Moraes**  
PUC-Rio · Engenharia de Software · MVP de Qualidade de Software, Segurança e Sistemas Inteligentes

[Abrir no Colab](https://colab.research.google.com/github/Metagnaisse/MVP-Qualidade-de-Software-Seguranca-e-Sistemas-Inteligentes/blob/main/IDESE.ipynb) · [Notebook](IDESE.ipynb) · [Dados](base_idese.csv)

O município atingiu IDESE de 0,650 em 2024? O usuário informa os índices de Educação, Renda e Saúde de 2023. O aplicativo estima a classe 0 (abaixo) ou 1 (igual ou acima). O corte é uma escolha do estudo. A simulação é retrospectiva e não substitui a consulta ao indicador oficial.

## Execução local

Use Python 3.12. No Linux, abra um terminal na raiz do projeto e execute os comandos abaixo. O servidor dispensa a execução prévia do notebook.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q -s
python app.py
```

Abra [http://127.0.0.1:5000](http://127.0.0.1:5000). O Flask serve a página e a API no mesmo endereço. Para encerrar, use Ctrl+C.

| Educação | Renda | Saúde | Saída no modelo incluído |
|---:|---:|---:|---|
| 0,600 | 0,400 | 0,720 | Classe 0 |
| 0,600 | 0,620 | 0,720 | Classe 1 |

O formulário aceita vírgula ou ponto. Os três valores são índices de 0 a 1. O navegador envia um JSON a `POST /classificar` e exibe a faixa recebida. Exemplo para testar em outro terminal com o servidor em execução.

```bash
curl -X POST http://127.0.0.1:5000/classificar \
  -H 'Content-Type: application/json' \
  -d '{"Bloco_Educacao":0.60,"Bloco_Renda":0.62,"Bloco_Saude":0.72}'
```

Resposta esperada `{"classe":1}`. Campos ausentes, extras, não numéricos ou fora da faixa retornam HTTP 400.

## Dados e treinamento

O arquivo original `base_idese.csv` é uma exportação do IdeseVis em Latin-1, com dados de 2022 a 2024. O notebook filtra 497 municípios, alinha os registros por código e usa só os três blocos de 2023 como entradas. Usar os de 2024 revelaria a resposta pela média. O rótulo usa o IDESE de 2024 sem arredondamento prévio.

No Colab, execute todas as células em ordem. O notebook lê o CSV pela URL raw do GitHub. Se a rede falhar, uma URL de dados embutida oferece as mesmas 1.988 linhas municipais necessárias, com as cinco colunas usadas. A saída informa qual fonte foi lida. Não é preciso fazer upload manual do CSV.

O treino usa 397 municípios e validação cruzada estratificada em cinco partes. A busca em grade compara normalização MinMax e padronização dentro dos pipelines, junto com os hiperparâmetros dos classificadores.

| Algoritmo | F1 macro médio na validação |
|---|---:|
| Naive Bayes gaussiano | 0,9384 |
| SVM | 0,9370 |
| KNN | 0,9369 |
| Árvore de classificação | 0,9203 |

O Naive Bayes com MinMax obteve o maior F1 médio. Nos 100 municípios de teste, obteve 90% de acurácia e F1 macro de 0,8949, com 8 falsos positivos e 2 falsos negativos. Repetir a faixa de 2023 acertou 82%. Uma única transição anual não permite concluir que a qualidade será mantida em anos futuros.

## Testes e segurança

- `IDESE.ipynb` exporta o pipeline completo em `modelo.joblib` e os casos reservados em `teste.csv`. A versão do Scikit-learn usada no artefato incluído é 1.8.0. Confira a versão impressa pelo notebook ao reexportar. Use a mesma versão no servidor.
- `modelo.py` verifica acurácia e F1 macro no conjunto reservado antes de liberar o servidor. O mínimo de cada métrica é 0,80. Para comparar uma substituição, mantenha o teste reservado e execute o PyTest antes da implantação.
- `test_modelo.py` verifica as métricas, a rejeição de um modelo constante, os dois resultados da API e o tratamento de entradas inválidas.
- `app.py`, `templates/` e `static/` compõem a aplicação. Os dados são agregados por município. O servidor não exige identificadores nem armazena consultas. O código municipal fica fora dos atributos e do CSV de teste.
- Carregue apenas arquivos joblib confiáveis. O processo de desserialização pode executar código antes da avaliação das métricas. A aplicação local não oferece upload de modelos.
