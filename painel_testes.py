"""Painel desktop para acompanhar a execução dos testes do projeto."""

import json
import os
from pathlib import Path
from queue import Empty, Queue
import subprocess
import sys
from threading import Thread

from kivy.config import Config

Config.set("graphics", "fullscreen", "auto")

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics import Color, Line, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
import kivy


RAIZ = Path(__file__).resolve().parent
LabelBase.register(name="Terminal", fn_regular=str(Path(kivy.__file__).parent / "data" / "fonts" / "RobotoMono-Regular.ttf"))

FUNDO = (0.025, 0.035, 0.075, 1)
PAINEL = (0.045, 0.065, 0.12, 1)
BORDA = (0.13, 0.32, 0.44, 1)
CIANO = (0.34, 0.86, 1, 1)
VERDE = (0.40, 0.95, 0.67, 1)
VERMELHO = (1, 0.37, 0.45, 1)
AMARELO = (1, 0.80, 0.36, 1)
TEXTO = (0.82, 0.90, 0.96, 1)
SUAVE = (0.51, 0.63, 0.73, 1)


def rotulo(texto, tamanho=14, cor=TEXTO, altura=None):
    label = Label(text=texto, font_name="Terminal", font_size=dp(tamanho), color=cor,
                  size_hint_y=None if altura else 1, height=dp(altura) if altura else 0,
                  halign="left", valign="middle")
    label.bind(size=lambda obj, tamanho: setattr(obj, "text_size", tamanho))
    return label


class Cartao(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*PAINEL)
            self.fundo = RoundedRectangle(radius=[dp(12)])
            Color(*BORDA)
            self.borda = Line(rounded_rectangle=(0, 0, 0, 0, dp(12)), width=1)
        self.bind(pos=self._ajustar, size=self._ajustar)

    def _ajustar(self, *_):
        self.fundo.pos, self.fundo.size = self.pos, self.size
        self.borda.rounded_rectangle = (*self.pos, *self.size, dp(12))


def botao(texto, cor=CIANO, altura=46):
    return Button(text=texto, font_name="Terminal", font_size=dp(13), bold=True,
                  size_hint_y=None, height=dp(altura), background_normal="",
                  background_color=(0.07, 0.15, 0.22, 1), color=cor)


