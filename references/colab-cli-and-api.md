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

---

## 4. Dead-Ends, Pitfalls & Verified Fixes (WSL2 & `google-colab-cli`)

- **`NoKeyringError` on headless WSL2** -> `[Linux WSL2 lacks a D-Bus SecretService daemon by default]` -> `[Install with keyrings.alt: uv tool install --with keyrings.alt google-colab-cli, export PYTHON_KEYRING_BACKEND=keyrings.alt.file.PlaintextKeyring, and set chmod 600 ~/.local/share/python_keyring/keyring_pass.cfg]`.
- **PowerShell `@' ... '@ | wsl -- bash` fails with `command not found` / `\r`** -> `[PowerShell pipes UTF-8 BOM + CRLF line endings]` -> `[Invoke WSL2 via Python subprocess.run(['wsl', '-d', '<distro>', '--', 'bash', '-s'], input=script.encode('utf-8')) with LF-only strings]`.
- **`colab upload` / `ContentsClient.upload` silently drops files or writes to `/`** -> `[google-colab-cli 0.8.0 sends "chunk": 1 without final "chunk": -1, and non-empty /api/contents/<path> paths on Colab resolve relative to Linux root / rather than /content/]` -> `[Upload via 4 MB base64 chunks to content/<filename> with "chunk": -1 on the final chunk; download files from /content/ using the content/<filename> prefix]`.
- **`colab exec` aborts after 30s of quiet training and exits 0 on remote Python tracebacks** -> `[Default --timeout is 30.0s and Jupyter exec prints exceptions without setting a non-zero local exit code]` -> `[Always pass --timeout 0 for long jobs, assert explicit stdout sentinel markers, never run glob.glob('/**/') (freezes kernel on /proc), and inspect live files/checkpoints via HTTP colab ls / ContentsClient.list_dir without interrupting a busy kernel]`.
- **Launching detached `nohup` training inside Colab via `google-colab-cli` and exiting `colab exec`** -> `[Jupyter kernel sits idle >20 min so Google Colab reclaims/kills the VM]` -> `[Run training in foreground inside colab exec --timeout 0 driven by a detached local WSL nohup daemon, plus S3 auto-save/resume every 100 steps]`.
- **Uploading raw 5+ GB F5-TTS checkpoints to HF S3 hits `ReadTimeoutError` (plus Python 3.13 `files("f5_tts")` returns `MultiplexedPath`)** -> `[Raw F5-TTS checkpoints include ~4 GB of AdamW optimizer states, and PEP 420 namespace packages lack __init__.py]` -> `[Use Path(f5_tts.api.__file__).parent, pass --pretrain to prepare_csv_wavs.py, prune checkpoints on CPU to {"ema_model_state_dict": fp16} (~643 MB), and set botocore Config(read_timeout=300)]`.
- **Colab Free `colab exec --timeout 0` drops WebSocket at `~30–35 min` (`RuntimeError: Connection was lost.`) and reclaims VM `~20–25 min` later, wiping `/tmp` checkpoints** -> `[Colab Free kills headless VMs ~20–25 min after the Jupyter WebSocket disconnects; waiting until the final step to zip/download loses every saved step_XXXX]` -> `[Never rely on end-of-run bundling on Colab Free: cap runs to <= 25 min, OR sync every save_interval checkpoint off-VM (Drive/S3/HF), OR immediately download each saved step_XXXX/lora_weights.safetensors via HTTP ContentsClient.download as soon as colab ls shows it before the ~20 min reclaim window expires]`.

---

## 5. Kaggle CLI (`uvx`) — 12-Hour Server-Side GPU Training (Zero Idle Timeout)

When Colab Free's 20-minute idle/headless WebSocket timeout blocks long training, push a private **Kaggle** GPU kernel (`30 hrs/week` free quota, `12 hrs/run` server-side commit that survives closing browser/laptop):

```powershell
# Note: uvx requires --with six because kaggle CLI's UploadFile imports six without declaring it
$env:KAGGLE_API_TOKEN = "<token>"
uvx --with six --from kaggle kaggle kernels push -p <stage_dir> --accelerator NvidiaTeslaT4
uvx --with six --from kaggle kaggle kernels status <username>/<kernel-slug>
```

- **Important Rules:**
  - Set `CUDA_VISIBLE_DEVICES=0` for single-GPU scripts on Kaggle's `T4 x2` (`NvidiaTeslaT4`) to prevent multi-GPU DDP hangs.
  - Store cloned repos, HuggingFace models, datasets, and intermediate checkpoints in `/tmp/` (not `/kaggle/working/`, which has a 20 GB output limit) and stream checkpoints/logs to external S3 (`aina-voice-studio`).
  - Always clean up any temporary staged `.py` file containing injected env secrets immediately after `kaggle kernels push`.
  - `NvidiaTeslaP100` is retired on Kaggle (silently maps back to `NvidiaTeslaT4`); if `T4 x2` stays congested after clearing stale queued versions, fall back to WSL2 `google-colab-cli` (`--gpu T4`).
  - Prefer `kagglesdk` (`get_accelerator_quota_statistics`) for quota/status checks and **headless Playwright** (`$env:AGY_PLAYWRIGHT_PROFILE`) rather than the built-in browser subagent when inspecting or cancelling Kaggle Web UI Active Events.
