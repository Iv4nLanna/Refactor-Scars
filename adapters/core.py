"""Núcleo compartilhado dos adapters do RefactorScars.

Lê os dados agnósticos de /strategies e /phases, descobre a fase atual pelo
state.md do projeto-alvo, e monta o corpo de instruções filtrado por fase.
Cada adapter (claude-code, cursor, generic) é uma casca fina em volta disto.

Dependência: PyYAML (`pip install pyyaml`). Parsear YAML corretamente não é
"algumas linhas"; um parser caseiro seria mais código e mais frágil.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import yaml

# Ordem canônica das fases. Vive aqui, não num campo por arquivo: a sequência é
# fixa e duplicá-la em cada YAML seria estado a manter sincronizado.
# ponytail: lista fixa; vira grafo se um dia as fases deixarem de ser lineares.
PHASE_ORDER = [
    "prep",
    "pilot",
    "parallel_execution",
    "compile_fix",
    "test_local",
    "test_ci",
    "merge",
]

CHECKPOINT_MARKER = "🛑 CHECKPOINT:"


def data_root() -> Path:
    """Raiz da instalação do RefactorScars (onde ficam strategies/ e phases/)."""
    return Path(__file__).resolve().parent.parent


def load_phases() -> dict[str, dict]:
    phases = {}
    for f in (data_root() / "phases").glob("*.yaml"):
        p = yaml.safe_load(f.read_text(encoding="utf-8"))
        phases[p["id"]] = p
    return phases


def load_strategies() -> list[dict]:
    out = []
    for f in sorted((data_root() / "strategies").glob("*.yaml")):
        out.append(yaml.safe_load(f.read_text(encoding="utf-8")))
    return out


def read_current_phase(project_dir: Path) -> str:
    """Lê a fase do frontmatter de .refactorscars/state.md; 'prep' se não existir."""
    state = project_dir / ".refactorscars" / "state.md"
    if not state.exists():
        return "prep"
    text = state.read_text(encoding="utf-8")
    if text.startswith("---"):
        _, fm, _ = text.split("---", 2)
        meta = yaml.safe_load(fm) or {}
        phase = meta.get("phase")
        if phase in PHASE_ORDER:
            return phase
    return "prep"


def strategies_for_phase(strategies: list[dict], phase: str) -> list[dict]:
    picked = [s for s in strategies if phase in s.get("phase", [])]
    picked.sort(key=lambda s: (s.get("category", ""), s["id"]))
    return picked


def ensure_state_files(project_dir: Path) -> list[str]:
    """Copia os templates para .refactorscars/ se ainda não existirem. Não sobrescreve."""
    dest = project_dir / ".refactorscars"
    dest.mkdir(exist_ok=True)
    created = []
    for name in ("state.md", "decisions.md", "budget.md"):
        target = dest / name
        if not target.exists():
            shutil.copyfile(data_root() / "templates" / name, target)
            created.append(str(target.relative_to(project_dir)))
    return created


# --- Renderização (corpo agnóstico; os adapters só escolhem nome de arquivo) ---

def _rituals() -> str:
    return (
        "## Rituais de sessão\n\n"
        "**Abertura** (rode no início de cada sessão):\n"
        "> Leia `.refactorscars/state.md`. Diga em que fase estamos, o que foi "
        "feito na última sessão, o que está pendente e qual o próximo passo "
        "concreto. Não comece a codar antes disso.\n\n"
        "**Encerramento** (rode antes de fechar):\n"
        "> Atualize `.refactorscars/state.md` (fase, resumo da sessão, pendências, "
        "itens aguardando revisão, progresso). Adicione decisões não-óbvias novas "
        "a `.refactorscars/decisions.md` (append-only). Reporte o consumo desta "
        "sessão contra `.refactorscars/budget.md`.\n"
    )


def _phase_block(phase: dict) -> str:
    lines = [f"## Fase atual: {phase['name']} (`{phase['id']}`)\n"]
    lines.append(f"**Objetivo:** {phase['goal'].strip()}\n")
    lines.append(f"**Duração típica:** {phase.get('typical_duration', '—')}\n")
    lines.append("**Critérios de saída** (só passe para a próxima fase quando todos baterem):\n")
    for c in phase.get("exit_criteria", []):
        lines.append(f"- [ ] {c}")
    return "\n".join(lines) + "\n"


def _strategy_block(strategies: list[dict], phase_id: str) -> str:
    if not strategies:
        return "## Estratégias\n\n_(nenhuma estratégia catalogada para esta fase ainda)_\n"
    lines = ["## Estratégias para esta fase\n"]
    for s in strategies:
        lines.append(f"### {s['title']} (`{s['id']}` {s.get('version', '')})")
        lines.append(f"**Sintoma:** {s['symptom'].strip()}\n")
        lines.append(f"**Mitigação:** {s['mitigation'].strip()}\n")
        note = (s.get("phase_notes") or {}).get(phase_id)
        if note:
            lines.append(f"**Nesta fase ({phase_id}):** {note.strip()}\n")
        ba = s.get("before_after", {})
        if ba:
            lines.append("**Antes → Depois:**")
            lines.append("```")
            lines.append("ANTES:\n" + ba.get("before", "").strip())
            lines.append("\nDEPOIS:\n" + ba.get("after", "").strip())
            lines.append("```")
        lines.append("")
    return "\n".join(lines)


def _checkpoint_block(phase: dict) -> str:
    cps = phase.get("checkpoints", [])
    if not cps:
        return ""
    lines = ["## Checkpoints desta fase\n"]
    lines.append("Ao atingir um checkpoint, **pare**, escreva o marcador e espere validação humana antes de continuar:\n")
    for c in cps:
        lines.append(f"- {CHECKPOINT_MARKER} {c.strip()}")
    return "\n".join(lines) + "\n"


def _annotation_block() -> str:
    return (
        "## Convenção de anotações no código\n\n"
        "Ao reshapar código por diferença de paradigma entre origem e destino, "
        "marque com uma tag padronizada para o reviewer distinguir escolha "
        "deliberada de erro:\n\n"
        "```\n// PORT NOTE: <por que este trecho diverge do original>\n```\n\n"
        "Trecho que diverge do original **sem** PORT NOTE deve ser tratado como "
        "suspeita de erro na revisão.\n"
    )


def render_body(project_dir: Path) -> str:
    """Monta o corpo de instruções completo, filtrado pela fase atual."""
    phases = load_phases()
    strategies = load_strategies()
    phase_id = read_current_phase(project_dir)
    phase = phases[phase_id]
    picked = strategies_for_phase(strategies, phase_id)

    return "\n".join([
        "# RefactorScars — runbook de refatoração assistida por IA\n",
        "> Gerado a partir de /strategies e /phases. Filtrado para a fase atual "
        f"(`{phase_id}`), lida de `.refactorscars/state.md`. Regenere ao mudar de fase.\n",
        _rituals(),
        _phase_block(phase),
        _strategy_block(picked, phase_id),
        _checkpoint_block(phase),
        _annotation_block(),
    ])
