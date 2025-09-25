# 🚀 Dotfiles Setup

**Sistema automatizado de gerenciamento de dotfiles para Linux** com interface moderna, detecção inteligente de distribuição e sistema robusto de symlinks.

## ✨ Features

- 🔗 **Sistema de Symlinks** - Criação segura de links simbólicos com backup automático
- 🔒 **Backup Automático** - Backup inteligente antes de qualquer alteração com restore
- 🎯 **Suporte Multi-Distribuição** - Arch Linux, Ubuntu e derivados
- ⚡ **Interface Moderna** - Terminal colorido com rich e typer
- 🔍 **Detecção Inteligente** - Identificação automática da distribuição Linux
- 📊 **Logging Avançado** - Logs coloridos com 5 níveis (DEBUG, INFO, SUCCESS, WARNING, ERROR)
- 🛡️ **Modo Dry-run** - Simule instalações sem aplicar mudanças
- 🔄 **Rollback Automático** - Desfaça alterações em caso de erro
- 📁 **Estrutura Flexível** - Configuração YAML baseada em gerenciadores de pacotes
- ✅ **Verificação de Status** - Check completo de symlinks e configurações
- � **Verificação de Pacotes** - Check individual de pacotes instalados em cada gerenciador
- �📦 **Gerenciadores de Pacotes** - Suporte completo a 5 gerenciadores diferentes
- 🎣 **Sistema de Hooks** - Scripts personalizados executados em diferentes etapas da instalação
- 📊 **Sistema de Relatórios** - Estatísticas detalhadas e histórico de operações

## 🐧 Distribuições Suportadas

- **Arch Linux** (Manjaro, EndeavourOS, ArcoLinux, etc.)
- **Ubuntu** (Pop!\_OS, Linux Mint, Elementary OS, etc.)
- **Desenvolvimento** (outras distribuições em modo de desenvolvimento)

## 📦 Gerenciadores de Pacotes

- `pacman` (Arch Linux)
- `apt` (Ubuntu/Debian)
- `yay` (AUR Helper)
- `flatpak` (Universal packages)
- `brew` (Homebrew para Linux)

## 🛠️ Instalação

```bash
git clone <este-repositorio>
cd dotfiles-setup
pip install -r requirements.txt
```

## 📁 Estrutura do Projeto

```
dotfiles-setup/
├── install.py              # 🎯 CLI principal
├── requirements.txt         # 📦 Dependências Python
├── .config/                # 📁 Seus dotfiles aqui
│   ├── nvim/               # ⚡ Configurações do Neovim
│   ├── zsh/                # 🐚 Configurações do Zsh
│   └── ...                 # 📄 Outras configurações
├── configs/                # ⚙️ Configurações do sistema
│   ├── packages.yaml       # 📦 Definições de pacotes
│   ├── mappings.yaml       # 🔗 Mapeamentos de arquivos
│   └── hooks.yaml          # 🎣 Scripts personalizados
└── utils/                  # 🔧 Utilitários do sistema
    ├── logger.py           # 📊 Sistema de logging
    ├── distro.py           # 🐧 Detecção de distribuição
    ├── config.py           # ⚙️ Gerenciamento de configuração
    ├── symlinks.py         # 🔗 Sistema de symlinks
    ├── packages.py         # 📦 Gerenciadores de pacotes
    ├── hooks.py            # 🎣 Sistema de hooks
    └── reports.py          # 📊 Sistema de relatórios

## 🆕 Configurações Incluídas

### 📁 Aplicações Suportadas

- **Git** 🔀 - Configuração completa com aliases, delta, GPG
- **SSH** 🔐 - Config seguro, múltiplas chaves, hosts personalizados
- **Neovim** ⚡ - Editor de texto moderno e poderoso
- **Zsh** 🐚 - Shell avançado com configurações customizadas

### 🔧 Git Configuration Features

- ✅ **Global .gitconfig** com aliases úteis e configurações modernas
- ✅ **Global .gitignore** com padrões para múltiplas linguagens
- ✅ **Delta integration** para diffs mais bonitos
- ✅ **GPG signing** configurado
- ✅ **Ferramentas CLI** - gh, hub, lazygit, gitui

### 🔐 SSH Configuration Features

- ✅ **Config seguro** with modern crypto algorithms
- ✅ **Multiple identities** - GitHub, GitLab, work, personal
- ✅ **Jump hosts** e proxy configurations
- ✅ **Key management** utilities (keychain, ssh-agent)
- ✅ **Setup guide** com comandos para geração de chaves
```

