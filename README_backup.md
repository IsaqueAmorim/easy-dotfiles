# 🚀## ✨ Features

- 🔗 **Sistema de Symlinks** - Criação segura de links simbólicos com backup automático
- 🔒 **Backup Automático** - Backup inteligente antes de qualquer alteração com restore
- 🎯 **Supo### Comando info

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
```buição** - Arch Linux, Ubuntu e derivados
- ⚡ **Interface Moderna** - Terminal colorido com rich e typer
- 🔍 **Detecção Inteligente** - Identificação automática da distribuição Linux
- 📊 **Logging Avançado** - Logs coloridos com 5 níveis (DEBUG, INFO, SUCCESS, WARNING, ERROR)
- 🛡️ **Modo Dry-run** - Simule instalações sem aplicar mudanças
- 🔄 **Rollback Automático** - Desfaça alterações em caso de erro
- 📁 **Estrutura Flexível** - Configuração YAML baseada em gerenciadores de pacotes
- ✅ **Verificação de Status** - Check completo de symlinks e configurações Setup

**Sistema automatizado de gerenciamento de dotfiles para Linux** com interface moderna, detecção inteligente de distribuição e sistema robusto de symlinks.

## Features

- 🚀 **Automated Installation** - Clone and setup dotfiles with one command
- 🔒 **Safe Backup System** - Automatic backup before any changes
- 🎯 **Multi-Distribution Support** - Arch Linux and Ubuntu (+ derivatives)
- ⚡ **Modern Interface** - Colorful terminal output with rich
- 🔍 **Smart Detection** - Automatic Linux distribution detection
- � **Colorful Logging** - Beautiful logs with timestamps and icons
- �🛡️ **Dry-run Mode** - Simulate installation without applying changes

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
│   └── mappings.yaml       # 🔗 Mapeamentos de arquivos
└── utils/                  # 🔧 Utilitários do sistema
    ├── logger.py           # 📊 Sistema de logging
    ├── distro.py           # 🐧 Detecção de distribuição
    ├── config.py           # ⚙️ Gerenciamento de configuração
    └── symlinks.py         # 🔗 Sistema de symlinks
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

```

### Comandos Disponíveis

#### `info` - Informações do Sistema

```bash
python install.py info [--verbose/-v]
```

- Detecta distribuição Linux
- Lista dotfiles disponíveis em `.config/`
- Mostra aplicações suportadas
- Exibe pacotes configurados por gerenciador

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

1. 📦 Instala pacotes necessários (futuro)
2. 🔒 Cria backups de arquivos existentes
3. 🔗 Cria symlinks para dotfiles

#### `status` - Verificação de Status

```bash
python install.py status [--verbose/-v]
```

- ✅ Verifica symlinks válidos
- ⚠️ Detecta symlinks quebrados
- ❌ Lista symlinks faltando
- 📊 Mostra summary completo

#### `uninstall` - Remoção de Dotfiles

```bash
python install.py uninstall [opções]
```

**Opções:**

- `--dry-run/-d` - Simular sem aplicar mudanças
- `--verbose/-v` - Output detalhado
- `--restore-backup` - Restaurar arquivos do backup (padrão: true)

## ⚙️ Configuração

### 📦 Pacotes (configs/packages.yaml)

```yaml
# Pacotes base do sistema
base:
  pacman: [git, curl, wget, vim]
  apt: [git, curl, wget, vim]

# Pacotes por aplicação
nvim:
  pacman: [neovim, nodejs, npm]
  apt: [neovim, nodejs, npm]

zsh:
  pacman: [zsh, zsh-completions]
  apt: [zsh]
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
```

## 🔗 Sistema de Symlinks

### Funcionalidades

- **🔒 Backup Automático** - Arquivos existentes são salvos em `~/.dotfiles-backup`
- **✅ Verificação de Integridade** - Confirma se symlinks foram criados corretamente
- **� Rollback** - Desfaz alterações em caso de erro
- **⚠️ Detecção de Conflitos** - Identifica arquivos/diretórios existentes
- **📁 Suporte Completo** - Funciona com arquivos e diretórios
- **🛡️ Modo Seguro** - Dry-run para testar antes de aplicar

### Exemplo de Uso

```bash
# 1. Testar primeiro (recomendado)
python install.py install --dry-run

# 2. Verificar o que será feito
python install.py status

# 3. Aplicar as mudanças
python install.py install

# 4. Verificar resultado
python install.py status
```

