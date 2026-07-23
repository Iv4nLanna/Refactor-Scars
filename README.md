# RefactorScars

**A cross-tool catalog of engineering strategies for large AI-assisted refactors and migrations — fed to your coding agent *before* the mistake happens.**

*Um catálogo cross-tool de estratégias de engenharia para refatorações e migrações grandes assistidas por IA — entregues ao agente *antes* do erro acontecer.*

[English](#english) · [Português](#português)

---

## English

### What it is

When devs use AI for big refactors, they hit the same failures over and over: lost context between coupled modules, hallucinated APIs that exist in the source language but not the target, tests that pass while silently changing behavior, parallel agents overwriting each other's git state.

RefactorScars captures the mitigations from real cases and injects them into your agent's context — **filtered by the phase you're in**, so the agent only sees what's relevant right now instead of a wall of rules.

It's built for **multi-day sessions**, not a single sitting: stop in the afternoon, come back tomorrow, resume without losing context.

### Source of truth

Everything lives in `/strategies` and `/phases` as tool-agnostic YAML. Adapters turn that data into whatever file your tool auto-loads:

| Tool | File it auto-loads | Adapter |
|---|---|---|
| Claude Code | `CLAUDE.md` | ✅ |
| Cursor | `.cursorrules` | ✅ |
| Any model (paste manually) | `refactorscars.md` | ✅ |
| Copilot / Codex | `.github/copilot-instructions.md` / `AGENTS.md` | planned |

### Use it

```bash
pip install pyyaml
# from your project root:
python /path/to/RefactorScars/adapters/claude-code/generate.py   # → CLAUDE.md
```

The adapter reads the current phase from `.refactorscars/state.md` (defaults to `prep`), filters strategies by it, and creates the `.refactorscars/` state folder if missing (never overwrites). **Regenerate whenever you change phase.**

### Daily flow

The generated file opens with two rituals:
- **Open a session:** agent reads `state.md`, reports the phase, what was done last, and the next concrete step — before coding.
- **Close a session:** agent updates `state.md`, appends new decisions to `decisions.md`, reports spend against `budget.md`.

Each phase has **exit criteria** (when to stop polishing and move on) and **checkpoints** — points where the agent stops and flags `🛑 CHECKPOINT:` for human validation.

### Contributing

One strategy = one YAML in `/strategies/<id>.yaml`. Required fields: `id, title, version, category, phase, scale_context, symptom, trigger_context, mitigation, before_after {before, after}, source`. Keep `mitigation` tool-agnostic and `before_after` concrete enough to reproduce (it becomes a benchmark case later). Run `python adapters/test_core.py` before opening a PR.

### Roadmap

`/strategies` and `/phases` are the stable core. Future `/eval` (measure whether each strategy actually reduces errors) and `/mcp-server` (real-time instrumentation) will consume the same data — no rework.

---

## Português

### O que é

Quando devs usam IA em refatorações grandes, erram sempre igual: perda de contexto entre módulos acoplados, alucinação de APIs que existem na linguagem de origem mas não na de destino, testes que passam mas mudam a semântica em silêncio, agentes paralelos que se sobrescrevem no git.

O RefactorScars captura as mitigações de casos reais e as injeta no contexto do agente — **filtradas pela fase em que você está**, pra o agente ver só o que importa agora, não um paredão de regras.

Feito pra **sessões de vários dias**, não uma só: você para de tarde, volta amanhã e retoma sem perder contexto.

### Fonte da verdade

Tudo vive em `/strategies` e `/phases` como YAML agnóstico de ferramenta. Os adapters transformam esses dados no arquivo que cada ferramenta carrega sozinha:

| Ferramenta | Arquivo que ela auto-carrega | Adapter |
|---|---|---|
| Claude Code | `CLAUDE.md` | ✅ |
| Cursor | `.cursorrules` | ✅ |
| Qualquer modelo (colar na mão) | `refactorscars.md` | ✅ |
| Copilot / Codex | `.github/copilot-instructions.md` / `AGENTS.md` | planejado |

### Como usar

```bash
pip install pyyaml
# na raiz do seu projeto:
python /caminho/RefactorScars/adapters/claude-code/generate.py   # → CLAUDE.md
```

O adapter lê a fase atual de `.refactorscars/state.md` (padrão `prep`), filtra as estratégias por ela e cria a pasta de estado `.refactorscars/` se não existir (nunca sobrescreve). **Regenere sempre que mudar de fase.**

### Fluxo diário

O arquivo gerado abre com dois rituais:
- **Abrir sessão:** o agente lê o `state.md`, diz a fase, o que foi feito antes e o próximo passo concreto — antes de codar.
- **Fechar sessão:** o agente atualiza o `state.md`, registra decisões novas em `decisions.md` e reporta o consumo contra o `budget.md`.

Cada fase tem **critérios de saída** (quando parar de "melhorar mais um pouco" e avançar) e **checkpoints** — pontos onde o agente para e sinaliza `🛑 CHECKPOINT:` pra validação humana.

### Contribuir

Uma estratégia = um YAML em `/strategies/<id>.yaml`. Campos obrigatórios: `id, title, version, category, phase, scale_context, symptom, trigger_context, mitigation, before_after {before, after}, source`. Mantenha `mitigation` agnóstica de ferramenta e `before_after` concreto o bastante pra reproduzir (vira caso de benchmark depois). Rode `python adapters/test_core.py` antes de abrir PR.

### Roadmap

`/strategies` e `/phases` são o núcleo estável. No futuro, `/eval` (medir se cada estratégia realmente reduz erros) e `/mcp-server` (instrumentação em tempo real) vão consumir os mesmos dados — sem retrabalho.
