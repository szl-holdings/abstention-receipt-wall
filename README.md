# abstention-receipt-wall (GitHub backing repo: WIRED)

Operational GitHub-side source mirror of the Hugging Face Space [SZLHOLDINGS/abstention-receipt-wall](https://huggingface.co/spaces/SZLHOLDINGS/abstention-receipt-wall), wired by the estate wiring lap on 2026-12-08. This repo carries the Space frontend, backend and Dockerfile so the app builds and runs from GitHub, aligned with the live Space.

## Scope and data boundary

This repository is an operational GitHub-side source mirror of the Hugging Face Space SZLHOLDINGS/abstention-receipt-wall. It carries the Space frontend, backend and Dockerfile. Clinical scope and data-acceptance limits are UNKNOWN; the excerpt does not establish a non-clinical scope or state whether PHI or patient data are excluded.

## Run it

- ```bash
docker build -t abstention-receipt-wall . && docker run -p 7860:7860 abstention-receipt-wall
## What this is NOT

- It is not the live instance; the live instance is the Hugging Face Space at https://huggingface.co/spaces/SZLHOLDINGS/abstention-receipt-wall.
- It is not an answer-only application; the described model either answers or abstains.
- It is not a repository containing the Space binaries; the excerpt states that binaries remain on the Space.
- The described receipts are not unsigned or unledgered; they are described as cryptographically signed, and every receipt is ledgered into the Neon system-of-record.

```
- Live instance: https://huggingface.co/spaces/SZLHOLDINGS/abstention-receipt-wall

## Alignment facts

- Text files mirrored from the Space tree: 2
- Skipped (binary or >256KB): none. Binaries remain on the Space; nothing was fabricated to fill them.
- Alignment receipt: SZLHOLDINGS/wave-logs mesh/2026-12-08/ouroboros/github-wiring-lap/

## Original backing README (verbatim, preserved)

> # abstention-receipt-wall
> Backing repo for HF Space SZLHOLDINGS/abstention-receipt-wall (szl-holdings estate alignment, LAP133 fire)

## Space card (from the Space README)

---
title: Abstention Receipt Wall
emoji: 🧾
colorFrom: indigo
colorTo: purple
sdk: gradio
app_file: app.py
pinned: true
license: apache-2.0
---

<!-- SZL-ESTATE-CARD:v2:START -->
<p align="center"><a href="https://a-11-oy.com/"><img src="https://huggingface.co/spaces/SZLHOLDINGS/README/resolve/main/assets/estate-banner-v2.svg" alt="SZL Holdings — governed, receipted, verifiable" width="100%"></a></p>

**Control before action. Evidence after.**

[Product](https://a-11-oy.com) · [Proof](https://a11oy.net) · [GitHub](https://github.com/szl-holdings) · [HF org](https://huggingface.co/SZLHOLDINGS)
<!-- SZL-ESTATE-CARD:v2:END -->

# The Abstention Receipt Wall

A falsifiable AI honesty guarantee, live. Submit any prompt: the SZL governed model either answers or abstains, and you receive a cryptographically signed receipt showing the decision, the pinned confidence-estimator version, and the pre-registered error budget it was made under. Every receipt is ledgered into our Neon system-of-record.

**Standing public challenge:** break our abstention guarantee and we will publish your counterexample and its receipt.

- Model: SZL a11oy brain (Qwen2.5-Coder-1.5B-Instruct) served on Salad GPUs
- Doctrine: two-channel evidence, zero-claim, fail-closed. Negative results are published, not hidden.
- Source of truth: [github.com/szlholdings](https://github.com/szlholdings) - Models and datasets: [huggingface.co/SZLHOLDINGS](https://huggingface.co/SZLHOLDINGS)
