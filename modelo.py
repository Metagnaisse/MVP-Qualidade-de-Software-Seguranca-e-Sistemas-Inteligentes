"""Carregamento e critérios de aceitação do classificador municipal."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

PASTA = Path(__file__).resolve().parent
CAMPOS = ["Bloco_Educacao", "Bloco_Renda", "Bloco_Saude"]
ACURACIA_MINIMA = 0.80
F1_MINIMO = 0.80


def avaliar(modelo):
    teste = pd.read_csv(PASTA / "teste.csv")
    real = teste["classe"]
    previsto = modelo.predict(teste[CAMPOS])
    return accuracy_score(real, previsto), f1_score(real, previsto, average="macro")


def validar(modelo):
    acuracia, f1 = avaliar(modelo)
    if acuracia < ACURACIA_MINIMA or f1 < F1_MINIMO:
        raise ValueError(f"Modelo reprovado. Acurácia {acuracia:.3f}, F1 macro {f1:.3f}.")
    return modelo


def carregar():
    # Usar apenas artefatos confiáveis produzidos pelo notebook do projeto.
    return validar(joblib.load(PASTA / "modelo.joblib"))
