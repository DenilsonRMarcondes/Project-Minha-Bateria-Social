# ⚡ Minha Bateria Social

Um projeto web interativo e visualmente intuitivo para medir e registrar o nível da sua "bateria social". Com interface estilo **Liquid Glass** inspirada na Apple, emojis flutuantes animados e diversas funcionalidades de acompanhamento de humor, o usuário pode arrastar um slider para comunicar sua disposição social — e acompanhar a evolução ao longo da semana.

## 🚀 Funcionalidades

* **Slider Interativo:** Arraste o ícone ⚡ pela barra para ajustar o nível de energia social. Suporta mouse, toque (mobile) e teclado (← →).
* **Barra de Estados com Efeito Glass:** Segmentos coloridos com reflexo de vidro (bolha Liquid Glass) que pulsam ao trocar de estado.
* **Balão Flutuante:** Exibe o estado atual enquanto o slider é arrastado.
* **Indicador de Bateria (Pilha):** Ícone estilo pilha que enche e esvazia conforme o nível, com cor e porcentagem dinâmicas.
* **Mensagens Motivacionais:** Frase personalizada para cada estado de energia.
* **Emojis Flutuantes no Fundo:** Partículas de emoji animadas com física de repulsão ao passar o mouse e drag & drop interativo.
* **Botão Registrar:** Salva o estado atual com data e hora no histórico persistente (localStorage).
* **Histórico Completo com CRUD:** Visualizar, editar e excluir registros individualmente, com modais Liquid Glass de confirmação.
* **Filtrar Histórico:** Filtre registros por estado ou por data.
* **Limpar Histórico:** Apaga todos os registros com confirmação via modal.
* **Gráfico Semanal:** Linha de evolução dos últimos 7 dias com média diária por estado (Chart.js).
* **Tema Claro / Escuro:** Alternância de tema salva no localStorage.
* **Tela de Login:** Interface demonstrativa acessível pela página principal; não realiza autenticação nem envia credenciais.
* **Painel de Testes:** Aplicativo desktop em tela cheia para acompanhar a execução do pytest e consultar resultados e falhas.
* **Confete ao atingir "No topo":** Efeito de confete ao registrar o estado máximo (canvas-confetti).
* **Badges de Contagem:** Contador de registros do dia por estado na legenda.
* **Personalizar Estados e Mensagens:** Modal para editar nome, emoji e mensagem motivacional de cada estado.
* **Animação de Entrada:** Card animado ao carregar a página.
* **Favicon SVG:** Ícone personalizado estilo bateria com efeito glass.
* **Responsivo:** Funciona em desktop e mobile.

## 🛠️ Tecnologias Utilizadas

* **HTML5 / CSS3 / JavaScript (Vanilla)**
* **Bootstrap 5.3.3** — layout, utilitários e grid
* **Bootstrap Icons 1.11.3** — ícones nos botões e histórico
* **Chart.js 4.4.3** — gráfico de linha semanal
* **canvas-confetti 1.9.3** — efeito de confete
* **localStorage** — persistência de histórico, tema, estados e mensagens personalizados
* **CSS Liquid Glass** — `backdrop-filter`, transparências, inset box-shadows e pseudo-elementos para reflexo de vidro
* **Canvas API** — emojis flutuantes com física e interação de mouse
* **Python 3.12 / pytest / Playwright** — testes automatizados das páginas e do monitor
* **Kivy** — painel desktop de acompanhamento dos testes
* **MySQL 8.0.16+** — esquema opcional para uma futura integração com backend

## 📊 Estados da Bateria Social

O medidor reflete 7 níveis de energia (personalizáveis):

| # | Estado | Emoji | Cor |
|---|--------|-------|-----|
| 1 | Muito esgotado | 😞 | Vermelho `#ff4d4d` |
| 2 | Esgotado | 🙁 | Rosa `#ff7aa2` |
| 3 | Baixo | 😕 | Amarelo `#ffd966` |
| 4 | Neutro | 😐 | Amarelo `#ffd966` |
| 5 | Bem | 🙂 | Verde `#6fdc6f` |
| 6 | Animado | 😊 | Azul `#6fd0ff` |
| 7 | No topo | 😁 | Azul `#6fd0ff` |

## ⚙️ Como Executar o Projeto

