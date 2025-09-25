#!/bin/bash
# Git Setup Script
# Automated Git configuration and SSH key setup

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if git is installed
check_git() {
    if ! command -v git &> /dev/null; then
        log_error "Git is not installed. Please install git first."
        exit 1
    fi
    log_success "Git is installed"
}

# Configure Git user
configure_git_user() {
    log_info "Configuring Git user..."
    
    # Check if already configured
    existing_name=$(git config --global user.name 2>/dev/null || echo "")
    existing_email=$(git config --global user.email 2>/dev/null || echo "")
    
    if [[ -n "$existing_name" && -n "$existing_email" ]]; then
        log_success "Git user already configured:"
        log_info "  Name: $existing_name"
        log_info "  Email: $existing_email"
        return
    fi
    
    # Interactive configuration
    echo
    read -p "Enter your full name: " git_name
    read -p "Enter your email address: " git_email
    
    if [[ -n "$git_name" && -n "$git_email" ]]; then
        git config --global user.name "$git_name"
        git config --global user.email "$git_email"
        log_success "Git user configured successfully"
    else
        log_warning "Skipping Git user configuration"
    fi
}

# Setup SSH key
setup_ssh_key() {
    log_info "Setting up SSH key..."
    
    SSH_DIR="$HOME/.ssh"
    mkdir -p "$SSH_DIR"
    chmod 700 "$SSH_DIR"
    
    # Check for existing keys
    if ls "$SSH_DIR"/id_* &> /dev/null; then
        log_success "SSH keys already exist:"
        ls -la "$SSH_DIR"/id_*
        return
    fi
    
    # Get email for key
    git_email=$(git config --global user.email 2>/dev/null || echo "")
    if [[ -z "$git_email" ]]; then
        read -p "Enter email for SSH key: " git_email
    fi
    
    if [[ -n "$git_email" ]]; then
        # Generate ED25519 key
        ssh-keygen -t ed25519 -C "$git_email" -f "$SSH_DIR/id_ed25519" -N ""
        
        # Set permissions
        chmod 600 "$SSH_DIR/id_ed25519"
        chmod 644 "$SSH_DIR/id_ed25519.pub"
        
        log_success "SSH key generated: $SSH_DIR/id_ed25519"
        
        # Add to SSH agent
        if command -v ssh-agent &> /dev/null; then
            eval "$(ssh-agent -s)"
            ssh-add "$SSH_DIR/id_ed25519"
            log_success "SSH key added to agent"
        fi
        
        # Show public key
        echo
        log_info "Your SSH public key (copy this to GitHub/GitLab):"
        echo "----------------------------------------"
        cat "$SSH_DIR/id_ed25519.pub"
        echo "----------------------------------------"
        
        # Copy to clipboard if possible
        if command -v xclip &> /dev/null; then
            cat "$SSH_DIR/id_ed25519.pub" | xclip -selection clipboard
            log_success "Public key copied to clipboard"
        elif command -v pbcopy &> /dev/null; then
            cat "$SSH_DIR/id_ed25519.pub" | pbcopy
            log_success "Public key copied to clipboard"
        fi
    else
        log_warning "Skipping SSH key generation"
    fi
}

# Test GitHub connection
test_github() {
    log_info "Testing GitHub SSH connection..."
    
    if ssh -o ConnectTimeout=10 -o BatchMode=yes -T git@github.com 2>&1 | grep -q "successfully authenticated"; then
        log_success "GitHub SSH connection successful"
    else
        log_warning "GitHub SSH connection failed or not set up yet"
        log_info "Make sure to add your SSH key to GitHub:"
        log_info "  https://github.com/settings/ssh/new"
    fi
}

# Set up Git aliases
setup_git_aliases() {
    log_info "Setting up useful Git aliases..."
    
    # Only set if not already configured
    if ! git config --global alias.st &> /dev/null; then
        git config --global alias.st "status -sb"
        git config --global alias.lg "log --oneline --graph --decorate --all"
        git config --global alias.co "checkout"
        git config --global alias.br "branch"
        git config --global alias.ci "commit"
        git config --global alias.cm "commit -m"
        
        log_success "Git aliases configured"
    else
        log_info "Git aliases already configured"
    fi
}

# Main execution
main() {
    echo
    log_info "=== Git Setup Script ==="
    echo
    
    check_git
    configure_git_user
    setup_ssh_key
    setup_git_aliases
    test_github
    
    echo
    log_success "Git setup completed!"
    log_info "Next steps:"
    log_info "  1. Add your SSH key to GitHub: https://github.com/settings/ssh/new"
    log_info "  2. Test connection: ssh -T git@github.com"
    log_info "  3. Clone repos using SSH: git clone git@github.com:user/repo.git"
    echo
}

# Run main function
main "$@"