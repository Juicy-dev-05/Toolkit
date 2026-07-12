# Toolkit

Sistema local/offline de manutenção de computadores.

O Toolkit roda um backend local em Python e futuramente exibirá informações em uma interface web via localhost. O terminal é o motor interno, mas o usuário verá o feedback pelo frontend web.

## Versão

**0.1.0** — Primeira versão funcional do backend Linux.

## Status

- Backend funcional com FastAPI
- 16 tarefas de diagnóstico/manutenção registradas
- API REST completa em localhost
- Frontend SPA completo (HTML/CSS/JS) com autenticação, dashboard e execução de tarefas
- Suporte Windows: placeholder apenas

## Tecnologias

- **Backend:** Python 3.12+, FastAPI, Uvicorn
- **Monitoramento:** psutil, distro
- **Banco de dados:** SQLite (via Python padrão)
- **Configuração:** python-dotenv
- **Plataforma:** Linux (Debian/Ubuntu)

## Estrutura do Projeto

```
toolkit/
├── run_linux.sh                      # Inicializador Linux (chmod +x)
├── run_windows.bat                   # Placeholder Windows
├── setup/
│   ├── linux/
│   │   └── setup_linux.py            # Setup: venv, deps, .env, migration
│   └── windows/
│       └── setup_windows.py          # Placeholder Windows
│
├── core/
│   ├── VERSION                       # 0.1.0
│   ├── core.config.json              # Configuração principal
│   │
│   ├── backend/
│   │   ├── requirements.txt          # Dependências Python
│   │   ├── .env / .env.example       # Variáveis de ambiente
│   │   └── server/
│   │       ├── __init__.py
│   │       ├── main.py               # App FastAPI principal
│   │       │
│   │       ├── routes/               # Endpoints da API
│   │       │   ├── __init__.py
│   │       │   ├── auth.py           # Login local
│   │       │   ├── system.py         # Info do sistema
│   │       │   ├── tasks.py          # Gerenciamento de tarefas
│   │       │   └── updates.py        # Atualizações (placeholder)
│   │       │
│   │       ├── settings/             # Configurações centralizadas
│   │       │   ├── __init__.py
│   │       │   ├── config.py         # Carrega .env
│   │       │   ├── paths.py          # Caminhos do projeto
│   │       │   ├── security.py       # Tokens e segurança
│   │       │   └── version.py        # Versão do sistema
│   │       │
│   │       ├── database/             # SQLite
│   │       │   ├── __init__.py
│   │       │   ├── connection.py     # Conexão SQLite
│   │       │   ├── migrate.py        # Migrações
│   │       │   └── schema.sql        # Schema inicial
│   │       │
│   │       ├── services/             # Serviços internos
│   │       │   ├── __init__.py
│   │       │   ├── command_runner.py  # Executor seguro de comandos
│   │       │   ├── dependency_checker.py
│   │       │   ├── github_updater.py  # Placeholder
│   │       │   ├── internet_checker.py
│   │       │   └── task_manager.py    # Gerenciador de tarefas
│   │       │
│   │       └── modules/              # Módulos de tarefas
│   │           ├── __init__.py
│   │           └── linux/
│   │               ├── __init__.py
│   │               ├── registry.py    # Registro de tarefas
│   │               ├── diagnostics.py # Diagnósticos do sistema
│   │               ├── maintenance.py # Manutenção controlada
│   │               ├── network.py     # Testes de rede
│   │               ├── packages.py    # Gerenciamento APT
│   │               ├── performance.py # Monitoramento de processos
│   │               ├── ports.py       # Portas e conflitos
│   │               └── storage.py     # Uso de disco
│   │
│   ├── frontend/                     # Frontend SPA
│   │   └── index.html              # App completo: auth, success, dashboard
│   │
│   ├── launcher/                     # Inicializadores
│   │   ├── start_linux.py            # Inicia o backend
│   │   ├── stop_linux.py             # Para o backend
│   │   └── restart_linux.py          # Reinicia o backend
│   │
│   └── storage/                      # Dados locais
│       ├── data/
│       │   ├── database/             # toolkit.db
│       │   ├── config/
│       │   ├── backups/
│       │   └── reports/
│       ├── runtime/
│       │   ├── logs/                 # server.log
│       │   ├── cache/
│       │   └── pids/                 # toolkit.pid
│       ├── vendor/wheels/
│       └── updates/
│
├── README.md
├── .gitignore
├── LICENSE                           # MIT
└── NOTICE.md
```

