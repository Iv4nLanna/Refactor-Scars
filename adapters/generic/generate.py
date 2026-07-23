#!/usr/bin/env python3
"""Adapter genérico: gera refactorscars.md + os templates de .refactorscars/.

Markdown agnóstico de ferramenta, para qualquer agente que carregue um arquivo
de instruções. Rode DENTRO do repositório do seu projeto:
    python /caminho/RefactorScars/adapters/generic/generate.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: E402


def main() -> None:
    project = Path.cwd()
    created = core.ensure_state_files(project)
    body = core.render_body(project)
    (project / "refactorscars.md").write_text(body, encoding="utf-8")

    phase = core.read_current_phase(project)
    print(f"refactorscars.md gerado para a fase '{phase}'.")
    if created:
        print("Templates criados em .refactorscars/: " + ", ".join(created))
    else:
        print(".refactorscars/ já existia; nada sobrescrito.")


if __name__ == "__main__":
    main()
