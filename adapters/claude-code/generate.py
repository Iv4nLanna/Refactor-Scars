#!/usr/bin/env python3
"""Adapter Claude Code: gera CLAUDE.md + os templates de .refactorscars/.

Rode DENTRO do repositório do seu projeto:
    python /caminho/RefactorScars/adapters/claude-code/generate.py

Lê a fase atual de ./.refactorscars/state.md (ou 'prep' se não existir),
filtra as estratégias por essa fase e escreve ./CLAUDE.md.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: E402


def main() -> None:
    project = Path.cwd()
    created = core.ensure_state_files(project)
    body = core.render_body(project)
    (project / "CLAUDE.md").write_text(body, encoding="utf-8")

    phase = core.read_current_phase(project)
    print(f"CLAUDE.md gerado para a fase '{phase}'.")
    if created:
        print("Templates criados em .refactorscars/: " + ", ".join(created))
    else:
        print(".refactorscars/ já existia; nada sobrescrito.")


if __name__ == "__main__":
    main()
