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

## Routewise reference deployment

### Why Routewise is the reference app

Routewise is intentionally small. That makes it useful for learning infrastructure because the app itself does not hide the platform concepts.

The same app now demonstrates the path from local code to cloud-style deployment:

```text
app code
  -> container image
  -> Kubernetes manifests
  -> Helm chart
  -> GitHub Actions image build
```

### Step: container hardening

What changed:

- Added `/api/health` to the app for health checks.
- Set Python runtime defaults in the Dockerfile.
- Added a non-root container user.
- Added a container health check.
- Expanded `.dockerignore`.

Concept:

Containers should be repeatable and small, but also safe enough to teach production instincts. Running as non-root is a basic security posture. Health checks give platforms a way to ask, "Is this service alive?"

### Step: plain Kubernetes manifests

Files added under `k8s/routewise`:

- Namespace
- ConfigMap
- Deployment
- Service
- Ingress
- Kustomization file
- Example Secret

Concept:

Kubernetes does not run an app from a single magic file. It uses several objects, each with a job:

- Deployment manages running copies of the app.
- Pod is where the container actually runs.
- Service gives changing Pods a stable address.
- Ingress describes how outside HTTP traffic should reach the Service.
- ConfigMap stores non-secret settings outside the image.
- Secret stores sensitive settings outside the image.

### Step: Helm chart

Files added under `charts/routewise`.

Concept:

Helm packages Kubernetes YAML so the same app can be installed repeatedly with different settings. The chart is the reusable template. `values.yaml` is the environment-specific input.

Example:

```text
same chart + dev values  = dev deployment
same chart + prod values = prod deployment
```

### Step: GitHub Actions image build

Workflow added:

```text
.github/workflows/routewise-container.yml
.github/workflows/routewise-platform-validation.yml
```

Concept:

CI turns image building from a manual laptop task into an automated release habit. Pull requests prove the image can build. Pushes to `main` can publish the image to a registry.

The platform validation workflow checks that Kubernetes and Helm files can render before they are trusted.

### Step: AKS deploy workflow

Workflow added:

```text
.github/workflows/routewise-aks-deploy.yml
```

Concept:

Deployment is intentionally manual at this stage. The workflow asks for an image tag and hostname, then uses Helm to install or upgrade Routewise in AKS.

This teaches a clean split:

```text
build workflow = produce image
deploy workflow = run image in cluster
```

The workflow uses Azure OIDC rather than a long-lived Azure password. That is a safer authentication pattern for CI/CD.

### Current mental model

```text
Docker packages the app.
Kubernetes runs the package.
Helm makes the Kubernetes install reusable.
GitHub Actions automates the build.
Ingress makes the app reachable from outside the cluster.
AKS is where this Kubernetes setup can run in Azure.
```

### Why Istio is later, not now

Istio is powerful, but it solves advanced service-to-service traffic problems. Routewise is currently one service, so adding Istio now would create complexity before there is a real need.

We will revisit Istio when the portfolio has multiple services and needs canary releases, mTLS, tracing, or traffic splitting.