## 🚀 Uso

### Interface de Linha de Comando

```bash
# 📋 Mostrar ajuda e comandos disponíveis
python install.py --help

# ℹ️ Mostrar informações do sistema e dotfiles disponíveis
python install.py info

# 📊 Verificar status dos symlinks existentes
python install.py status

# 🔗 Instalar dotfiles (modo dry-run recomendado primeiro)
python install.py install --dry-run

# 🔗 Instalar dotfiles (modo real)
python install.py install

# 🗑️ Remover symlinks e restaurar backups
python install.py uninstall --dry-run
```

### Comandos Disponíveis

| Comando     | Descrição                    | Recursos Principais                                  |
| ----------- | ---------------------------- | ---------------------------------------------------- |
| `info`      | Informações do sistema       | Detecta distro, lista dotfiles, mostra gerenciadores |
| `install`   | Instala dotfiles e pacotes   | Dry-run, backup automático, hooks personalizados     |
| `status`    | Verifica status atual        | Symlinks + **verificação individual de pacotes**     |
| `check`     | Verifica pacotes específicos | **Novo!** Check individual por gerenciador           |
| `uninstall` | Remove dotfiles              | Restaura backups, dry-run, hooks personalizados      |
| `reports`   | Histórico de operações       | Estatísticas detalhadas, filtros, visualização       |

#### `info` - Informações do Sistema

```bash
python install.py info [--verbose/-v]
```

- Detecta distribuição Linux
- Lista dotfiles disponíveis em `.config/`
- Mostra aplicações suportadas
- Exibe pacotes configurados por gerenciador
- Mostra gerenciadores de pacotes disponíveis

#### `install` - Instalação de Dotfiles

```bash
python install.py install [opções]
```

**Opções:**

- `--dry-run/-d` - Simular sem aplicar mudanças
- `--verbose/-v` - Output detalhado
- `--skip-packages` - Pular instalação de pacotes (apenas symlinks)
- `--force/-f` - Sobrescrever arquivos sem backup

**Processo:**

1. 📦 Instala pacotes necessários com gerenciadores apropriados
2. 🔒 Cria backups de arquivos existentes
3. 🔗 Cria symlinks para dotfiles

#### `status` - Verificação de Status

```bash
python install.py status [--verbose/-v]
```

- 📦 Verifica gerenciadores de pacotes disponíveis
- 🔍 **Novo!** Verifica status de pacotes individuais instalados
- ✅ Verifica symlinks válidos
- ⚠️ Detecta symlinks quebrados
- ❌ Lista symlinks faltando
- 📊 Mostra summary completo com estatísticas de pacotes

#### `check` - Verificação de Pacotes Específicos

```bash
python install.py check [pacotes...] [opções]
```

**Opções:**

- `--manager/-m` - Especificar gerenciador (pacman, apt, yay, flatpak, brew)
- `--verbose/-v` - Output detalhado

**Exemplos:**

```bash
# Verificar todos os pacotes configurados
python install.py check

# Verificar pacotes específicos
python install.py check neovim git zsh

# Verificar apenas no pacman
python install.py check --manager pacman neovim git

# Verificação detalhada (mostra status em todos os gerenciadores)
python install.py check --verbose neovim
```

#### `uninstall` - Remoção de Dotfiles

```bash
python install.py uninstall [opções]
```

**Opções:**

- `--dry-run/-d` - Simular sem aplicar mudanças
- `--verbose/-v` - Output detalhado
- `--restore-backup` - Restaurar arquivos do backup (padrão: true)

#### `reports` - Histórico de Operações

```bash
python install.py reports [opções]
```

**Opções:**

- `--limit/-l` - Número de relatórios a mostrar (padrão: 10)
- `--detailed/-d` - Mostrar informações detalhadas

**Funcionalidades:**

- 📊 Histórico completo de instalações/desinstalações
- ⏱️ Duração e data de cada operação
- 📈 Estatísticas de sucesso (symlinks, hooks, pacotes)
- ❌ Lista de erros e avisos por operação
- 💾 Relatórios salvos em JSON para análise posterior
- 🔍 Identificação de dry-runs vs operações reais

