const form = document.querySelector("form");
const titulo = document.querySelector("#resultado");
const descricao = document.querySelector("#descricao");
const escala = document.querySelector(".escala");
const erro = document.querySelector("#erro");
const inicial = descricao.textContent;
let versao = 0;

function limparResultado() {
  versao++;
  erro.textContent = "";
  titulo.textContent = "Aguardando dados";
  descricao.textContent = inicial;
  escala.className = "escala";
}

for (const campo of form.querySelectorAll("input")) {
  campo.inputMode = "decimal";
  campo.setAttribute("aria-describedby", "ajuda");
}
form.addEventListener("input", limparResultado);
form.addEventListener("reset", limparResultado);

form.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  limparResultado();
  const pedido = versao;
  const dados = {};
  for (const [nome, valor] of new FormData(form)) {
    const texto = valor.trim().replace(",", ".");
    if (!/^(?:\d+(?:\.\d+)?|\.\d+)$/.test(texto) || Number(texto) > 1) {
      erro.textContent = "Digite um número de 0 a 1, como 0,620.";
      form.elements[nome].focus();
      return;
    }
    dados[nome] = Number(texto);
  }

  titulo.textContent = "Classificando…";
  try {
    const resposta = await fetch("/classificar", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(dados)
    });
    const resultado = await resposta.json();
    if (pedido !== versao) return;
    if (!resposta.ok || ![0, 1].includes(resultado.classe)) throw new Error();
    const alta = resultado.classe === 1;
    escala.classList.add(alta ? "alta" : "baixa");
    titulo.textContent = alta ? "IDESE ≥ 0,650" : "IDESE < 0,650";
    descricao.textContent = alta
      ? "Classe 1. O modelo estima que o município atingiu ou superou 0,650."
      : "Classe 0. O modelo estima que o município ficou abaixo de 0,650.";
  } catch {
    if (pedido !== versao) return;
    limparResultado();
    erro.textContent = "Não foi possível obter a estimativa. Verifique se o servidor está em execução.";
  }
});
