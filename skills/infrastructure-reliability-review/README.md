# Infrastructure Reliability Review

An Antigravity skill for evidence-based infrastructure, CI/CD, reliability, FinOps/quota-explosion, backup/migration safety, bottleneck, and pre-incident risk reviews.

## Contents

```text
infrastructure-reliability-review/
├── SKILL.md
├── README.md
└── references/
    ├── phase-1-2-discovery-architecture.md
    ├── phase-3-4-infra-cicd.md
    ├── phase-5-6-bottlenecks-failures.md
    └── phase-7-8-validation-prioritization.md
```

## Install in one workspace

Copy this entire folder into your project's:

```text
<project-root>/.agents/skills/infrastructure-reliability-review/
```

Keep `SKILL.md` and the `references/` folder intact; `SKILL.md` uses progressive disclosure to load phase checklists from `references/`.

## Install globally

Copy this entire folder into:

```text
~/.gemini/config/skills/infrastructure-reliability-review/
```

## Invoke

Use the slash command:

```text
/infrastructure-reliability-review
```

Or ask Antigravity to review the infrastructure, CI/CD pipeline, reliability risks, and likely bottlenecks; the skill description is designed for automatic discovery too.

The skill defaults to read-only inspection and requires explicit authorization for changes or production-impacting tests.
