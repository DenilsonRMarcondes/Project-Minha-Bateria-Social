import json
from pathlib import Path
import subprocess
import sys
from threading import Thread


MONITOR = Path(__file__).resolve().parents[1] / "monitor_pytest.py"


def executar_monitor(arquivo):
    processo = subprocess.run(
        [sys.executable, "-u", str(MONITOR), str(arquivo)],
        input="",
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )
    eventos = [json.loads(linha) for linha in processo.stdout.splitlines()]
    return processo, eventos


def test_monitor_relata_sucesso_falha_ignorado_e_erro_de_teardown(tmp_path):
    arquivo = tmp_path / "test_exemplo.py"
    arquivo.write_text(
        "import pytest\n"
        "def test_sucesso(): pass\n"
        "def test_falha(): assert False, 'falha de exemplo'\n"
        "@pytest.mark.skip(reason='ignorado de exemplo')\n"
        "def test_ignorado(): pass\n"
        "@pytest.fixture\n"
        "def recurso():\n"
        "    yield\n"
        "    raise RuntimeError('erro no teardown')\n"
        "def test_teardown(recurso): pass\n",
        encoding="utf-8",
    )
    processo, eventos = executar_monitor(arquivo)
    resultados = {evento["teste"].split("::")[-1]: evento for evento in eventos if evento["tipo"] == "resultado"}
    assert processo.returncode == 1
    assert len(next(evento for evento in eventos if evento["tipo"] == "coleta")["testes"]) == 4
    assert resultados["test_sucesso"]["estado"] == "APROVADO"
    assert resultados["test_falha"]["estado"] == "FALHOU"
    assert "falha de exemplo" in resultados["test_falha"]["detalhes"]
    assert resultados["test_ignorado"]["estado"] == "IGNORADO"
    assert resultados["test_teardown"]["estado"] == "ERRO"
    assert "erro no teardown" in resultados["test_teardown"]["detalhes"]
    assert eventos[-1] == {"tipo": "fim", "codigo": 1}


def test_monitor_informa_erro_de_coleta(tmp_path):
    arquivo = tmp_path / "test_invalido.py"
    arquivo.write_text("def teste_invalido(:\n    pass\n", encoding="utf-8")
    processo, eventos = executar_monitor(arquivo)
    assert processo.returncode != 0
    assert any(evento["tipo"] == "erro" and "SyntaxError" in evento["mensagem"] for evento in eventos)
    assert eventos[-1]["codigo"] != 0


def test_monitor_interrompe_apos_teste_atual(tmp_path):
    arquivo = tmp_path / "test_parada.py"
    arquivo.write_text(
        "import time\n"
        "def test_primeiro(): time.sleep(1)\n"
        "def test_segundo(): pass\n",
        encoding="utf-8",
    )
    with subprocess.Popen(
        [sys.executable, "-u", str(MONITOR), str(arquivo)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding="utf-8",
    ) as processo:
        eventos = []

        def ler_eventos():
            for linha in processo.stdout:
                evento = json.loads(linha)
                eventos.append(evento)
                if evento["tipo"] == "inicio":
                    processo.stdin.write("parar\n")
                    processo.stdin.flush()

        leitor = Thread(target=ler_eventos, daemon=True)
        leitor.start()
        try:
            assert processo.wait(timeout=15) != 0
        finally:
            if processo.poll() is None:
                processo.kill()
                processo.wait()
            leitor.join(timeout=5)
    assert len([evento for evento in eventos if evento["tipo"] == "resultado"]) == 1
    assert eventos[-1]["tipo"] == "fim"
