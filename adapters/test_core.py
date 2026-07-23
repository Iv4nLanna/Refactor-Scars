#!/usr/bin/env python3
"""Check runnable dos adapters. Roda com `python adapters/test_core.py` (sem pytest).

Testa core.py direto — os generate.py são cascas que só escolhem nome de arquivo.
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

REQUIRED_STRATEGY_FIELDS = [
    "id", "title", "version", "category", "phase", "scale_context",
    "symptom", "trigger_context", "mitigation", "before_after", "source",
]
REQUIRED_PHASE_FIELDS = ["id", "name", "goal", "exit_criteria", "checkpoints"]


def test_filter_by_phase():
    strategies = core.load_strategies()
    prep = {s["id"] for s in core.strategies_for_phase(strategies, "prep")}
    assert prep == {
        "porting-guide-as-source-of-truth",
        "explicit-import-and-dependency-banlist",
        "model-stratification-by-phase",
    }, prep
    par = core.strategies_for_phase(strategies, "parallel_execution")
    assert len(par) == 7, [s["id"] for s in par]


def test_read_current_phase():
    with tempfile.TemporaryDirectory() as d:
        proj = Path(d)
        assert core.read_current_phase(proj) == "prep"  # sem state.md

        rs = proj / ".refactorscars"
        rs.mkdir()
        (rs / "state.md").write_text("---\nphase: parallel_execution\n---\nx", encoding="utf-8")
        assert core.read_current_phase(proj) == "parallel_execution"

        (rs / "state.md").write_text("---\nphase: nonsense\n---\nx", encoding="utf-8")
        assert core.read_current_phase(proj) == "prep"  # fase inválida cai em prep


def test_ensure_state_files_idempotent():
    with tempfile.TemporaryDirectory() as d:
        proj = Path(d)
        created = core.ensure_state_files(proj)
        assert len(created) == 3, created

        state = proj / ".refactorscars" / "state.md"
        state.write_text("EDITADO", encoding="utf-8")

        created2 = core.ensure_state_files(proj)
        assert created2 == [], created2               # nada recriado
        assert state.read_text(encoding="utf-8") == "EDITADO"  # não sobrescrito


def test_render_body():
    with tempfile.TemporaryDirectory() as d:
        proj = Path(d)
        rs = proj / ".refactorscars"
        rs.mkdir()
        (rs / "state.md").write_text("---\nphase: parallel_execution\n---\n", encoding="utf-8")
        body = core.render_body(proj)
        assert core.CHECKPOINT_MARKER in body
        assert "// PORT NOTE:" in body
        assert "Nesta fase (parallel_execution)" in body


def test_data_integrity():
    strategies = core.load_strategies()
    assert strategies, "nenhuma estratégia carregada"
    for s in strategies:
        for f in REQUIRED_STRATEGY_FIELDS:
            assert f in s, f"{s.get('id', '?')} sem campo {f}"
        ba = s["before_after"]
        assert "before" in ba and "after" in ba, f"{s['id']} before_after incompleto"
        for ph in s["phase"]:
            assert ph in core.PHASE_ORDER, f"{s['id']} fase inválida: {ph}"

    phases = core.load_phases()
    for p in phases.values():
        for f in REQUIRED_PHASE_FIELDS:
            assert f in p, f"fase {p.get('id', '?')} sem campo {f}"
    for pid in core.PHASE_ORDER:
        assert pid in phases, f"falta arquivo de fase: {pid}"


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"  ok  {t.__name__}")
    print(f"OK — {len(tests)} testes")


if __name__ == "__main__":
    main()
