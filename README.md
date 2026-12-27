# Dotfiles Collection

A comprehensive collection of dotfiles for Linux, macOS, and Windows development environments. This repository provides shell configurations, editor settings, and development tools with cross-platform compatibility.

## 📁 Structure

```
dotfiles/
├── windows/           # Windows PowerShell profiles with bash feature parity
├── nvim/             # Neovim configuration
├── lua/              # Lua configurations
├── scripts/          # Utility scripts
├── tools/            # Development tools
├── bashrc            # Bash configuration
├── zshrc             # Zsh configuration
├── gitconfig         # Git configuration
├── vimrc             # Vim configuration
└── ...               # Other dotfiles
```

## 🪟 Windows PowerShell Setup

### Quick Start (Windows)
1. **Download**: `git clone https://github.com/lee101/dotfiles.git`
2. **Navigate**: `cd dotfiles/windows`
3. **Install**: Double-click `setup.bat` or run `.\setup.ps1`

### Available Profiles
- **Full Profile**: Complete bash feature parity with all aliases and functions
- **Simple Profile**: Common development tools and aliases
- **Minimal Profile**: Just the essentials for basic usage

### Command Line Installation
```powershell
# Install full profile (recommended)
.\setup.ps1

# Install specific profile
.\setup.ps1 -ProfileType simple
.\setup.ps1 -ProfileType minimal

# Show available profiles
.\setup.ps1 -Info
```

## 🐧 Linux/macOS Setup

### Quick Start (Unix-like systems)
1. **Clone**: `git clone https://github.com/lee101/dotfiles.git ~/.dotfiles`
2. **Navigate**: `cd ~/.dotfiles`
3. **Bootstrap packages/tools**: `./setup-linux.sh`
4. **Install**: `python linkdotfiles.py`
5. **Force overwrite**: `python linkdotfiles.py -f`

### Neural microphone for OBS (Linux)

Install the DeepFilterNet voice-enhancement microphone and automatic OBS
launcher with:

```bash
./audio/neural-voice-enhance/install.sh
```

See [audio/neural-voice-enhance/README.md](audio/neural-voice-enhance/README.md)
for microphone selection, tuning, verification, and uninstall instructions.

### Manual Setup
```bash
# Link individual files
ln -sf ~/.dotfiles/bashrc ~/.bashrc
ln -sf ~/.dotfiles/zshrc ~/.zshrc
ln -sf ~/.dotfiles/gitconfig ~/.gitconfig
ln -sf ~/.dotfiles/vimrc ~/.vimrc

# Source the configuration
source ~/.bashrc  # or source ~/.zshrc
```

## 🚀 Key Features

### Git Aliases (All Platforms)
```bash
gst          # git status
gco <branch> # git checkout
gcm <msg>    # git commit -m
gph          # git push (with tags)
gpl          # git pull
gaa          # git add -A
gcmep <msg>  # git add -A, commit, and push
```

### Docker Management
```bash
dps          # docker ps
dim          # docker images
dklall       # stop and remove all containers
drmiunused   # remove unused images
```

### Development Tools
```bash
usage        # show directory sizes
extract      # smart archive extraction
compress     # create archives
findn        # find files by name
webserver    # start simple HTTP server
```

### blc — broken link checker

Crawls a site and reports broken links (404s, timeouts, SSL/connection errors)
as markdown. Pure Python, stdlib-only fallback, so it runs anywhere.

**Install**: nothing to do — `tools/` is on `PATH`. For faster crawls (uses
`requests` + `beautifulsoup4` instead of the stdlib fallback):

```bash
uv pip install requests beautifulsoup4     # picked up from tools/.venv or netwrck/.venv
```

**Use**:

```bash
blc https://homesyai.com                          # crawl from the homepage, depth 2
blc app.nz --sitemap                              # seed from /sitemap.xml (see below)
blc https://app.nz --sitemap=https://app.nz/sitemap-app.xml
blc https://example.com --external                # also check outbound links
blc https://example.com --depth=3 --max-pages=500 --workers=20
blc https://example.com -o blclogs/report.md      # write markdown to a file
blc https://example.com --json                    # raw JSON instead
```

**`--sitemap` is what you want for our SPAs.** app.nz and homesyai.com render
links client-side, so the served HTML contains almost nothing to follow — a
plain crawl sees ~3–8 pages. `--sitemap` seeds the queue from `sitemap.xml`
(following a `<sitemapindex>` one level) and checks every real route plus the
assets each page references. Bare `--sitemap` uses `<site>/sitemap.xml`; pass a
URL to point at a specific one.

Reports go in each repo's `blclogs/` (gitignored). Useful side effect: if
`--sitemap` reports `sitemap parse failed`, the site is serving HTML for
`/sitemap.xml` — which means search engines can't read it either.

Options: `--depth` (2), `--max-pages` (200), `--workers` (10), `--timeout` (10),
`--external`, `--json`, `--output/-o`.

### Navigation & Utilities
```bash
u            # cd ..
c            # cd ~/code
o            # open current directory
refresh      # reload shell configuration
```

### Muse Agent Shortcuts

The shared shell config exposes reload-safe functions around `muse`:

```bash
mu "implement this"       # existing yolo behavior, interactive
mu-safe "inspect this"     # approvals and sandboxing enabled
mu-medium "..."            # medium reasoning
muh "..."                  # high reasoning
mux "..."                  # xhigh reasoning
mum "..."                  # maximum reasoning (ultra)
mue "..."                  # one-shot/headless execution
mup prompt.md              # headless execution from a prompt file
muw "..."                  # yolo session in a new Git worktree
mur                        # review the current git diff
mut                        # run tests and fix focused failures
muplan "..."               # read-only implementation planning
muhelp                     # show the shortcut list
```

