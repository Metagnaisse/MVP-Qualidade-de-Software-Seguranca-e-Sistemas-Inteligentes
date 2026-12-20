import joblib
import pytest
from sklearn.dummy import DummyClassifier

from app import app
from modelo import ACURACIA_MINIMA, F1_MINIMO, PASTA, avaliar, validar


def test_desempenho():
    acuracia, f1 = avaliar(joblib.load(PASTA / "modelo.joblib"))
    print(f"Acurácia = {acuracia:.3f} | F1 macro = {f1:.4f}")
    assert acuracia >= ACURACIA_MINIMA
    assert f1 >= F1_MINIMO


def test_rejeita_modelo_constante():
    ruim = DummyClassifier(strategy="constant", constant=0).fit([[0, 0, 0]], [0])
    with pytest.raises(ValueError, match="Modelo reprovado"):
        validar(ruim)


@pytest.mark.parametrize("renda, classe", [(0.40, 0), (0.62, 1)])
def test_classificacao(renda, classe):
    dados = {"Bloco_Educacao": 0.60, "Bloco_Renda": renda, "Bloco_Saude": 0.72}
    resposta = app.test_client().post("/classificar", json=dados)
    assert resposta.status_code == 200
    assert resposta.json == {"classe": classe}


@pytest.mark.parametrize("valor", [-1, 1.1, None, True, "0.55"])
def test_valor_invalido(valor):
    dados = {"Bloco_Educacao": valor, "Bloco_Renda": 0.5, "Bloco_Saude": 0.7}
    assert app.test_client().post("/classificar", json=dados).status_code == 400


def test_campos_ausentes():
    assert app.test_client().post("/classificar", json={}).status_code == 400
