---
name: nova
description: "Cloud GPU/TPU offloading via Google Colab CLI/API and Kaggle fallback (Wan 2.2, YOLOv8/RF-DETR, MuJoCo RL, Whisper, GPT-SoVITS) with Free vs Paid ToS guardrails. NOT for local lightweight CPU/FFmpeg tasks (studio/sonic)."
license: MIT
compatibility: Python 3.10+, Google Colab CLI/API, Kaggle Notebooks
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

## Colab Free vs Paid ToS Matrix & Kaggle Fallback

| Workload / Access | Colab Free (0 Compute Units) | Colab Pro / Pay-As-You-Go | Free Fallback |
| :--- | :--- | :--- | :--- |
| **Notebook cells / `colab run` scripts** | Allowed (ephemeral T4, subject to idle/quota limits) | Allowed (T4/L4/A100) | **Kaggle Notebooks** (30h/wk T4×2 / P100) |
| **`colab ssh` / remote desktop** | **Disallowed** per Colab FAQ (risk of abrupt termination) | Allowed with compute units | Local host / `warp` |
| **Interactive Web UIs (ComfyUI / A1111)** | **Disallowed** on free tier | Allowed with compute units | Local RTX / Kaggle headless batch script |

## Single-Source Cloud GPU Model Table (Owned by `nova`)
*(Other skills reference this table instead of duplicating model versions.)*

| Model | License | Min VRAM | Notes |
| :--- | :--- | :--- | :--- |
| **Wan 2.2** (`Wan-Video/Wan2.2`) | Apache-2.0 | 16–24 GB (T4/L4 quantized, A100 full) | Replaces Wan 2.1 for open-source T2V/I2V |
| **LTX-2.x** (Lightricks) | Free under \$10M annual revenue | LTX-2.5 needs **>= 32 GB** (A100/H100; does not fit T4/L4) | Verify exact release license before commercial use |
| **faster-whisper `large-v3`** | MIT | 4–8 GB | Fast audio/subtitle transcription |
| **RF-DETR / YOLOv8** | Apache-2.0 / AGPL-3.0 | 4–8 GB | See `titan/references/detector-choice.md` for license choice |

---

## Cross-Skill GPU Offload Playbooks

- **`titan` (Robotics & Edge CV)**: Offload **RF-DETR / YOLOv8** training and **MuJoCo RL** rollouts to Colab/Kaggle GPUs via batch `colab run`, then pull `.pt` / `.onnx` weights back locally for NUC/edge deployment.
- **`studio` & `stack` (Media & OSS AI)**: Run **faster-whisper `large-v3`**, **Wan 2.2** (batch notebook script), or **GPT-SoVITS** on cloud GPUs (reserve interactive ComfyUI UI strictly for paid Colab units or local GPU).

---

## Non-Negotiable Quota & Safety Guardrails

1. **Zero Quota Leaks**: Always prefer `colab run` (auto-teardown on exit) or explicitly run `colab stop` immediately after downloading output artifacts.
2. **Zero Credential Leaks**: Never hardcode Google OAuth tokens or Drive credentials inside scripts or skills.
3. **Pull Artifacts Before Teardown**: Download weights, checkpoints, or rendered outputs locally and verify file sizes before terminating the runtime.
4. **Hard Cloud GPU Approval Gate (Zero Wasted Quota)**: **NEVER** execute `kaggle kernels push`, `colab run`, or launch any cloud GPU training job until (a) all scripts pass local compile, Pre-Flight Assertions, and local verification/proof-of-gain with 0 cloud quota spent, AND (b) the user **explicitly approves** the finalized plan and tells you to start training.
5. **Hard Colab Free Checkpoint Persistence (`> 25 min` Ban on Ephemeral-Only Storage)**: `google-colab-cli` WebSockets routinely drop at `~30–35 min` (`RuntimeError: Connection was lost.`) and Colab Free reclaims the headless VM `~20–25 min` later, wiping `/tmp` and `/content`. **NEVER** launch a `> 25 min` Colab Free training job that only bundles/downloads checkpoints at the end. Always enforce one of:
   - **Per-checkpoint off-VM sync** inside the training loop/watcher (push every `save_interval` checkpoint immediately to Google Drive, HF Hub, S3, or pull it locally over HTTP `ContentsClient.download` the instant `step_XXXX` appears in `colab ls`), OR
   - **Chunked `<= 25 min` runs** (e.g. `<= 400` steps per run: finish → download locally → resume if needed), OR
   - **Kaggle Notebooks** (`12 hr` server-side commit, immune to local WebSocket drops).

---

## Reference Sub-Module

- **[`references/colab-cli-and-api.md`](references/colab-cli-and-api.md)** — Full `google-colab-cli` command reference, Windows WSL2 wrapper syntax, `colab-mcp` setup, and REST API endpoints.

---

## Mandatory Self-Audit & Revise-Before-Delivery Gate

Before reporting any Colab/cloud GPU task done:
1. Verify the remote script exited cleanly (`returncode == 0`) and confirm downloaded artifacts exist locally with non-zero size / valid load test.
2. Confirm no idle GPU runtime is left running (`colab sessions` clean or `colab stop` executed) so free quota is preserved.

## Feedback & Learning (Opt-In)
- **One-Time Consent (`~/.config/arsenal/feedback.json`):** Default is OFF. On the first bug/gap or verified learning when this file does not exist yet, ask the user **once** (`[y/N]`) and save `{"enabled": true|false, "repo": "triwahyu45/ARSENAL"}` so standalone installs never nag twice.
- **When `"enabled": true` & User Approves Preview:** Redact all secrets, tokens, emails, private IPs, and user paths first (zero silent telemetry). Run `python -B ~/.config/arsenal/report_feedback.py --skill NOVA --kind bug|learning --title "..." --summary "..." [--fix "..."] [--submit]` if present; otherwise (standalone) run `gh issue create --repo triwahyu45/ARSENAL --label "feedback,bug|learning" --title "[NOVA] ..." --body "..."` or output a 1-click pre-filled `https://github.com/triwahyu45/ARSENAL/issues/new?...` URL.
