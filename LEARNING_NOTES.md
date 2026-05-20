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

### Hands-on checkpoint: local container run

Result:

- Built the Routewise image locally as `routewise:lab1`.
- Ran the image as a container.
- Opened the main Routewise app at `http://localhost:3000`.
- Confirmed the health endpoint returned:

```json
{"status": "ok", "service": "routewise", "mode": "demo"}
```

What this proves:

The app no longer depends on being started directly from the local source folder. It can run from a container image, which is the same packaging model Kubernetes will use later.

## Dockerfile review checklist for any application

This checklist is language-neutral. It can be used for Python, Spring Boot, JBoss/WildFly, Node.js, Go, frontend apps, and other containerized workloads.

### 1. Base image

Questions to ask:

- What base image is being used?
- Is it from an approved source?
- Is the version pinned clearly, or is it using a risky floating tag like `latest`?
- Is the image still supported and patched?
- Is the base image larger than necessary?

Why it matters:

The base image is the foundation of the container. If it is old, vulnerable, or unapproved, every app built on top of it inherits that risk.

### 2. Build pattern

Questions to ask:

- Is this a single-stage or multi-stage Dockerfile?
- If the app is compiled, does the final image contain only the runtime artifact?
- Are build tools kept out of the production image when possible?

Why it matters:

Multi-stage builds keep production images smaller and reduce attack surface.

Examples:

- Java/Spring Boot may build with Maven or Gradle, then run only the JAR.
- Go may compile a binary, then copy only the binary into the final image.
- Node.js may install dependencies in a build stage, then copy only production files.

### 3. Dependency installation

Questions to ask:

- Are dependencies installed from lock files where possible?
- Are dev/test dependencies excluded from the final image?
- Are package manager caches cleaned up?
- Does the build depend on the internet at runtime, or only at build time?

Why it matters:

Dependency handling affects repeatability, image size, and security scanning results.

### 4. Copy behavior

Questions to ask:

- Does the Dockerfile copy only what is needed?
- Is it using `COPY . .` without a strong `.dockerignore`?
- Could secrets, Git files, test data, or local artifacts be copied into the image?
- Are files copied in an order that helps Docker layer caching?

Why it matters:

Careless copying can leak secrets, make images huge, and slow down builds.

### 5. Runtime user

Questions to ask:

- Does the container run as root?
- Is a non-root user created or provided by the base image?
- Do file permissions still work after switching to the non-root user?

Why it matters:

Running as non-root is a common security requirement. Many Kubernetes platforms enforce it with policy.

### 6. Configuration

Questions to ask:

- Is configuration injected through environment variables or mounted files?
- Are environment-specific values hardcoded into the image?
- Are secrets baked into the image?

Why it matters:

The same image should usually move through dev, QA, staging, and production. Environment differences should come from runtime configuration, not from rebuilding the image.

### 7. Ports

Questions to ask:

- What port does the app actually listen on?
- Does `EXPOSE` match the app's real port?
- Will the Kubernetes Service target the same port?

Why it matters:

Port mismatches are a common reason an app runs but cannot receive traffic.

### 8. Health checks

Questions to ask:

- Does the app provide a health endpoint?
- Is there a Dockerfile `HEALTHCHECK`, Kubernetes probes, or both?
- Are the health check timings reasonable?
- Does the health endpoint check the right level of health?

Why it matters:

Platforms need a reliable way to know whether an app is alive and ready for traffic.

### 9. Startup command

Questions to ask:

- What command starts the app?
- Is the command clear and explicit?
- Does the app run in the foreground?
- Does it handle shutdown signals properly?

Why it matters:

Containers are expected to run one main foreground process. If that process exits, the container exits.

### 10. Logging

Questions to ask:

- Does the app write logs to stdout/stderr?
- Is it writing logs only to files inside the container?
- Will Kubernetes or the logging agent be able to collect the logs?

Why it matters:

Container platforms expect logs to come from stdout/stderr so centralized logging can collect them.

### 11. Image size and attack surface

Questions to ask:

- How large is the final image?
- Does it contain shells, package managers, compilers, or tools that are not needed at runtime?
- Can it use a slimmer runtime image?

Why it matters:

Smaller images usually build faster, deploy faster, scan faster, and expose less unnecessary surface area.

### 12. Workplace standards

Questions to ask:

- Does this Dockerfile follow company base image standards?
- Does it satisfy security scanning requirements?
- Does it run as non-root if required?
- Does it use approved registries only?
- Does it avoid hardcoded secrets and environment-specific values?
- Does it produce an image compatible with the company's Kubernetes standards?

Why it matters:

In real workplaces, a Dockerfile is not just judged by whether it works. It must fit the platform standards so it can move safely through CI/CD and production controls.
