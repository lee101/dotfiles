# ~/.bash_profile - Dotfiles login shell config
# Sources the main ~/.bashrc (which pulls in lib/common_shell + cross platform aliases)
# Safe for Git Bash, WSL, Linux, macOS. Old machine-specific entries retained for backward compat.

# Always source the interactive bashrc (our real config lives there)
if [ -f "$HOME/.bashrc" ]; then
    . "$HOME/.bashrc"
fi

# --- Legacy / machine-specific entries below (may be inactive on new setups) ---

#source $HOME/.bashrc

#[[ -s "$HOME/.rvm/scripts/rvm" ]] && source "$HOME/.rvm/scripts/rvm" # Load RVM into a shell session *as a function*

##
##

# MacPorts Installer addition on 2014-08-20_at_10:38:55: adding an appropriate PATH variable for use with MacPorts.
export PATH="/opt/local/bin:/opt/local/sbin:$PATH"
# Finished adapting your PATH environment variable for use with MacPorts.

# added by Anaconda 2.0.1 installer
#export PATH="/Users/lee/anaconda/bin:$PATH"

export PATH="$HOME/.poetry/bin:$PATH"

# The next line enables shell command completion for gcloud.
#if [ -f '/Users/leepenkman/Downloads/google-cloud-sdk2/completion.bash.inc' ]; then . '/Users/leepenkman/Downloads/google-cloud-sdk2/completion.bash.inc'; fi

if [ -e /home/lee/.nix-profile/etc/profile.d/nix.sh ]; then . /home/lee/.nix-profile/etc/profile.d/nix.sh; fi # added by Nix installer

# The above .bashrc source was moved to top of file for reliability on Windows Git Bash / WSL



# !! Contents within this block are managed by 'conda init' !!
#if [ -f '/d/condar/Scripts/conda.exe' ]; then
#    eval "$('/d/condar/Scripts/conda.exe' 'shell.bash' 'hook')"
#fi

export MODULAR_HOME="/home/lee/.modular"
export PATH="/home/lee/.modular/pkg/packages.modular.com_mojo/bin:$PATH"


export PATH="$PATH:/home/lee/.modular/bin"

# ZVM
export ZVM_INSTALL="$HOME/.zvm/self"
export PATH="$HOME/.zvm/bin:$PATH"
export PATH="$ZVM_INSTALL:$PATH"

# Source local environment if it exists
if [ -f "$HOME/.local/bin/env" ]; then
    . "$HOME/.local/bin/env"
fi
if [ -f "$HOME/.cargo/env" ]; then
    . "$HOME/.cargo/env"
fi

# bun
export BUN_INSTALL="$HOME/.bun"
export PATH="$BUN_INSTALL/bin:$PATH"

export BASH_ENV=$HOME/.bash_env


# Added by Antigravity CLI installer
export PATH="/home/administrator/.local/bin:$PATH"
export PATH="/Users/nicole/.local/bin:$PATH"