## 📊 Exemplo de Output

### Comando info

```
� Welcome to the dotfiles system!

✨ Automated installation
🔒 Automatic backup
🎯 Support for Arch & Ubuntu
⚡ Modern and fast interface

System: Arch Linux (rolling)
Status: Supported ✓

📁 Available configurations: nvim, zsh
📦 Supported applications: nvim, zsh, tmux, git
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

## � Sistema de Gerenciadores de Pacotes

### Gerenciadores Suportados
- **`pacman`** - Arch Linux (+ Manjaro, EndeavourOS)
- **`apt`** - Ubuntu/Debian (+ Pop!_OS, Mint)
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

### Configuração de Pacotes
```yaml
# Exemplo de configuração no packages.yaml
base:
  pacman: [git, curl, wget, vim, base-devel]
  apt: [git, curl, wget, vim, build-essential]

nvim:
  pacman: [neovim, nodejs, npm, python-pip]
  apt: [neovim, nodejs, npm, python3-pip]
  yay: [neovim-nightly-bin]  # Pacotes do AUR
  flatpak: [io.neovim.nvim]  # Versão Flatpak opcional

zsh:
  pacman: [zsh, zsh-completions, zsh-syntax-highlighting]
  apt: [zsh, zsh-autosuggestions, zsh-syntax-highlighting]
  yay: [oh-my-zsh-git, powerlevel10k]
```

### Processo de Instalação
1. **Detecção** - Identifica gerenciadores disponíveis
2. **Base** - Instala pacotes essenciais do sistema
3. **Aplicações** - Instala pacotes específicos de cada app
4. **Fallback** - Pula gerenciadores não disponíveis
5. **Relatório** - Mostra summary da instalação

### Exemplo de Output
```bash
# Detecção automática
Available package managers: pacman, yay, flatpak
Primary package manager: pacman

# Instalação de pacotes
Installing base system packages...
✓ Installed 5 base packages with pacman

Installing packages for nvim...
Using pacman to install: neovim, nodejs, npm, python-pip
Using yay to install: neovim-nightly-bin
✓ Installed 5 packages with pacman
✓ Installed 1 packages with yay

Installing packages for zsh...  
Using pacman to install: zsh, zsh-completions
Using yay to install: oh-my-zsh-git, powerlevel10k
✓ Installed 2 packages with pacman
✓ Installed 2 packages with yay

✅ All application packages installed successfully!
```

## �🔧 Desenvolvimento

### Status Atual

- ✅ **Sistema de symlinks** - Completo e funcional
- ✅ **Interface CLI** - 4 comandos implementados  
- ✅ **Configuração YAML** - Sistema flexível
- ✅ **Logging colorido** - 5 níveis de log
- ✅ **Detecção de distro** - Arch e Ubuntu
- ✅ **Gerenciadores de pacotes** - 5 gerenciadores implementados
- ✅ **Sistema de backup** - Integrado aos symlinks
- ⏳ **Sistema de hooks** - Planejado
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

### 🚧 Em Desenvolvimento
- [ ] **Sistema de Hooks** - Scripts personalizados antes/depois da instalação
- [ ] **Relatórios Avançados** - Summary detalhado com estatísticas
- [ ] **Verificação de Pacotes** - Check individual de pacotes instalados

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

# Test installation in dry-run mode

python install.py install --dry-run --verbose

# Check status

python install.py status

```

## How It Works

### Current Workflow

1. **Detection Phase:** Automatically detects your Linux distribution
2. **Discovery Phase:** Scans `.config/` directory for available dotfiles
3. **Planning Phase:** Shows what will be installed (in dry-run mode)
4. **Installation Phase (Future):**
   - Install required packages via distribution package manager
   - Create backups of existing dotfiles
   - Create symlinks from `.config/` to system locations

### Supported Apps (Planned)

- **nvim** → `~/.config/nvim/`
- **zsh** → `~/.zshrc`, `~/.zshenv`
- **tmux** → `~/.tmux.conf`
- **git** → `~/.gitconfig`
- And more based on your `.config/` contents

## Contributing

This project is in active development. Feel free to contribute!

### Next Steps

1. CLI interface with typer
2. YAML configuration system
3. Backup functionality
4. Repository cloning
5. Symlink management
```