Use `MUSE_COMMAND=/path/to/muse` if the CLI is not named `muse` or is not on
`PATH`. The `--yolo` wrappers intentionally retain Muse's approval/sandbox
behavior from the original `mu` alias; use `mu-safe` for an approval-gated run.

## 📋 What's Included

### Core Configurations
- **Bash**: Comprehensive bash configuration with aliases and functions
- **Zsh**: Oh-My-Zsh compatible configuration
- **PowerShell**: Windows profiles with bash feature parity
- **Git**: Global git configuration and aliases
- **Vim/Neovim**: Editor configuration with plugins

### Development Tools
- **Docker**: Complete container management aliases
- **Python**: pip/uv integration with shortcuts
- **Node.js**: npm/yarn/pnpm aliases and utilities
- **Kubernetes**: kubectl shortcuts and utilities
- **Terraform**: Common terraform aliases

### Platform-Specific Features
- **Windows**: WSL integration, clipboard utilities, Windows-specific paths
- **macOS**: Homebrew integration, macOS-specific utilities
- **Linux**: Package manager integration, desktop environment utilities

## 🔧 Customization

### Adding Your Own Aliases
```bash
# Add to your ~/.bashrc or ~/.zshrc
alias myalias='echo "Hello World"'

# Or use the built-in function
ali myalias='echo "Hello World"'
```

### PowerShell Customization
```powershell
# Add to your profile
function MyFunction { Write-Host "Custom function" }

# Or use the built-in function
ali myalias=Write-Host "Custom function"
```

## 🛠️ Installation Options

### Option 1: Full Installation
Installs all dotfiles and configurations:
```bash
git clone https://github.com/lee101/dotfiles.git ~/.dotfiles
cd ~/.dotfiles
python linkdotfiles.py -f
```

### Option 2: Selective Installation
Choose specific configurations:
```bash
# Just git configuration
ln -sf ~/.dotfiles/gitconfig ~/.gitconfig

# Just shell configuration
ln -sf ~/.dotfiles/bashrc ~/.bashrc

# Just vim configuration
ln -sf ~/.dotfiles/vimrc ~/.vimrc
```

### Option 3: Windows PowerShell Only
```powershell
git clone https://github.com/lee101/dotfiles.git
cd dotfiles/windows
.\setup.ps1
```

## 📚 Documentation

- **Windows PowerShell**: See `windows/README.md` for detailed PowerShell documentation
- **Neovim**: See `nvim/` directory for editor configuration
- **Scripts**: See `scripts/` directory for utility scripts

## 🔍 Troubleshooting

### PowerShell Execution Policy
```powershell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Missing Dependencies
```bash
# Check what tools are available
check-tools

# Install missing tools via package manager
# Ubuntu/Debian: apt install git vim curl
# macOS: brew install git vim curl
# Windows: choco install git vim curl
```

### Profile Not Loading
```bash
# Bash/Zsh
source ~/.bashrc
# or
source ~/.zshrc

# PowerShell
. $PROFILE
```

## Autonomous Infinity sessions on macOS

From a trusted project, run `nxhni "task"` to launch Codex Infinity or
`cibni "task"` to launch the same agent through the Blood CLI. Both shortcuts
use GPT-6.3 Astra at xhigh, automatic steps and ideas, and `--yolo`, which disables
sandboxing and approvals. The agent can access files outside the current project.
Use the ordinary CLI for a sandboxed session. Both shortcuts require Python 3.11+
and the local Infinity release. The Blood shortcut also requires `~/.local/bin/cib`.
Building Infinity from source uses the checkout’s Bazel V8 build. Install
Bazelisk first. On Apple Silicon the cached 152.2.0 bindings report zero
inline typed-array bytes, which disagrees with the native archive.
The release helper rejects that combination before building the CLI.

The shortcuts set `CODEX_INFINITY_LOCAL_NEXT=1` to rotate local continuation
prompts without a separate generation request. Set it to `0` to use generated
leads. Tool responses default to 1,600 tokens. Use focused reads and expand
truncated results as needed, or override the limit with
`-c tool_output_token_limit=4000`. Heartbeats include cumulative cached and
uncached input and output counts when the session reports them. The
`turn_tokens` field gives the change since the turn began when a baseline exists.

Run `cibni --monitor-status` for the latest session or `cibni --monitor-watch`
for a one-minute refresh. Substitute `nxhni` for the direct launcher. Each watch
stays attached to the log selected at startup. Monitor files in
`~/.local/state/codex-infinity/runs/` contain timestamps, model checks, session
identifiers, tool counts and alerts. Normal Codex rollouts are separate.
Alerts are advisory. Inspect the terminal before interrupting a long test or
build. The launcher does not restart the agent after manual exit or a safety stop.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test on your target platform(s)
5. Submit a pull request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Inspired by the Unix philosophy of small, composable tools
- Built for developers who work across multiple platforms
- Designed for both beginners and power users

---

**Note**: These dotfiles are actively maintained and used across Windows, macOS, and Linux development environments. Feel free to customize them to match your workflow!

extra tools
 # Headless mode (default, no window)
  jscheck https://example.com

  # With visible window (if needed for debugging)
  jscheck --show-window https://example.com
