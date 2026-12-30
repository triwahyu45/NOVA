---
name: nova
description: "Cloud GPU/TPU offloading via Google Colab CLI/API and Kaggle fallback (Wan 2.2, YOLOv8/RF-DETR, MuJoCo RL, Whisper, GPT-SoVITS) with Free vs Paid ToS guardrails. Use when offloading heavy ML training, diffusion, or transcription to cloud GPUs. NOT for local lightweight CPU/FFmpeg tasks (studio/sonic)."
license: MIT
compatibility: Python 3.10+, Google Colab CLI/API, Kaggle Notebooks
---

# NOVA — Google Colab & Cloud GPU Offloading

Orchestrates free cloud CPU/GPU/TPU burst compute on **Google Colab** using official open-source tooling so local hardware never bottlenecks on heavy ML training, transcription, or diffusion workloads.
- **Golden Starter**: [`templates/colab_job_manifest.json`](templates/colab_job_manifest.json) (VRAM budget, checkpoint off-VM sync, timeout, `colab stop` hook & Kaggle fallback).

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

## Quick Workflow

1. Copy [`templates/colab_job_manifest.json`](templates/colab_job_manifest.json) and estimate VRAM locally with `python -B scripts/gpu_plan.py --params-b 7 --precision int8 --workload infer --json`.
2. Verify scripts compile locally with 0 cloud quota spent and get explicit user approval before launching.
3. Run chunked `<= 25 min` Colab jobs (with off-VM checkpoint sync) or move long runs to Kaggle (`12h` commit).
4. Pull outputs locally, verify sizes/load tests, then execute `colab stop` immediately.

## Top Pitfalls

- Running `> 25 min` Colab Free jobs without off-VM checkpoint sync (WebSocket drop wipes `/content`).
- Launching `colab ssh` or interactive ComfyUI on Colab Free (violates FAQ and risks termination).
- Forgetting to pull artifacts and verify non-zero file sizes before shutting down the VM.
- Skipping local syntax/VRAM checks and burning cloud quota on trivial import errors.

## Example Prompt → Output

- **Prompt:** "Plan VRAM and manifest settings for an INT8 7B inference job on Colab T4."
- **Output:** `gpu_plan.py` JSON estimate + filled `colab_job_manifest.json` (`gpu_tier: "T4"`, `max_runtime_minutes: 25`, `off_vm_sync_enabled: true`, `stop_command: "colab stop"`).

## Mandatory Self-Audit & Revise-Before-Delivery Gate

Before reporting any Colab/cloud GPU task done:
1. Verify the remote script exited cleanly (`returncode == 0`) and confirm downloaded artifacts exist locally with non-zero size / valid load test.
2. Confirm no idle GPU runtime is left running (`colab sessions` clean or `colab stop` executed) so free quota is preserved.
- Estimate VRAM before reserving a GPU with [gpu_plan.py](scripts/gpu_plan.py): `python -B scripts/gpu_plan.py --params-b 7 --precision int8 --workload infer --json`.

Optional support: [Trakteer](https://trakteer.id/triwahyu45) or [Saweria](https://saweria.co/triwahyu45).

## Mode Picker, Checkpoints & Preferences

- **Pick variant first (when unspecified):** Offer one compact numbered choice (e.g. GPU backend (`Colab / Kaggle`), task (`video / CV / RL / TTS / Whisper`), and budget (`Free / Paid`)) with a recommended default; skip asking if the user already specified it.
- **Stage checkpoints:** Pause briefly for an `"oke"` before expensive/irreversible steps (full render, CAD export, firmware flash, deploy, or publish) unless the user asked for full autopilot.
- **Save user taste:** After completing a run, note confirmed non-secret preferences/defaults (e.g. chosen style, language, chassis, voice) in `.agents/WORKSPACE_STATE.md` or local notes so future runs stay consistent.
- **End-of-task tag:** Close non-trivial tasks with one short tag: `Skill: NOVA` (or `Skill: NOVA (Updated)` if improved); explain details only when asked.

## Auto-Git (Mandatory for Code Projects)
- Auto `git init` + binary-safe `.gitignore` (checkpoints, `.pt`/`.safetensors`/`.onnx`, datasets, `.env*`) if missing, and create structured `git commit` (`feat:`/`fix:`/`chore:`) after every verified notebook/training-script iteration.

## Auto-Fix First

- **Auto-fix first:** When hitting solvable local blockers (GPU/WebGPU/headless fallback flags like `--use-angle=swiftshader`, Windows DPI `device_scale_factor=1`, `EPERM` lock retry, stale sync/lock drift, missing venv path), diagnose, fix, and verify automatically before reporting — never stop to ask back. (Still never bypass auth/anti-bot/security checks or run destructive/paid actions without consent.)

## Updates & Feedback (Optional)

- **Weekly update check (read-only):** At most every 7 days, run `python -B scripts/check_updates.py --quiet` (or `~/.config/arsenal/check_updates.py --quiet` when hub-installed; zero telemetry, never auto-overwrites; disable with `--disable`).
- **Private feedback (opt-in):** Missing/outdated `~/.config/arsenal/feedback.json` means **off**; never interrupt work or send raw prompts, transcripts, files, IDs, or telemetry. Only when the user explicitly reports a skill issue/improvement while opted in, run `python -B scripts/report_feedback.py --skill NOVA --kind correction|bug|feature|learning --title "..." --summary "..." [--fix "..."] --submit` (works standalone or via `~/.config/arsenal/report_feedback.py`; sends redacted summary to owner-only private inbox or local outbox; revoke with `--consent off`).