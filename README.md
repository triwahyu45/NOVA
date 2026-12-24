# NOVA — Google Colab & Cloud GPU Offloading

![NOVA preview](social-preview.jpg)

AI Agent Skill for **Antigravity**, **Claude Code**, and **OpenAI Codex**. Orchestrates free cloud CPU/GPU/TPU burst compute on **Google Colab** using official `colab-mcp`, `google-colab-cli` (native Linux/macOS or Windows WSL2), and `colaboratory.googleapis.com` REST API.

---

## Quick Install (Claude Code / Codex / Antigravity)

| Agent | Global Install Path | Project-Local Path |
| :--- | :--- | :--- |
| **Antigravity** | Global Antigravity skills dir | `.agents/skills/NOVA` |
| **Claude Code** | `~/.claude/skills/NOVA` | `.claude/skills/NOVA` |
| **OpenAI Codex** | `~/.codex/skills/NOVA` | `.agents/skills/NOVA` |

```bash
git clone https://github.com/triwahyu45/NOVA.git ~/.claude/skills/NOVA
```

---

## Requirements & Dependencies (For Agents)

- **Runtime / Tools**: **`uv` / `uvx`**, **Google Account** (for Colab browser/CLI auth); on Windows, **WSL2** (`Ubuntu-24.04`) for headless `google-colab-cli`
- **MCP Servers**: Official `colab-mcp` (`googlecolab/colab-mcp`)
- **Related Skills**: Pairs with [`TITAN`](https://github.com/triwahyu45/TITAN) (YOLOv8 / MuJoCo RL training) and [`STUDIO`](https://github.com/triwahyu45/STUDIO) / [`STACK`](https://github.com/triwahyu45/STACK) (Whisper `large-v3`, Wan 2.1, ComfyUI+FLUX, VoiceStudio)
- **API Keys / Secrets**: None (uses standard Google Colab OAuth session; zero hardcoded tokens)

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

## Included Files

- `SKILL.md` — 3-channel routing matrix, cross-skill GPU offload playbooks, & quota Self-Audit Gate
- `references/colab-cli-and-api.md` — `google-colab-cli`, WSL2 bridge, `colab-mcp`, & REST API reference

## When to Trigger / Search Keywords

`nova`, `google colab`, `colab-mcp`, `google-colab-cli`, `cloud gpu`, `free t4 gpu`, `offload training`, `colab run`, `whisper colab`, `yolov8 colab`

## Optional Support (Global & Indonesia)

All ARSENAL skills are **100% free & open source (MIT License)**. If this skill saved you time or helped your project, any optional tip genuinely helps keep it maintained and free for everyone!

| Platform | Best For | Payment Methods |
| :--- | :--- | :--- |
| **Direct QRIS** | **Indonesia · 0% Fee (Scan below)** | All m-Banking & E-Wallets (GoPay · DANA · OVO · ShopeePay) |
| [**SociaBuzz TRIBE**](https://sociabuzz.com/triwahyu45/tribe) | **Global / International** | PayPal · Visa · Mastercard · Amex · UnionPay · Apple Pay · Google Pay |
| [**Trakteer**](https://trakteer.id/triwahyu45) | **Indonesia** | QRIS · GoPay · DANA · OVO · Bank Transfer |
| [**Saweria**](https://saweria.co/triwahyu45) | **Indonesia** | QRIS · GoPay · DANA · OVO · ShopeePay · Virtual Account |

<p align="center">
  <img src="https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/docs/assets/qris-detronics.png" width="220" alt="Direct QRIS DETRONICS ID - ELECTRONICS NMID ID1026581652942" /><br />
  <sub><b>DETRONICS ID - ELECTRONICS</b> · NMID: <code>ID1026581652942</code> · <a href="https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/docs/assets/qris-detronics.png">Download QRIS</a></sub>
</p>

More skills, live demos & audio: [**ARSENAL Launcher**](https://triwahyu45.github.io/ARSENAL/#support-hub) · [**GitHub Hub**](https://github.com/triwahyu45/ARSENAL)
