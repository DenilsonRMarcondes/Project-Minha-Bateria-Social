if (localStorage.getItem("bateria_social_tema") === "claro") {
    document.documentElement.classList.add("tema-claro");
}

const senha = document.getElementById("senha");
const mostrarSenha = document.getElementById("mostrar-senha");

mostrarSenha.addEventListener("click", () => {
    const visivel = senha.type === "password";
    senha.type = visivel ? "text" : "password";
    mostrarSenha.textContent = visivel ? "Ocultar" : "Mostrar";
    mostrarSenha.setAttribute("aria-pressed", String(visivel));
});

document.getElementById("form-login").addEventListener("submit", (event) => {
    event.preventDefault();
    document.getElementById("login-aviso").textContent =
        "Esta é uma demonstração visual. A autenticação ainda não está disponível.";
});
