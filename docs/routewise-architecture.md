# Routewise Reference Architecture

Routewise is the reference app for the DevOps portfolio.

The goal is not to make the app complicated. The goal is to show how a small app moves through the same infrastructure layers a real production service would use.

## End-to-end path

```text
developer
  -> GitHub pull request
  -> GitHub Actions image build
  -> container registry
  -> Kubernetes Deployment
  -> Pods
  -> Kubernetes Service
  -> Ingress Controller
  -> cloud Load Balancer
  -> DNS
  -> user
```

## Layer diagram

```mermaid
flowchart TD
    User["User / Browser"]
    DNS["DNS<br/>routewise.example.com"]
    LB["Cloud Load Balancer<br/>Azure LB or App Gateway"]
    Ingress["Ingress Controller<br/>NGINX or cloud ingress"]
    Rule["Ingress<br/>host/path routing rule"]
    Service["Service<br/>stable internal address"]
    Deploy["Deployment<br/>desired app state"]
    PodA["Pod<br/>Routewise container"]
    PodB["Pod<br/>Routewise container"]
    Image["Container Image<br/>GHCR / ACR"]
    Code["Routewise source code"]

    User --> DNS --> LB --> Ingress --> Rule --> Service
    Service --> PodA
    Service --> PodB
    Deploy --> PodA
    Deploy --> PodB
    Image --> PodA
    Image --> PodB
    Code --> Image
```

## What each layer proves

### Application

Routewise is a small Python web app. It has:

- static frontend files
- a Python backend
- demo mode without API credentials
- optional live mode with Amadeus credentials
- `/api/health` for platform health checks

### Container image

The Dockerfile packages Routewise into a repeatable artifact.

It demonstrates:

- choosing a base image
- copying only required runtime files
- setting runtime defaults
- running as a non-root user
- adding a container health check

### Registry

GitHub Actions builds the image and can publish it to GitHub Container Registry.

The image path is:

```text
ghcr.io/kshitijdekhtawala/devops-portfolio-lab/routewise
```

### Kubernetes

The plain Kubernetes manifests show the raw platform objects:

- Namespace
- ConfigMap
- Deployment
- Service
- Ingress

These files are intentionally direct and readable.

### Helm

The Helm chart turns the Kubernetes YAML into a reusable package.

It demonstrates:

- values-driven configuration
- image tag overrides
- optional secrets
- optional autoscaling
- repeatable installs across environments

### GitHub Actions

The build workflow validates that the container can be built automatically.

It demonstrates:

- CI trigger paths
- Buildx
- metadata-based image tags
- GHCR login
- build cache
- pull request build without pushing
- main branch build with pushing

The AKS deploy workflow is manual and uses Helm to install or upgrade the app.

It demonstrates:

- GitHub to Azure OIDC authentication
- AKS context setup
- Helm-based deployment
- image tag selection at deploy time
- hostname selection at deploy time

## Why Istio is not added yet

Istio is intentionally not part of the first Routewise deployment.

Reason:

Routewise is currently one service. A service mesh becomes valuable when there are multiple services and the platform needs deeper control over service-to-service traffic.

Istio will make more sense later when the portfolio has:

- multiple services
- canary releases
- mutual TLS
- request tracing
- traffic splitting
- service-to-service authorization

For now, Ingress plus Kubernetes Service is the right level of complexity.

## Current Routewise deployment options

### Local container

```bash
docker build -t routewise:lab1 apps/routewise
docker run --rm -p 3000:3000 --name routewise-lab1 routewise:lab1
```

### Plain Kubernetes

```bash
kubectl apply -k k8s/routewise
kubectl port-forward -n routewise service/routewise 3000:80
```

### Helm

```bash
helm upgrade --install routewise charts/routewise --namespace routewise --create-namespace
kubectl port-forward -n routewise service/routewise 3000:80
```

## Next production questions

- Should the image be pushed to GHCR or Azure Container Registry?
- Which ingress controller should AKS use?
- Should TLS be handled by cert-manager, Azure Application Gateway, or another component?
- What monitoring stack should collect logs and metrics?
- What should the first alert be?
