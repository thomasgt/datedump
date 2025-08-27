# Installation Guide

## 🚀 Recommended: System-wide Installation with uv

This method installs `datedump` globally so you can run it from anywhere, with `uv` managing the environment automatically.

### Option 1: Using uv tool (Recommended)

```bash
# Install from local directory
git clone https://github.com/thomasgt/datedump.git
cd datedump
uv tool install -e .

# Or use the install script
./install.sh
```

After installation, you can run `datedump` from anywhere:
```bash
datedump /source/path /destination/path
```

### Option 2: Create a shell alias

Add this to your `~/.bashrc` or `~/.zshrc`:

```bash
# If you cloned to ~/Projects/datedump
alias datedump='uv run --project ~/Projects/github.com/thomasgt/datedump datedump'
```

Then reload your shell:
```bash
source ~/.bashrc  # or ~/.zshrc
```

### Option 3: Using uvx (no installation)

Run directly without installing:
```bash
# From GitHub (once published)
uvx --from git+https://github.com/thomasgt/datedump.git datedump /source /dest

# Or create an alias for uvx
alias datedump='uvx --from git+https://github.com/thomasgt/datedump.git datedump'
```

## 🛠️ Managing Your Installation

### Check if installed
```bash
uv tool list
```

### Upgrade to latest version
```bash
uv tool upgrade datedump
```

### Uninstall
```bash
uv tool uninstall datedump
```

## 🎯 Why use uv?

- **Isolated environment**: Each tool gets its own virtual environment
- **No conflicts**: Dependencies are isolated from your system Python
- **Easy updates**: Simple upgrade/uninstall commands
- **Fast**: uv is written in Rust and is extremely fast
- **Automatic**: Handles Python version and dependencies automatically

## 📝 Alternative Methods

### Traditional pip install (system-wide)

```bash
# Not recommended, but possible
pip install --user git+https://github.com/thomasgt/datedump.git
```

### Development mode

If you're modifying the code:
```bash
git clone https://github.com/thomasgt/datedump.git
cd datedump
uv venv
uv pip install -e .
source .venv/bin/activate  # Now you're in the development environment
```

## 🔧 Troubleshooting

### Command not found after installation

Make sure UV's bin directory is in your PATH:
```bash
export PATH="$HOME/.local/bin:$PATH"
```

Add this to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.)

### Permission denied

If you get permission errors, make sure the install script is executable:
```bash
chmod +x install.sh
```

### uv not found

Install uv first:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```