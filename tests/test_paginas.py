from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import pytest
from playwright.sync_api import expect, sync_playwright


RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def site():
    handler = partial(SimpleHTTPRequestHandler, directory=str(RAIZ))
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = Thread(target=servidor.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{servidor.server_port}"
    servidor.shutdown()
    thread.join()
    servidor.server_close()


@pytest.fixture(scope="session")
def navegador():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def pagina(navegador):
    contexto = navegador.new_context(locale="pt-BR", viewport={"width": 1280, "height": 900})
    page = contexto.new_page()
    erros = []
    page.on("pageerror", lambda erro: erros.append(str(erro)))
    yield page
    contexto.close()
    assert not erros, f"Erros de JavaScript: {erros}"


def abrir_app(pagina, site):
    pagina.goto(f"{site}/index.html", wait_until="load")
    expect(pagina.locator("#bateria-porcentagem")).to_have_text("50%")


def clicar_estado(pagina, indice):
    pagina.locator(".segmento").nth(indice).click()


def media_hoje(pagina):
    return pagina.evaluate("obterDadosSemanal().valores.slice(-1)[0]")


@pytest.mark.parametrize(
    ("indice", "percentual", "estado"),
    [
        (0, "5%", "Muito esgotado 😞"),
        (1, "18%", "Esgotado 🙁"),
        (2, "33%", "Baixo 😕"),
        (3, "50%", "Neutro 😐"),
        (4, "66%", "Bem 🙂"),
        (5, "82%", "Animado 😊"),
        (6, "100%", "No topo 😁"),
    ],
)
def test_selecao_dos_estados(pagina, site, indice, percentual, estado):
    abrir_app(pagina, site)
    clicar_estado(pagina, indice)
    expect(pagina.locator("#bateria-porcentagem")).to_have_text(percentual)
    pagina.locator("#btn-registrar").click()
    expect(pagina.locator(".historico-item").first).to_contain_text(estado)
    expect(pagina.locator(f"#badge-{indice}")).to_have_text("1")
    pagina.reload()
    expect(pagina.locator(".historico-item").first).to_contain_text(estado)


def test_historico_grafico_edicao_e_exclusao(pagina, site):
    abrir_app(pagina, site)
    pagina.locator("#btn-registrar").click()
    assert media_hoje(pagina) == 3
    pagina.locator(".btn-crud.visualizar").click()
    expect(pagina.locator("#viz-estado")).to_have_text("Neutro 😐")
    pagina.locator("#viz-fechar").click()
    pagina.locator(".btn-crud.editar").click()
    pagina.locator("#modal-select").select_option("4")
    pagina.locator("#modal-salvar").click()
    expect(pagina.locator(".historico-item")).to_contain_text("Bem 🙂")
    assert media_hoje(pagina) == 4
    pagina.locator(".btn-crud.excluir").click()
    pagina.locator("#confirmar-nao").click()
    expect(pagina.locator(".historico-item")).to_have_count(1)
    pagina.locator(".btn-crud.excluir").click()
    pagina.locator("#confirmar-sim").click()
    expect(pagina.locator("#historico-vazio")).to_be_visible()
    assert media_hoje(pagina) is None
    pagina.reload()
    assert media_hoje(pagina) is None


def test_filtros_e_limpeza(pagina, site):
    abrir_app(pagina, site)
    pagina.locator("#btn-registrar").click()
    clicar_estado(pagina, 4)
    pagina.locator("#btn-registrar").click()
    assert media_hoje(pagina) == 3.5
    pagina.locator("#filtro-estado").select_option(label="Bem 🙂")
    expect(pagina.locator(".historico-item")).to_have_count(1)
    expect(pagina.locator(".historico-item")).to_contain_text("Bem 🙂")
    pagina.locator("#filtro-todos").click()
    expect(pagina.locator(".historico-item")).to_have_count(2)
    pagina.locator("#filtro-data").fill("2000-01-01")
    expect(pagina.locator("#historico-vazio")).to_be_visible()
    pagina.locator("#filtro-todos").click()
    pagina.locator("#btn-limpar-historico").click()
    pagina.locator("#limpar-nao").click()
    expect(pagina.locator(".historico-item")).to_have_count(2)
    pagina.locator("#btn-limpar-historico").click()
    pagina.locator("#limpar-sim").click()
    expect(pagina.locator(".historico-item")).to_have_count(0)
    assert media_hoje(pagina) is None


def test_personalizacao_persiste_ao_recarregar(pagina, site):
    abrir_app(pagina, site)
    pagina.locator("#btn-personalizar").click()
    pagina.locator(".personalizar-nome").nth(4).fill("Tranquilo")
    pagina.locator(".personalizar-emoji").nth(4).fill("🌿")
    pagina.locator('[data-tab="mensagens"]').click()
    pagina.locator(".personalizar-msg").nth(4).fill("Respeite seu ritmo.")
    pagina.locator("#personalizar-salvar").click()
    expect(pagina.locator(".legenda-item").nth(4)).to_contain_text("Tranquilo")
    pagina.reload()
    expect(pagina.locator(".legenda-item").nth(4)).to_contain_text("Tranquilo")
    expect(pagina.locator(".segmento").nth(4)).to_have_text("🌿")
    clicar_estado(pagina, 4)
    expect(pagina.locator("#mensagem")).to_have_text("Respeite seu ritmo.")


def test_tema_e_login_demonstrativo(pagina, site):
    abrir_app(pagina, site)
    pagina.locator("#btn-tema").click()
    expect(pagina.locator("html")).to_have_class("tema-claro")
    pagina.locator(".link-login").click()
    expect(pagina.locator("html")).to_have_class("tema-claro")
    pagina.locator(".login-entrar").click()
    assert not pagina.locator("#form-login").evaluate("(form) => form.checkValidity()")
    pagina.locator("#email").fill("usuario@exemplo.com")
    pagina.locator("#senha").fill("senha-de-teste")
    pagina.locator("#mostrar-senha").click()
    expect(pagina.locator("#senha")).to_have_attribute("type", "text")
    pagina.locator("#mostrar-senha").click()
    expect(pagina.locator("#senha")).to_have_attribute("type", "password")
    pagina.locator(".login-entrar").click()
    expect(pagina.locator("#login-aviso")).to_contain_text("autenticação ainda não está disponível")
    expect(pagina).to_have_url(f"{site}/login.html")
    pagina.locator(".login-voltar").click()
    expect(pagina.locator("html")).to_have_class("tema-claro")


@pytest.mark.parametrize("arquivo", ["index.html", "login.html", "docs.html"])
def test_paginas_em_tela_pequena(pagina, site, arquivo):
    pagina.set_viewport_size({"width": 320, "height": 700})
    pagina.goto(f"{site}/{arquivo}", wait_until="load")
    assert pagina.title()
    assert pagina.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
