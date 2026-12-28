"""Executa o pytest e transmite eventos JSON para o painel."""

import json
import os
import sys
import threading

import pytest


class Monitor:
    def __init__(self):
        self.parar = threading.Event()
        self.resultados = {}
        self.sessao = None

    def emitir(self, tipo, **dados):
        print(json.dumps({"tipo": tipo, **dados}, ensure_ascii=True), flush=True)

    def aguardar_parada(self, entrada):
        with entrada:
            for linha in entrada:
                if linha.strip() == "parar":
                    self.parar.set()
                    break

    def pytest_sessionstart(self, session):
        self.sessao = session

    def pytest_collection_finish(self, session):
        self.emitir("coleta", testes=[item.nodeid for item in session.items])

    def pytest_collectreport(self, report):
        if report.failed:
            self.emitir("erro", mensagem=f"Erro na coleta: {report.nodeid}\n{report.longrepr}")

    def pytest_internalerror(self, excrepr):
        self.emitir("erro", mensagem=f"Erro interno do pytest:\n{excrepr}")

    def pytest_runtest_logstart(self, nodeid, location):
        self.emitir("inicio", teste=nodeid)

    def pytest_runtest_logreport(self, report):
        resultado = self.resultados.setdefault(report.nodeid, {"estado": "APROVADO", "detalhes": ""})
        if report.failed:
            resultado["estado"] = "FALHOU" if report.when == "call" else "ERRO"
            resultado["detalhes"] += f"\n[{report.when}]\n{report.longrepr}"
        elif report.skipped and resultado["estado"] == "APROVADO":
            resultado["estado"] = "IGNORADO"
            resultado["detalhes"] = str(report.longrepr)
        if report.when == "teardown":
            self.emitir("resultado", teste=report.nodeid, **resultado)

    def pytest_runtest_logfinish(self, nodeid, location):
        if self.parar.is_set() and self.sessao is not None:
            self.sessao.shouldstop = "Execução interrompida pelo painel."

    def pytest_sessionfinish(self, session, exitstatus):
        self.emitir("fim", codigo=int(exitstatus))


def main():
    monitor = Monitor()
    entrada = os.fdopen(os.dup(sys.stdin.fileno()), encoding="utf-8")
    threading.Thread(target=monitor.aguardar_parada, args=(entrada,), daemon=True).start()
    caminhos = sys.argv[1:] or ["tests"]
    return pytest.main(["-p", "no:terminal", "-p", "no:cacheprovider", *caminhos], plugins=[monitor])


if __name__ == "__main__":
    sys.exit(main())