## ⚙️ Configuração

### 📦 Pacotes (configs/packages.yaml)

```yaml
# Pacotes base do sistema
base:
  pacman: [git, curl, wget, vim, base-devel]
  apt: [git, curl, wget, vim, build-essential]

# Pacotes por aplicação
nvim:
  pacman: [neovim, nodejs, npm, python-pip]
  apt: [neovim, nodejs, npm, python3-pip]
  yay: [neovim-nightly-bin] # Pacotes do AUR

git:
  pacman: [git, git-lfs, delta, lazygit, gh, hub]
  apt: [git, git-lfs, git-delta, lazygit, gh, hub]
  yay: [gitui, git-extras, diff-so-fancy]
  flatpak: [io.github.shiftey.Desktop]

ssh:
  pacman: [openssh, keychain, sshfs, autossh, xclip]
  apt: [openssh-client, openssh-server, keychain, sshfs, autossh]
  yay: [ssh-audit, mosh]
  flatpak: [io.neovim.nvim] # Versão Flatpak (opcional)

zsh:
  pacman: [zsh, zsh-completions, zsh-syntax-highlighting]
  apt: [zsh, zsh-autosuggestions, zsh-syntax-highlighting]
  yay: [oh-my-zsh-git, powerlevel10k]
```

### 🔗 Mapeamentos (configs/mappings.yaml)

```yaml
# Mapeamentos de arquivos
nvim:
  - src: .config/nvim/
    dest: ~/.config/nvim/
    type: directory
    description: "Neovim configuration"

zsh:
  - src: .config/zsh/.zshrc
    dest: ~/.zshrc
    type: file
    description: "Zsh configuration"
  - src: .config/zsh/.zshenv
    dest: ~/.zshenv
    type: file
    description: "Zsh environment variables"

# Git mappings (.config/git/config.yaml)
mappings:
  - src: .gitconfig
    dest: ~/.gitconfig
  - src: .gitignore_global
    dest: ~/.gitignore_global

# SSH mappings (.config/ssh/config.yaml)
mappings:
  - src: config
    dest: ~/.ssh/config
  - src: setup_guide.md
    dest: ~/.ssh/setup_guide.md
```

## 📦 Sistema de Gerenciadores de Pacotes

### Gerenciadores Suportados

- **`pacman`** - Arch Linux (+ Manjaro, EndeavourOS)
- **`apt`** - Ubuntu/Debian (+ Pop!\_OS, Mint)
- **`yay`** - AUR Helper (Arch User Repository)
- **`flatpak`** - Universal packages
- **`brew`** - Homebrew para Linux

### Funcionalidades

- **🔍 Detecção Automática** - Identifica gerenciadores disponíveis no sistema
- **🎯 Gerenciador Primário** - Seleciona automaticamente baseado na distribuição
- **📦 Instalação Inteligente** - Usa o gerenciador correto para cada pacote
- **🛡️ Modo Seguro** - Dry-run para testar antes de instalar
- **⚠️ Tratamento de Erros** - Continua mesmo se alguns pacotes falharem
- **📊 Feedback Detalhado** - Mostra exatamente o que está sendo instalado

### Processo de Instalação de Pacotes

1. **Detecção** - Identifica gerenciadores disponíveis no sistema
2. **Base** - Instala pacotes essenciais do sistema primeiro
3. **Aplicações** - Instala pacotes específicos de cada app
4. **Fallback** - Pula gerenciadores não disponíveis graciosamente
5. **Relatório** - Mostra summary detalhado da instalação

## 🔗 Sistema de Symlinks

### Funcionalidades

- **🔒 Backup Automático** - Arquivos existentes são salvos em `~/.dotfiles-backup`
- **✅ Verificação de Integridade** - Confirma se symlinks foram criados corretamente
- **🔄 Rollback** - Desfaz alterações em caso de erro
- **⚠️ Detecção de Conflitos** - Identifica arquivos/diretórios existentes
- **📁 Suporte Completo** - Funciona com arquivos e diretórios
- **🛡️ Modo Seguro** - Dry-run para testar antes de aplicar

### Exemplo de Uso Completo

