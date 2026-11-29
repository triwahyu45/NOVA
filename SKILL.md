---
name: NOVA
description: Cloud GPU/TPU compute offloading and Google Colab runtime orchestration via official colab-mcp, google-colab-cli (native Linux/macOS or Windows WSL2), and colaboratory.googleapis.com REST API. Use when offloading heavy ML training (YOLOv8, MuJoCo RL), Whisper large-v3, Wan 2.1, ComfyUI+FLUX, VoiceStudio/GPT-SoVITS, or remote Python/Jupyter jobs to free cloud GPUs.
---

# NOVA — Google Colab & Cloud GPU Offloading

Orchestrates free cloud CPU/GPU/TPU burst compute on **Google Colab** using official open-source tooling so local hardware never bottlenecks on heavy ML training, transcription, or diffusion workloads.

---

## 3 Access Channels & Routing Matrix

| Channel | Best For | Platform Support |
| :--- | :--- | :--- |
| **`colab-mcp`** (`uvx git+https://github.com/googlecolab/colab-mcp`) | Interactive browser-bridged Colab notebook sessions (create/run cells, install deps, inspect outputs) | Native **Windows, macOS, Linux** |
| **`google-colab-cli`** (`uv tool install google-colab-cli`) | Headless ephemeral GPU/TPU jobs (`colab run --gpu T4 train.py`), `colab exec`, `colab ssh`, `colab stop` | Native **Linux/macOS**; on Windows run via **WSL2** (`wsl -d Ubuntu-24.04 -- colab ...`) |
| **Colab REST API** (`https://colaboratory.googleapis.com/`) | Programmatic runtime provisioning (`runtimes.create/list/get/delete`, `runtimespecs.list`) | Any OS (OAuth scope `https://www.googleapis.com/auth/colaboratory`) |

---

## Cross-Skill GPU Offload Playbooks

- **`TITAN` (Robotics & Edge CV)**: Offload **YOLOv8** training and **MuJoCo RL** rollouts to Colab T4/L4/A100 GPUs via `colab run`, then pull `.pt` / `.onnx` weights back locally for NUC/edge deployment.
- **`STUDIO` & `STACK` (Media & OSS AI)**: Run **faster-whisper `large-v3`**, **Wan 2.1**, **ComfyUI + FLUX**, or **VoiceStudio / GPT-SoVITS** on Colab GPUs instead of paying for SaaS subscriptions.

---

## Non-Negotiable Quota & Safety Guardrails

1. **Zero Quota Leaks**: Always prefer `colab run` (auto-teardown on exit) or explicitly run `colab stop` immediately after downloading output artifacts.
2. **Zero Credential Leaks**: Never hardcode Google OAuth tokens or Drive credentials inside scripts or skills.
3. **Pull Artifacts Before Teardown**: Download weights, checkpoints, or rendered outputs locally and verify file sizes before terminating the runtime.
4. **Hard Cloud GPU Approval Gate (Zero Wasted Quota)**: **NEVER** execute `kaggle kernels push`, `colab run`, or launch any cloud GPU training job until (a) all scripts pass local compile, Pre-Flight Assertions, and local verification/proof-of-gain with 0 cloud quota spent, AND (b) the user **explicitly approves** the finalized plan and tells you to start training.

---

## Reference Sub-Module

- **[`references/colab-cli-and-api.md`](references/colab-cli-and-api.md)** — Full `google-colab-cli` command reference, Windows WSL2 wrapper syntax, `colab-mcp` setup, and REST API endpoints.

---

## Mandatory Self-Audit & Revise-Before-Delivery Gate

Before reporting any Colab/cloud GPU task done:
1. Verify the remote script exited cleanly (`returncode == 0`) and confirm downloaded artifacts exist locally with non-zero size / valid load test.
2. Confirm no idle GPU runtime is left running (`colab sessions` clean or `colab stop` executed) so free quota is preserved.
