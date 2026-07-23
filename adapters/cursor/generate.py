#!/usr/bin/env python3
"""Adapter Cursor: gera .cursorrules + os templates de .refactorscars/.

Rode DENTRO do repositório do seu projeto:
    python /caminho/RefactorScars/adapters/cursor/generate.py

Mesmo corpo do adapter Claude Code; só muda o arquivo de saída.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: E402


def main() -> None:
    project = Path.cwd()
    created = core.ensure_state_files(project)
    body = core.render_body(project)
    (project / ".cursorrules").write_text(body, encoding="utf-8")

    phase = core.read_current_phase(project)
    print(f".cursorrules gerado para a fase '{phase}'.")
    if created:
        print("Templates criados em .refactorscars/: " + ", ".join(created))
    else:
        print(".refactorscars/ já existia; nada sobrescrito.")


if __name__ == "__main__":
    main()