## Executar no Linux

```bash
cd toolkit
chmod +x run_linux.sh
./run_linux.sh
```

O inicializador Linux irá:

1. Verificar o sistema operacional.
2. Verificar se `apt-get` está disponível.
3. Instalar dependências obrigatórias do sistema via `apt`.
4. Executar o setup interno do Toolkit (venv, deps Python, banco).
5. Mostrar: `Dependências instaladas. Você está rodando o Toolkit local.`
6. Iniciar o Toolkit local em `http://127.0.0.1:8787`.

### Gerenciamento do Backend

```bash
# Iniciar
python3 core/launcher/start_linux.py

# Parar
python3 core/launcher/stop_linux.py

# Reiniciar
python3 core/launcher/restart_linux.py
```

## Frontend

O frontend é uma SPA completa servida em `http://127.0.0.1:8787`.

### Fluxo de Autenticação

1. **Login Page** — formulário com email + senha (credenciais padrão: `admin` / `admin123`)
2. **Success Page** — tela de confirmação com animação de checkmark e botão "Entrar no painel"
3. **Dashboard** — painel com:
   - Cards de stats: CPU, Memória RAM, Disco (com barras de progresso coloridas)
   - Grid de sistema: hostname, kernel, distro, uptime
   - Grid de 16 tarefas分类ategorized (diagnóstico, rede, pacotes, manutenção, performance, portas, storage)
   - Painel de resultados em tempo real com polling a cada 500ms

## API REST

Após iniciar, a API estará disponível em `http://127.0.0.1:8787`.

### Endpoints

#### Geral

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/` | Status do servidor |
| GET | `/api/health` | Health check |

#### Sistema

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/system/health` | Saúde do sistema |
| GET | `/api/system/info` | Informações detalhadas (hostname, OS, kernel, distro, CPU, RAM, disco, uptime) |

#### Tarefas

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/tasks` | Lista todas as tarefas registradas |
| POST | `/api/tasks/run` | Executa uma tarefa |
| GET | `/api/tasks/{run_id}` | Consulta resultado de uma execução |

#### Autenticação

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/auth/login` | Login local simples |

#### Atualizações

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/updates/status` | Status das atualizações (placeholder) |

## Exemplos de Uso com curl

### Verificar status

```bash
curl http://127.0.0.1:8787/
curl http://127.0.0.1:8787/api/health
curl http://127.0.0.1:8787/api/system/health
curl http://127.0.0.1:8787/api/system/info
```

### Listar tarefas

```bash
curl http://127.0.0.1:8787/api/tasks
```

### Executar tarefa

```bash
# Diagnóstico geral
curl -X POST http://127.0.0.1:8787/api/tasks/run \
  -H "Content-Type: application/json" \
  -d '{"task_id":"diagnostic.general"}'

# Diagnóstico de CPU
curl -X POST http://127.0.0.1:8787/api/tasks/run \
  -H "Content-Type: application/json" \
  -d '{"task_id":"diagnostic.cpu"}'

# Top processos
curl -X POST http://127.0.0.1:8787/api/tasks/run \
  -H "Content-Type: application/json" \
  -d '{"task_id":"performance.top_processes"}'
```

### Consultar resultado

```bash
# Substitua {run_id} pelo ID retornado na execução
curl http://127.0.0.1:8787/api/tasks/{run_id}
```

### Login

```bash
curl -X POST http://127.0.0.1:8787/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

## Tarefas Disponíveis

### Diagnóstico

