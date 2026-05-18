# LEARNING_NOTES.md

## North star

Build a coherent DevOps portfolio by learning infrastructure hands-on and documenting the reasoning behind each step.

## What I already know

- Git repository
- Branch
- Pull request
- Feature branches should be created from `main`
- Branch ancestry matters, because a branch carries the history it was created from

## Portfolio projects

### 1. Routewise

Focus:

- container images
- Docker
- Kubernetes deployment basics
- Helm
- ingress
- configuration

### 2. Go Health API

Focus:

- simple Go service
- health checks
- readiness and liveness probes
- autoscaling
- small production images

### 3. Expense Tracker

Focus:

- stateful workloads
- secrets
- persistent storage
- backup and restore

### 4. AI Incident Assistant

Focus:

- AI integration
- logs
- observability
- operational workflows

### 5. Platform content

Focus:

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

## Lab 1 — Containers

### Goal

Learn what a container image is, how it differs from a running container, and how Routewise can be packaged so it runs the same way on any machine that has a container runtime.

### Core ideas to learn

- An image is a packaged blueprint.
- A container is a running instance of that blueprint.
- A Dockerfile is the recipe used to build the image.
- Layers make images efficient to build and transfer.
- Environment variables let the same image behave differently in different environments.
- Ports expose a service from inside the container to the outside world.

### Evidence to produce

- A `Dockerfile` for Routewise
- A `.dockerignore` file
- A locally built image
- A running container reachable from the browser
- Notes on what each Dockerfile instruction does

## Questions to revisit later

- What should be inside an image, and what should stay outside it?
- Why is configuration usually injected at runtime instead of baked into the image?
- What makes one image “production ready” compared with another?