class PainelTestes(App):
    title = "Bateria Social // Central de Testes"

    def build(self):
        Window.clearcolor = FUNDO
        Window.bind(on_request_close=self.solicitar_saida)
        self.eventos = Queue()
        self.processo = None
        self.encerrando = False
        self.resultados = {}
        self.total = 0
        self.erros = []

        principal = BoxLayout(orientation="vertical", padding=dp(22), spacing=dp(14))
        topo = BoxLayout(size_hint_y=None, height=dp(64), spacing=dp(12))
        marca = BoxLayout(orientation="vertical")
        marca.add_widget(rotulo("[+]  BATERIA SOCIAL  //  TEST COMMAND", 20, CIANO))
        marca.add_widget(rotulo("PAINEL DE DIAGNOSTICO  /  PYTEST + PLAYWRIGHT", 11, SUAVE))
        topo.add_widget(marca)
        self.executar = botao("[>] EXECUTAR TESTES", VERDE)
        self.executar.size_hint_x = None
        self.executar.width = dp(190)
        self.executar.bind(on_release=self.iniciar)
        topo.add_widget(self.executar)
        sair = botao("[X] SAIR", VERMELHO)
        sair.size_hint_x = None
        sair.width = dp(110)
        sair.bind(on_release=self.solicitar_saida)
        topo.add_widget(sair)
        principal.add_widget(topo)

        resumo = Cartao(orientation="vertical", padding=dp(16), spacing=dp(8), size_hint_y=None, height=dp(126))
        self.status = rotulo("SISTEMA PRONTO  //  aguardando comando", 14, CIANO, 24)
        resumo.add_widget(self.status)
        self.progresso = ProgressBar(max=1, value=0, size_hint_y=None, height=dp(18))
        resumo.add_widget(self.progresso)
        self.contadores = rotulo("TOTAL  0     APROVADOS  0     FALHAS  0     IGNORADOS  0", 13, TEXTO, 24)
        resumo.add_widget(self.contadores)
        principal.add_widget(resumo)

        corpo = BoxLayout(spacing=dp(14))
        lista = Cartao(orientation="vertical", padding=dp(14), spacing=dp(8), size_hint_x=0.48)
        lista.add_widget(rotulo("[+]  TESTES  /  SELECIONE PARA INSPECIONAR", 13, CIANO, 28))
        scroll = ScrollView()
        self.lista = BoxLayout(orientation="vertical", spacing=dp(4), size_hint_y=None)
        self.lista.bind(minimum_height=self.lista.setter("height"))
        scroll.add_widget(self.lista)
        lista.add_widget(scroll)
        corpo.add_widget(lista)

        detalhes = Cartao(orientation="vertical", padding=dp(14), spacing=dp(8), size_hint_x=0.52)
        detalhes.add_widget(rotulo("[>]  TERMINAL  /  DETALHES DO TESTE", 13, CIANO, 28))
        self.detalhes = TextInput(text="Selecione um teste para ver o resultado e os detalhes.",
                                  readonly=True, multiline=True, font_name="Terminal", font_size=dp(13),
                                  foreground_color=TEXTO, background_normal="", background_active="",
                                  background_color=(0.025, 0.04, 0.075, 1), padding=dp(12),
                                  cursor_color=CIANO)
        detalhes.add_widget(self.detalhes)
        corpo.add_widget(detalhes)
        principal.add_widget(corpo)
        principal.add_widget(rotulo("LOCAL // DADOS ISOLADOS NO NAVEGADOR   •   ESCOLHA UM TESTE PARA INSPECIONAR", 10, SUAVE, 22))
        Clock.schedule_interval(self.processar_eventos, 0.1)
        Clock.schedule_once(self.iniciar, 0)
        return principal

    def iniciar(self, *_):
        if self.processo is not None:
            return
        self.lista.clear_widgets()
        self.resultados.clear()
        self.erros.clear()
        self.total = 0
        self.progresso.max, self.progresso.value = 1, 0
        self.atualizar_contadores()
        self.detalhes.text = "Inicializando o pytest..."
        self.status.text = "INICIANDO  //  preparando testes"
        self.executar.disabled = True
        ambiente = os.environ.copy()
        ambiente["PYTHONIOENCODING"] = "utf-8"
        try:
            self.processo = subprocess.Popen(
                [sys.executable, "-u", str(RAIZ / "monitor_pytest.py")],
                cwd=RAIZ, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, encoding="utf-8", errors="replace", env=ambiente,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
        except OSError as erro:
            self.executar.disabled = False
            self.status.text = "ERRO  //  não foi possível iniciar o pytest"
            self.detalhes.text = str(erro)
            return
        Thread(target=self.ler_processo, args=(self.processo,), daemon=True).start()

    def ler_processo(self, processo):
        def ler_erros():
            for linha in processo.stderr:
                self.eventos.put({"tipo": "log", "mensagem": linha})

        leitor = Thread(target=ler_erros, daemon=True)
        leitor.start()
        for linha in processo.stdout:
            try:
                evento = json.loads(linha)
            except json.JSONDecodeError:
                self.eventos.put({"tipo": "log", "mensagem": linha})
            else:
                if isinstance(evento, dict) and isinstance(evento.get("tipo"), str):
                    self.eventos.put(evento)
                else:
                    self.eventos.put({"tipo": "log", "mensagem": linha})
        codigo = processo.wait()
        leitor.join()
        self.eventos.put({"tipo": "processo_encerrado", "codigo": codigo})

    def processar_eventos(self, _dt):
        while True:
            try:
                evento = self.eventos.get_nowait()
            except Empty:
                break
            tipo = evento.get("tipo")
            if tipo == "coleta":
                self.total = len(evento["testes"])
                self.progresso.max = max(self.total, 1)
                self.status.text = f"ONLINE  //  {self.total} testes encontrados"
                if not self.erros:
                    self.detalhes.text = "Selecione um teste para ver o resultado e os detalhes."
                for nome in evento["testes"]:
                    self.adicionar_teste(nome)
                self.atualizar_contadores()
            elif tipo == "inicio":
                self.status.text = "EM EXECUÇÃO  //  " + evento["teste"]
                if evento["teste"] in self.resultados:
                    self.resultados[evento["teste"]]["botao"].text = "[>]  " + evento["teste"]
            elif tipo == "resultado":
                resultado = self.resultados.get(evento["teste"])
                if resultado is not None:
                    resultado.update(evento)
                    cores = {"APROVADO": VERDE, "FALHOU": VERMELHO, "ERRO": VERMELHO, "IGNORADO": AMARELO}
                    resultado["botao"].color = cores[evento["estado"]]
                    resultado["botao"].text = f'{evento["estado"]}  //  {evento["teste"]}'
                    self.atualizar_contadores()
                    if evento["estado"] in ("FALHOU", "ERRO"):
                        self.mostrar_detalhes(evento["teste"])
            elif tipo in ("erro", "log"):
                self.erros.append(evento["mensagem"])
                if tipo == "erro":
                    self.detalhes.text = evento["mensagem"]
            elif tipo == "processo_encerrado":
                self.processo = None
                self.executar.disabled = False
                codigo = evento["codigo"]
                self.status.text = "CONCLUÍDO  //  EXECUÇÃO FINALIZADA" if codigo == 0 else f"EXECUÇÃO ENCERRADA  //  código {codigo}"
                if codigo != 0 and not any(r.get("estado") in ("FALHOU", "ERRO") for r in self.resultados.values()):
                    self.detalhes.text = "".join(self.erros) or f"Pytest encerrou com código {codigo}."
                if self.encerrando:
                    self.stop()

    def adicionar_teste(self, nome):
        item = botao("[ ]  " + nome, SUAVE, 48)
        item.halign = "left"
        item.valign = "middle"
        item.bind(size=lambda obj, tamanho: setattr(obj, "text_size", (tamanho[0] - dp(16), tamanho[1])))
        item.bind(on_release=lambda _botao, teste=nome: self.mostrar_detalhes(teste))
        self.resultados[nome] = {"botao": item, "estado": "PENDENTE", "detalhes": ""}
        self.lista.add_widget(item)

    def mostrar_detalhes(self, nome):
        resultado = self.resultados[nome]
        self.detalhes.text = f'{nome}\n\nSTATUS: {resultado["estado"]}\n\n{resultado["detalhes"] or "Nenhum detalhe adicional."}'

    def atualizar_contadores(self):
        estados = [resultado["estado"] for resultado in self.resultados.values()]
        aprovados = estados.count("APROVADO")
        falhas = estados.count("FALHOU") + estados.count("ERRO")
        ignorados = estados.count("IGNORADO")
        self.progresso.value = aprovados + falhas + ignorados
        self.contadores.text = f"TOTAL  {self.total}     APROVADOS  {aprovados}     FALHAS  {falhas}     IGNORADOS  {ignorados}"

    def solicitar_saida(self, *_):
        if self.processo is None:
            self.stop()
        elif not self.encerrando:
            self.encerrando = True
            self.status.text = "ENCERRANDO  //  aguardando o teste atual finalizar..."
            try:
                self.processo.stdin.write("parar\n")
                self.processo.stdin.flush()
            except (BrokenPipeError, OSError):
                pass
        return True


if __name__ == "__main__":
    PainelTestes().run()