```bash
# 1. Verificar sistema (recomendado)
python install.py info

# 2. Testar instalação primeiro (recomendado)
python install.py install --dry-run

# 3. Verificar o que será feito
python install.py status

# 4. Aplicar as mudanças
python install.py install

# 5. Verificar resultado
python install.py status
```

## 📊 Exemplo de Output

### Comando info

```
🚀 Welcome to the dotfiles system!

✨ Automated installation
🔒 Automatic backup
🎯 Support for Arch & Ubuntu
⚡ Modern and fast interface

System: Arch Linux (rolling)
Status: Supported ✓

📁 Available configurations: nvim, zsh
📦 Supported applications: nvim, zsh, tmux, git

Package information:
  nvim:
    pacman: neovim, nodejs, npm, python-pip
    yay: neovim-nightly-bin
  zsh:
    pacman: zsh, zsh-completions
    yay: oh-my-zsh-git, powerlevel10k

Base system packages (pacman): git, curl, wget, vim
Configured package managers: pacman, apt, yay, flatpak, brew
System package managers: pacman, yay, flatpak
```

### Comando status

```
[1/2] 🔄 Checking installed packages
Available package managers: pacman, yay, flatpak
Primary package manager: pacman

[2/2] 🔄 Checking symlink status
📁 nvim (1 files)
  ✓ nvim: OK

📁 zsh (3 files)
  ✓ .zshrc: OK
  ✓ .zshenv: OK
  ✗ .zprofile: Not linked

Summary: 4 total links
✓ 3 valid symlinks
✗ 1 missing symlinks

📦 Checking individual package status...
📁 nvim
  📋 pacman packages:
    ✓ neovim
    ✓ nodejs
    ✗ npm
  📋 yay packages:
    ✓ neovim-nightly-bin

📁 zsh
  📋 pacman packages:
    ✓ zsh
    ✓ zsh-completions

Package Summary: 6 total packages
✓ 5 packages installed
✗ 1 packages missing
```

### Comando check

```bash
# Verificar pacotes específicos
$ python install.py check neovim git zsh --verbose

🔍 Checking package: neovim
  ✓ Found in pacman
  ✗ Not found in yay
  ✗ Not found in flatpak

🔍 Checking package: git
  ✓ Found in pacman

🔍 Checking package: zsh
  ✓ Found in pacman

Check Summary: 3 package(s) checked
✓ 3 packages found
```

### Comando install

```
[1/3] 🔄 Installing required packages
Available package managers: pacman, yay, flatpak

Installing base system packages...
✓ Installed 4 base packages with pacman

Installing packages for nvim...
Using pacman to install: neovim, nodejs, npm, python-pip
Using yay to install: neovim-nightly-bin
✓ Installed 4 packages with pacman
✓ Installed 1 packages with yay

Installing packages for zsh...
Using pacman to install: zsh, zsh-completions
Using yay to install: oh-my-zsh-git, powerlevel10k
✓ Installed 2 packages with pacman
✓ Installed 2 packages with yay

✅ All application packages installed successfully!

[2/3] 🔄 Creating backups of existing files
Created backup: ~/.dotfiles-backup/.zshrc_20240924_142130

[3/3] 🔄 Creating symlinks
Processing nvim configuration...
✓ nvim

Processing zsh configuration...
✓ .zshrc
✓ .zshenv
✓ .zprofile

✅ All 4 symlinks created successfully!
```

## 🎣 Sistema de Hooks

O sistema de hooks permite executar scripts personalizados em diferentes momentos da instalação/desinstalação dos dotfiles. Os hooks são configurados no arquivo `configs/hooks.yaml`.

### Tipos de Hooks Disponíveis

#### **Hooks de Instalação**

- `pre_install` - Executados antes de tudo (verificações do sistema)
- `pre_packages` - Executados antes da instalação de pacotes
- `post_packages` - Executados após instalação de pacotes (configurações)
- `pre_symlinks` - Executados antes da criação de symlinks (backups)
- `post_symlinks` - Executados após criação de symlinks (permissões)
- `post_install` - Executados no final da instalação (relatórios)

#### **Hooks de Desinstalação**

- `pre_uninstall` - Executados antes da remoção (confirmações)
- `post_uninstall` - Executados após remoção (limpeza)

### Tipos de Scripts Suportados

