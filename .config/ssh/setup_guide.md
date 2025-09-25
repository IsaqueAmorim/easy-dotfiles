# SSH Key Generation and Setup Guide

# This file contains commands and examples for SSH key management

# Generate ED25519 keys (recommended)

ssh-keygen -t ed25519 -C "your.email@example.com" -f ~/.ssh/id_ed25519_github
ssh-keygen -t ed25519 -C "work.email@company.com" -f ~/.ssh/id_ed25519_work
ssh-keygen -t ed25519 -C "personal@example.com" -f ~/.ssh/id_ed25519_personal

# Generate RSA keys (fallback for older systems)

ssh-keygen -t rsa -b 4096 -C "your.email@example.com" -f ~/.ssh/id_rsa_backup

# Add keys to SSH agent

ssh-add ~/.ssh/id_ed25519_github
ssh-add ~/.ssh/id_ed25519_work
ssh-add ~/.ssh/id_ed25519_personal

# List loaded keys

ssh-add -l

# Copy public key to clipboard (Linux)

xclip -sel clip < ~/.ssh/id_ed25519_github.pub

# Copy public key to clipboard (macOS)

pbcopy < ~/.ssh/id_ed25519_github.pub

# Test SSH connection

ssh -T git@github.com
ssh -T git@gitlab.com

# Test specific key

ssh -i ~/.ssh/id_ed25519_github -T git@github.com

# Debug SSH connection

ssh -vT git@github.com

# Set correct permissions

chmod 700 ~/.ssh
chmod 600 ~/.ssh/config
chmod 600 ~/.ssh/id*\*
chmod 644 ~/.ssh/id*\*.pub
chmod 600 ~/.ssh/known_hosts

# Backup your keys securely

tar -czf ssh*backup*$(date +%Y%m%d).tar.gz ~/.ssh/

# Store this backup in a secure location (encrypted drive, password manager, etc.)

# Example workflow for multiple GitHub accounts:

# 1. Generate separate keys for each account

# 2. Add both to SSH agent

# 3. Configure ~/.ssh/config with Host aliases

# 4. Clone repos using the appropriate host:

# git clone git@github.com:personal/repo.git # Uses default key

# git clone git@github-work:company/repo.git # Uses work key
