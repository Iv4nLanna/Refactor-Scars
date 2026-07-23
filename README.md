# RefactorScars

Catálogo de estratégias de engenharia para refatorações e migrações grandes
assistidas por IA — entregues ao agente **antes** do erro acontecer, como um
arquivo de instruções cross-tool (CLAUDE.md, .cursorrules, markdown genérico).

Quando devs usam IA em refatorações grandes, erram de forma previsível e
recorrente: perda de contexto entre módulos acoplados, alucinação de APIs que
existem na linguagem de origem mas não na de destino, testes que passam mas
mudam a semântica em silêncio, agentes paralelos que se sobrescrevem em operações
git. O RefactorScars captura as mitigações de casos reais e as injeta no contexto
do agente, filtradas pela fase em que o trabalho está.

O projeto foi desenhado para **sessões longas ao longo de dias**, não uma sessão
curta. Ele funciona como um runbook operacional: você para de tarde, volta de
manhã e retoma sem perder contexto.

## Arquitetura em uma frase

A fonte da verdade são os dados agnósticos em **`/strategies`** e **`/phases`**.
Tudo o mais consome esses dados: os adapters de hoje e, no futuro, a suíte de
eval e o MCP server. Nada de estratégia escrita "para o Claude" ou "para o
Cursor" — a especificidade de ferramenta vive só nos adapters.

```
/strategies/            dados fonte agnósticos (1 YAML por estratégia)
/phases/                catálogo das 7 fases (1 YAML por fase)
/adapters/core.py       loader + filtro por fase + renderização (compartilhado)
/adapters/claude-code/  gera CLAUDE.md + .refactorscars/ inicial
/adapters/cursor/       gera .cursorrules + .refactorscars/ inicial
/adapters/generic/      gera refactorscars.md + .refactorscars/ inicial
/templates/             templates de state.md, decisions.md, budget.md
```

Extensões futuras (ainda não implementadas), que consumirão **os mesmos**
`/strategies` e `/phases` sem retrabalho:

- `/eval` — suíte de benchmark que mede, com dados reais, se cada estratégia
  reduz erros de refatoração. O campo `before_after` de cada estratégia já é
  escrito para virar caso de teste.
- `/mcp-server` — instrumentação em tempo real (rodar testes, medir drift
  semântico, forçar checkpoints).

## Instalação / gerar o arquivo de instruções

Requisito: Python 3 + PyYAML (`pip install pyyaml`).

Rode o adapter **dentro do repositório do seu projeto** (não dentro do
RefactorScars). Ele escreve o arquivo de instruções na raiz do projeto e cria a
pasta de estado `.refactorscars/`:

```bash
# na raiz do seu projeto
python /caminho/RefactorScars/adapters/claude-code/generate.py   # → CLAUDE.md
# ou
python /caminho/RefactorScars/adapters/cursor/generate.py        # → .cursorrules
python /caminho/RefactorScars/adapters/generic/generate.py       # → refactorscars.md
```

O adapter:
1. lê a fase atual de `.refactorscars/state.md` (ou assume `prep` se ainda não existe);
2. filtra as estratégias por essa fase e monta o arquivo de instruções;
3. cria os templates em `.refactorscars/` se ainda não existirem (**nunca sobrescreve**).

**Regenere o arquivo sempre que mudar de fase** (depois de atualizar o campo
`phase` no frontmatter do `state.md`).

## Fluxo de uso ao longo de dias

O `.refactorscars/` na raiz do projeto é mantido pelo próprio agente durante o
trabalho:

- **`state.md`** — arquivo vivo: fase atual e desde quando, resumo da última
  sessão, pendências, arquivos aguardando revisão manual, progresso na fase. O
  campo `phase` no frontmatter é o que o adapter usa para filtrar.
- **`decisions.md`** — log append-only de decisões não-óbvias (data, contexto,
  decisão, motivo). Evita refazer discussões dias depois.
- **`budget.md`** — orçamento por fase e consumo reportado ao fim de cada fase.

Cada sessão tem dois rituais, que o arquivo de instruções gerado já traz no topo:

- **Abertura:** o agente lê o `state.md`, diz em que fase estamos, o que foi
  feito antes, o que está pendente e o próximo passo concreto — antes de codar.
- **Encerramento:** o agente atualiza o `state.md`, registra decisões novas em
  `decisions.md` e reporta o consumo contra o `budget.md`.

Cada fase tem **exit_criteria** (quando parar de "melhorar mais um pouco" e
avançar) e **checkpoints** — pontos onde o agente deve parar e sinalizar com o
marcador `🛑 CHECKPOINT:` para validação humana antes de continuar.

## Contribuir com novas estratégias

Uma estratégia = um arquivo YAML em `/strategies/<id>.yaml`. PRs adicionam ou
versionam estratégias; mudanças de comportamento em estratégia existente sobem o
`version` (v1 → v2) em vez de reescrever silenciosamente.

Campos obrigatórios:

| campo | descrição |
|-------|-----------|
| `id` | identificador único, kebab-case (= nome do arquivo) |
| `title` | nome legível |
| `version` | `v1`, `v2`, ... |
| `category` | `parallel_agent_coordination`, `cross_language_api_hallucination`, `silent_semantic_drift`, `workflow_orchestration`, `cost_management` |
| `phase` | lista; valores: `prep`, `pilot`, `parallel_execution`, `compile_fix`, `test_local`, `test_ci`, `merge` |
| `scale_context` | lista; `single_file`, `module`, `whole_codebase`, `massive_parallel_migration` |
| `symptom` | o problema concreto observado |
| `trigger_context` | lista de condições em que a estratégia se aplica |
| `mitigation` | a estratégia, **agnóstica de ferramenta** (nada de "quando o Claude fizer X") |
| `before_after` | mapa `{before, after}` — setup/prompt problemático → corrigido. Específico e reproduzível: vira caso de teste no benchmark. |
| `source` | mapa `{project, type, url}` |

Campos opcionais:

| campo | descrição |
|-------|-----------|
| `related` | lista de `id`s de estratégias relacionadas |
| `phase_notes` | mapa `fase → nota`, quando a estratégia se aplica a várias fases com recomendação diferente em cada |

Uma fase = um arquivo em `/phases/<id>.yaml` com: `id`, `name`, `goal`,
`typical_duration`, `exit_criteria` (lista), `checkpoints` (lista). A ordem das
fases é fixa e vive em `adapters/core.py` (`PHASE_ORDER`), não nos YAMLs.

Antes de abrir PR de estratégia ou fase nova, rode
`python adapters/test_core.py` — ele valida os campos obrigatórios e as fases de
todos os YAMLs (pega, entre outros, erro de sintaxe YAML).

Regra de ouro do PR: mantenha `mitigation` agnóstica de ferramenta e
`before_after` concreto o bastante para alguém reproduzir. Estratégia vaga não
serve nem ao agente nem ao futuro benchmark.
