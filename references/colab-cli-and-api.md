# Google Colab CLI, WSL2 Bridge, MCP & REST API Reference

> Sub-module for `NOVA` covering `googlecolab/google-colab-cli`, `googlecolab/colab-mcp`, and `colaboratory.googleapis.com`.

---

## 1. `colab-mcp` Setup (Antigravity / Claude Code / Codex)

Official browser-bridged MCP server (`googlecolab/colab-mcp`):

```json
{
  "mcpServers": {
    "colab-mcp": {
      "command": "uvx",
      "args": ["git+https://github.com/googlecolab/colab-mcp"]
    }
  }
}
```

---

## 2. `google-colab-cli` (Headless GPU/TPU Runner)

**Note:** `google-colab-cli` supports Linux and macOS natively. On Windows, install and invoke it inside **WSL2** (`Ubuntu-24.04`):

```powershell
# One-time setup in WSL2:
wsl -d Ubuntu-24.04 -- bash -lc "uv tool install google-colab-cli"

# Run commands from Windows PowerShell via WSL2:
wsl -d Ubuntu-24.04 -- bash -lc "colab sessions"
```

### Core Commands
| Command | Purpose |
| :--- | :--- |
| `colab new [-s NAME] [--gpu T4\|L4\|A100] [--tpu v5e1\|v6e1] [--high-mem]` | Provision a new CPU, GPU, or TPU runtime |
| `colab run [--gpu GPU] [--tpu TPU] [--high-mem] [--keep] SCRIPT [ARGS...]` | Ephemeral runner: allocate VM, run script, pull outputs, auto-teardown |
| `colab exec [-s NAME] [-f FILE]` | Execute Python from stdin, `.py`, or `.ipynb` on an active session |
| `colab ssh [-s NAME] [-- CMD ...]` | Interactive SSH shell or one-shot remote command over WebSocket |
| `colab ls / status / sessions` | List remote files, hardware state, or active sessions |
| `colab stop [-s NAME]` | Terminate runtime and release GPU/TPU quota |

---

## 3. Colab REST API (`colaboratory.googleapis.com`)

- **Base URL**: `https://colaboratory.googleapis.com/`
- **OAuth Scope**: `https://www.googleapis.com/auth/colaboratory`
- **Key Endpoints**: `runtimespecs.list`, `runtimes.create`, `runtimes.list`, `runtimes.get`, `runtimes.delete`
