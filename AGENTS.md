# AGENTS.md

## Purpose of this repository

`devops-portfolio-lab` is a hands-on DevOps portfolio, not a collection of unrelated demos.

Every project in this repo should prove one or more infrastructure skills through:

- working code or configuration
- clear documentation
- architecture notes
- lessons learned

## How we work

1. Explain the concept before the command.
2. Prefer small, understandable steps over large jumps.
3. Keep application coding minimal unless it directly supports an infrastructure lesson.
4. Build each lab so it can later become portfolio evidence:
   - what problem it solves
   - what infrastructure skill it demonstrates
   - how to run it
   - what was learned
5. Use feature branches created from `main`.
6. Keep docs close to the work so the repo tells a coherent story over time.

## Portfolio roadmap

1. Routewise
   - containerization
   - Helm
   - ingress
   - configuration
2. Go Health API
   - Go service
   - probes
   - autoscaling
   - slim images
3. Expense Tracker
   - stateful workload
   - secrets
   - persistent volumes
   - backup and restore
4. AI Incident Assistant
   - AI integration
   - logs
   - observability
5. Platform content
   - Terraform
   - cluster bootstrap
   - GitOps
   - monitoring stack
   - runbooks

## Learning path

1. Containers
2. Kubernetes fundamentals
3. Helm
4. GitHub Actions
5. Platform operations
6. Observability
7. Go utilities and a small operator
8. AI-flavored DevOps projects

## Repo conventions

- Apps live under `apps/`
- Platform-wide content can later live under directories such as:
  - `infra/`
  - `clusters/`
  - `monitoring/`
  - `docs/`
- Each app should eventually include:
  - a README
  - deployment files
  - architecture notes
  - operational notes

## Teaching style

- Start with plain language.
- Use analogies when they clarify the system.
- Introduce vocabulary only when it earns its keep.
- Connect every tool back to the larger DevOps workflow.

