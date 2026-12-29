# Install BLINK-AI

Copy the complete `blink-ai` directory into the skills directory in your project.

| Host | Project path |
|---|---|
| Codex | `.agents/skills/blink-ai` |
| Claude Code | `.claude/skills/blink-ai` |
| TRAE | `.trae/skills/blink-ai` |

Start a new session in that project and ask, “Use BLINK-AI to check my environment and prepare an analysis for my data.”

The package includes BLINK2 2.2.1 for Windows x86-64, Linux x86-64 and macOS 11+ on Apple silicon or Intel. From the extracted ZIP, run `python install_BLINK_AI.py --host codex --project ../my-project` to verify file hashes and set Unix execute permissions. With a manual copy, use `chmod +x blink-ai/bin/*/blink2` on Unix if needed. Install Python 3.9 or later and R. The setup command prepares a project-local R library, installs `jsonlite` when missing, and loads the bundled GAPIT plotting and simulation functions.

```bash
python3 "SKILL_DIR/scripts/blinkc_runner.py" setup-environment --project-root .
```

Set `BLINK_AI_RSCRIPT` or `runtime.rscript` to the Rscript executable if automatic discovery fails. See [commands](SKILL.md#commands) and the [usage guide](references/usage.md). Supply your input files from the analysis project.
