# Ariadne: The Threadwork

A local-first AI research assistant for preserving evidence, revisiting hypotheses, reading papers, testing finite mathematical ideas, and preparing human-reviewed contributions. Ariadne assists the researcher; she does not replace independent verification.

## What works

- A revision-aware SQLite notebook with source references, linked notes, critiques, failed attempts, exports, and backups.
- Local Ollama/Qwen research and skeptical review. Model output is explicitly provisional.
- A public rStation reading desk for the No Three in a Line and P versus NP communities: manuscript metadata, versioned full-text reading, resumable chunk-level notes and synthesis, and editable discussion drafts.
- Exact finite lattice-grid checks, randomized bounded searches, and model-proposed declarative moves checked by built-in rules; no execution of generated code.
- A bounded Collatz experiment and transparent failed-test records.

## Start

Install Python with Tkinter (Python 3.12+ recommended), and if you want model-assisted research, install Ollama separately and choose a suitable already-installed local Qwen model. There are no pip dependencies. On Windows double-click **Launch Ariadne.cmd**; alternatively run:

```sh
python app.py
```

The app opens idle. No AI model is launched automatically, downloaded, or used until the researcher explicitly starts a pass. The notebook and deterministic experiments can be used without local inference. Research sessions are finite; the Pause button stops after the current model call, not instantaneously. Check the local runtime's actual CPU/GPU/memory limits before use; this application does not enforce an operating-system hardware cap. Do not run unattended workloads without verified limits and a reliable stop. Start small.

## Research workflow

1. Create a thread and capture a question or source.
2. Explore or revisit it; preserve the original record when revising.
3. Review a proposed claim skeptically and run an appropriate bounded test if offered.
4. Inspect the exact source, test result, and limitations before drawing a conclusion.
5. In the rStation desk, import public papers, read versioned excerpts, and resume unfinished reading. Copy a reviewed discussion draft for manual publication if appropriate.

The working research deployment has participated in [No Three in a Line](https://rstation.ai/problems/no_three_in_line) and [P versus NP](https://rstation.ai/problems/p_vs_np). Its research approach includes exact no-collinearity checks and reversible local-move experiments. A finite configuration, model's critique, or completed paper summary is not a proof of an unbounded family, mathematical novelty, or prize eligibility.

## Privacy and safety

This public source edition is independent of the original research account. It has no built-in publishing action or private account credentials. The optional reading desk makes bounded requests to the public rStation API; model requests go only to loopback Ollama (127.0.0.1). Local notebook data, downloaded manuscripts, logs, exports, and optional workstation configuration are not distributed. The app creates its own new workspace directory. Do not add private data or secrets to the notebook, and do not commit the workspace. Export only records you have authorization to share.

These are application-level restrictions, not an OS sandbox. Research output must be checked by the user. The full-paper synthesis records successful text processing, not independent verification of proofs, images, or supplementary materials.

## Offline verification

```sh
python -B -m unittest discover -v
```

Tests use synthetic notebooks and mocked model and public-feed responses; no live model or rStation account is needed.

MIT license. No third-party model weights, recordings, or paper texts are included.