| ID | Título | Descrição | Nível |
|----|--------|-----------|-------|
| `diagnostic.general` | Diagnóstico Geral | Informações gerais do sistema | safe |
| `diagnostic.cpu` | Diagnóstico de CPU | Detalhes da CPU | safe |
| `diagnostic.memory` | Diagnóstico de Memória | Detalhes da RAM | safe |
| `diagnostic.disk` | Diagnóstico de Disco | Uso de disco | safe |

### Rede

| ID | Título | Descrição | Nível |
|----|--------|-----------|-------|
| `network.ping` | Ping de Rede | Teste com 1.1.1.1 | safe |
| `network.dns` | Teste de DNS | Resolução google.com | safe |
| `network.open_ports` | Portas de Rede | Lista portas abertas | safe |

### Pacotes

| ID | Título | Descrição | Nível |
|----|--------|-----------|-------|
| `packages.apt_check` | Verificação APT | Integridade dos pacotes | safe |
| `packages.updates_available` | Atualizações Disponíveis | Pacotes com atualização | safe |

### Manutenção

| ID | Título | Descrição | Nível | Root |
|----|--------|-----------|-------|------|
| `maintenance.fix_broken_packages` | Corrigir Pacotes Quebrados | dpkg configure + apt -f | moderate | sim |
| `maintenance.clean_apt_cache` | Limpar Cache APT | autoclean + clean | safe | sim |
| `maintenance.clean_journal` | Limpar Journal | vacuum 7 dias | safe | sim |

### Performance

| ID | Título | Descrição | Nível |
|----|--------|-----------|-------|
| `performance.top_processes` | Top Processos | CPU e memória | safe |

### Portas

| ID | Título | Descrição | Nível |
|----|--------|-----------|-------|
| `ports.listening` | Portas em Escuta | TCP/UDP | safe |
| `ports.check_conflicts` | Conflitos de Porta | Portas comuns (3000, 8080, 8787...) | safe |

### Armazenamento

| ID | Título | Descrição | Nível |
|----|--------|-----------|-------|
| `storage.disk_usage` | Uso de Disco | Partição raiz | safe |

## Configuração

As configurações ficam em `core/backend/.env`:

```env
TOOLKIT_HOST=127.0.0.1
TOOLKIT_PORT=8787
TOOLKIT_ENV=development

TOOLKIT_ADMIN_USER=admin
TOOLKIT_ADMIN_PASSWORD=admin123
TOOLKIT_SECRET_KEY=change-this-local-secret

TOOLKIT_DB_PATH=core/storage/data/database/toolkit.db
TOOLKIT_AUTO_UPDATE=true
TOOLKIT_GITHUB_BRANCH=main
```

## Segurança

- Nenhum comando livre é aceito pela API
- Comandos são executados via `asyncio.create_subprocess_exec` (nunca `shell=True`)
- Ações destrutivas (rm -rf, autoremove) não são executadas nesta versão
- Tarefas perigosas exigem root e estão marcadas como `moderate`
- O backend só aceita conexões em `127.0.0.1` (localhost)
- Senha de admin deve ser alterada em produção

## Logs e Dados

- **Logs do servidor:** `core/storage/runtime/logs/server.log`
- **PID do processo:** `core/storage/runtime/pids/toolkit.pid`
- **Banco de dados:** `core/storage/data/database/toolkit.db`
- **Cache:** `core/storage/runtime/cache/`
- **Backups:** `core/storage/data/backups/`
- **Relatórios:** `core/storage/data/reports/`

## Roadmap

- [x] Frontend web completo (SPA HTML/CSS/JS)
- [x] Dashboard em tempo real (CPU, RAM, Disco, sistema)
- [x] Autenticação local com fluxo login → success → dashboard
- [ ] Histórico de tarefas no banco de dados
- [ ] Sistema de auto-atualização via GitHub
- [ ] Suporte a Windows
- [ ] Tarefas de manutenção avançada
- [ ] Sistema de notificações/alertas
- [ ] Exportação de relatórios
- [ ] Autenticação completa com JWT
- [ ] Rate limiting e proteção contra abuso

## Licença

MIT License — veja [LICENSE](LICENSE) para detalhes.

## Notice

Veja [NOTICE.md](NOTICE.md) para informações sobre atribuições.
