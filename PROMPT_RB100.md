Paste this as the first message in Claude Code, from the repo folder, on the branch `build`.

---

Read `CLAUDE.md`. Then apply Readback (RB-100) to this repo. The standard is in
https://github.com/wallystart/readback-rb100. Clone it to a temporary folder outside this repo.
Read `skills/readback/SKILL.md`, `readback.md`, and `lang/es/readback.es.md` before you start.

Goal: the specs, the agent instructions, and the main docs have one meaning per term and one
instruction per sentence. The tests and the verifier MUST stay green.

Work unattended. Record each decision in `docs/DECISIONES.md`. Commit after each step, with the
prefix `RB-100:`.

## Steps

1. Run the mode `terms` on `specs/`, `docs/`, `CLAUDE.md`, `.claude/agents/`, `metrics/dictionary.yaml`,
   and the dbt model descriptions. Write `TERMS.md` at the repo root, as a table with the columns
   Concept, es, en, Code. It MUST include: cliente activo, autorización, presentación, liquidación,
   lote, conciliado, excepción, monto en riesgo, pendiente_humano, playbook de mercado,
   playbook de cliente, programa. If one concept has two or more names in the repo, choose one name.
   Record the choice in `docs/DECISIONES.md`.
2. Run the mode `review` on each spec in `specs/`. Save the findings in `runs/rb100/review.md`.
3. Run the mode `rewrite` on each spec, with the profile `docs` and the prose language Spanish.
   Keep the IDs `AC-1`, `AC-2`, and so on. The tests use these IDs, so do not change, merge, or renumber them.
4. Run the mode `rewrite` on `CLAUDE.md` and on each file in `.claude/agents/`, with the profile `prompts`.
5. Rewrite `docs/ESTADO.md` and `docs/DEMO.md` with the profile `docs`.
6. Put each `[VALUE NEEDED]` and each open question in `docs/PREGUNTAS_ABIERTAS.md`.
   Do not invent a value.
7. Add a check to the verifier, as a governance check (not a meaning check): count the specs that use
   a word from the column "Not" of `TERMS.md`. Report the count. This check MUST NOT give FAIL.
8. Run `make test` and `make verify`. Both MUST pass. Save the report in `runs/verify/`.
9. Write a short before-and-after section in `docs/RB100.md`: 3 example specs, the number of
   findings by rule, and the number of open questions.

## Rules

- MUST NOT change the behavior of the code. In this task, change only text: Markdown, YAML descriptions,
  and agent instructions.
- MUST NOT change a requirement, a number, a threshold, or a test.
- If a rewrite changes what a test checks, stop the rewrite of that spec. Record it in `docs/BLOQUEOS.md`.

## Optional step, only if steps 1 to 9 pass

10. Translate the code comments and the docstrings in `src/` to English (RB-100 rule L: code is
    always in English). Do not rename identifiers. Run `make test` after each module.