Abra o arquivo `index.html` diretamente em qualquer navegador moderno (Chrome, Edge, Firefox ou Safari). Para acessar a tela demonstrativa de login, clique em **Entrar na conta**; ela também pode ser aberta pelo arquivo `login.html`. A documentação visual está em `docs.html`.

> A aplicação web não requer servidor back-end nem instalação de dependências locais. Bibliotecas externas são carregadas via CDN e exigem acesso à internet.

## 🗄️ Banco de dados opcional

O arquivo `banco.sql` cria um banco e tabelas para usuários, estados personalizados, registros e configurações no **MySQL 8.0.16 ou superior**. Execute-o em um servidor MySQL com permissão para criar o banco, por exemplo:

```shell
mysql -u seu_usuario -p --default-character-set=utf8mb4 -e "source banco.sql"
```

O script cria somente a estrutura: a aplicação continua usando `localStorage`, e o login continua sendo uma demonstração. Para conectar o banco, é necessário implementar um backend que autentique usuários, armazene hashes de senha com uma biblioteca apropriada (como Argon2id ou bcrypt), restrinja os dados ao usuário autenticado e forneça os valores padrão dos estados quando não houver personalização. Nunca coloque credenciais do MySQL ou lógica de autenticação no JavaScript do navegador.

No esquema SQL, os registros guardam a posição do estado e o texto exibido quando foram criados. A data e a hora são locais, sem fuso horário. A aplicação atual não utiliza essas tabelas: seus dados continuam no `localStorage` e não são migrados automaticamente. Registros existentes podem não conter informações suficientes para recuperar a posição original após uma personalização.

## 🧪 Testes automatizados

Os testes usam Python 3.12, pytest e Playwright com Chromium. No PowerShell, na raiz do projeto, crie um ambiente virtual e instale as dependências:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

Execute a suíte:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Os testes verificam seleção de estados, histórico, gráfico, filtros, personalização, tema, login e layout em telas pequenas, além dos eventos de sucesso, falha, erro e interrupção do monitor. Cada teste de página usa um contexto de navegador isolado e um servidor local temporário. É necessário acesso à internet para carregar as bibliotecas do projeto via CDN; os testes não conectam ao MySQL.

### Painel desktop de testes

Após a instalação acima, abra o painel em tela cheia:

```powershell
.\.venv\Scripts\python.exe painel_testes.py
```

O painel inicia a suíte automaticamente em segundo plano e mostra o progresso e os totais de aprovados, falhas e ignorados. Selecione um teste para consultar seu resultado e os detalhes disponíveis. Use **Executar testes** para repetir ou **Sair** para fechar. Se houver uma execução em andamento, o painel aguarda o teste atual terminar e solicita a interrupção antes de fechar; um teste travado pode atrasar a saída.

O painel usa o mesmo ambiente Python em que foi iniciado. Se houver erro ao iniciar os testes, confira no painel se pytest e Playwright estão instalados nesse ambiente e se o Chromium foi instalado; para falhas das páginas, confira também a conexão com as CDNs.

## 💡 Estrutura do Projeto

```text
Project-Minha-Bateria-Social/
├── index.html          # Estrutura HTML e lógica JS principal (inline)
├── login.html          # Interface demonstrativa de login
├── docs.html           # Documentação visual do projeto
├── banco.sql           # Esquema opcional para MySQL
├── requirements-dev.txt # Dependências dos testes
├── painel_testes.py    # Painel Kivy de acompanhamento
├── monitor_pytest.py   # Eventos do pytest para o painel
├── tests/
│   ├── test_paginas.py # Testes das páginas no navegador
│   └── test_monitor_pytest.py # Testes do monitor
├── favicon.svg         # Ícone do site (bateria estilo glass)
├── style/
│   ├── style.css       # Estilos compartilhados (Liquid Glass, animações, temas)
│   └── login.css       # Estilos da tela de login
├── js/
│   ├── extras.js       # Funcionalidades extras da página principal
│   └── login.js        # Interações da tela demonstrativa de login
└── README.md           # Documentação do projeto (este arquivo)
```

## 🎨 Personalização

Acesse o botão **⚙️ Personalizar** dentro do app para editar nome, emoji e mensagem motivacional de cada estado diretamente pela interface. As alterações são salvas automaticamente no `localStorage`.

Para customizações avançadas no código, edite os arrays `estadosDefault` e `mensagensDefault` em `index.html`, ou os estilos em `style/style.css`.

---
*Feito com ⚡ para comunicar de forma divertida quando precisamos daquela pausa social!*