#### **1. Shell Hooks** (`type: shell`)

```yaml
- name: "update_system"
  type: "shell"
  description: "Update system packages"
  command: "sudo pacman -Sy"
  os: ["arch", "manjaro"]
  enabled: true
  timeout: 120
```

#### **2. Python Hooks** (`type: python`)

```yaml
- name: "check_dependencies"
  type: "python"
  description: "Verify dependencies"
  enabled: true
  code: |
    import shutil
    required = ['git', 'curl']
    for tool in required:
        if not shutil.which(tool):
            raise Exception(f"Missing: {tool}")
```

#### **3. File Operation Hooks** (`type: file`)

```yaml
- name: "fix_permissions"
  type: "file"
  description: "Fix config permissions"
  enabled: true
  operations:
    - type: "chmod"
      path: "~/.zshrc"
      mode: 0o644
    - type: "mkdir"
      path: "~/.config/backup"
      mode: 0o755
```

### Configurações Avançadas

- **Filtros por OS**: `os: ["arch", "ubuntu"]` - Execute apenas em distribuições específicas
- **Controle de Erro**: `continue_on_error: true/false` - Continue mesmo se houver erro
- **Timeout**: `timeout: 60` - Limite de tempo para execução
- **Enable/Disable**: `enabled: true/false` - Ativar/desativar hooks individualmente

### Exemplo de Uso

```bash
# Instalar com hooks (todos os hooks serão executados)
python install.py install --dry-run

# Saída mostra execução dos hooks:
🔄 Running pre-installation hooks
✅ Executed 2/2 pre_install hooks
🔄 Installing required packages
✅ Executed 2/2 post_packages hooks
🔄 Creating symlinks
✅ Executed 3/3 post_symlinks hooks
🔄 Running post-installation hooks
✅ Executed 2/2 post_install hooks
```

## 🔧 Desenvolvimento

### Status Atual

- ✅ **Sistema de symlinks** - Completo e funcional
- ✅ **Interface CLI** - 4 comandos implementados
- ✅ **Configuração YAML** - Sistema flexível
- ✅ **Logging colorido** - 5 níveis de log
- ✅ **Detecção de distro** - Arch e Ubuntu
- ✅ **Gerenciadores de pacotes** - 5 gerenciadores implementados
- ✅ **Sistema de backup** - Integrado aos symlinks
- ✅ **Sistema de hooks** - Completo com 3 tipos de hooks
- ⏳ **Relatórios** - Em desenvolvimento

### Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📝 Roadmap

### ✅ Concluído

- ✅ **Sistema de Symlinks** - Criação segura com backup e rollback
- ✅ **Gerenciadores de Pacotes** - pacman, apt, yay, flatpak, brew implementados
- ✅ **Interface CLI** - 4 comandos profissionais com typer
- ✅ **Configuração YAML** - Sistema flexível baseado em gerenciadores
- ✅ **Logging Avançado** - 5 níveis com rich integration
- ✅ **Detecção de Distribuição** - Arch, Ubuntu e derivados
- ✅ **Modo Dry-run** - Simulação completa antes de aplicar
- ✅ **Sistema de Hooks** - Pre/post install com filtros de OS/distro
- ✅ **Relatórios Avançados** - Sistema completo com estatísticas detalhadas e histórico
- ✅ **Verificação de Pacotes** - Check individual de pacotes instalados por gerenciador
- ✅ **Configurações Git e SSH** - Setup completo com ferramentas modernas

### 🚧 Em Desenvolvimento

### 🔮 Futuro

- [ ] **Suporte a Mais Distros** - Fedora, openSUSE, Debian
- [ ] **Interface Web** - Dashboard opcional para gerenciamento
- [ ] **Temas** - Personalização da interface
- [ ] **Templates** - Templates pré-configurados para diferentes setups
- [ ] **Sincronização** - Backup na nuvem para dotfiles

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🤝 Agradecimentos

- [Rich](https://github.com/Textualize/rich) - Interface terminal moderna
- [Typer](https://github.com/tiangolo/typer) - CLI framework
- [PyYAML](https://github.com/yaml/pyyaml) - Parser YAML
- Comunidade Linux - Inspiração e feedback

---

**Feito com ❤️ para a comunidade Linux** 🐧
