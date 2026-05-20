# Routewise AKS Runbook

This runbook shows how Routewise fits into Azure Kubernetes Service.

It is intentionally written as a learning guide, not just a command dump.

## Target architecture

```text
GitHub
  -> GitHub Actions
  -> GitHub Container Registry
  -> AKS
  -> Ingress Controller
  -> Azure Load Balancer / Application Gateway
  -> DNS
  -> User
```

## What must exist before deployment

### 1. Container registry image

Routewise needs a published image.

The CI workflow builds:

```text
ghcr.io/kshitijdekhtawala/devops-portfolio-lab/routewise
```

### 2. AKS cluster

AKS is Azure's managed Kubernetes service.

Kubernetes is the orchestration system. AKS is the Azure-hosted place where that system runs.

### 3. Ingress controller

The Kubernetes `Ingress` object is only a rule.

An Ingress Controller is the component that actually receives traffic and applies that rule.

Common AKS choices:

- NGINX Ingress Controller
- Azure Application Gateway Ingress Controller
- Istio Ingress Gateway, later

### 4. GitHub to Azure authentication

The deploy workflow uses GitHub OIDC with `azure/login`.

That means GitHub receives a short-lived identity token instead of storing a long-lived Azure password.

Required GitHub secrets:

```text
AZURE_CLIENT_ID
AZURE_TENANT_ID
AZURE_SUBSCRIPTION_ID
```

Required GitHub variables:

```text
AZURE_RESOURCE_GROUP
AKS_CLUSTER_NAME
```

## Deploy manually from your machine

Concept:

Manual deployment is useful while learning because it lets you see what each tool does.

```bash
helm upgrade --install routewise charts/routewise \
  --namespace routewise \
  --create-namespace \
  --set image.repository=ghcr.io/kshitijdekhtawala/devops-portfolio-lab/routewise \
  --set image.tag=latest \
  --set ingress.hosts[0].host=routewise.example.com
```

## Deploy from GitHub Actions

Concept:

The deploy workflow turns deployment into a repeatable operation.

Workflow:

```text
.github/workflows/routewise-aks-deploy.yml
```

It is manual on purpose. You choose:

- image tag
- hostname

That makes the deployment explicit while the portfolio is still in learning mode.

## Verify after deploy

```bash
kubectl get pods -n routewise
kubectl get service -n routewise
kubectl get ingress -n routewise
```

Check rollout:

```bash
kubectl rollout status deployment/routewise -n routewise
```

If Ingress is not ready yet, test through port-forward:

```bash
kubectl port-forward -n routewise service/routewise 3000:80
```

Open:

```text
http://localhost:3000/api/health
```

## Troubleshooting map

### Pods are not starting

Check:

```bash
kubectl describe pod -n routewise
kubectl logs -n routewise deployment/routewise
```

Likely causes:

- image cannot be pulled
- wrong image tag
- app crashed on startup

### Service works but Ingress does not

Check:

```bash
kubectl get ingress -n routewise
kubectl describe ingress routewise -n routewise
```

Likely causes:

- ingress controller is not installed
- wrong ingress class
- DNS does not point to the load balancer

### Health checks fail

Check:

```bash
kubectl describe deployment routewise -n routewise
kubectl logs -n routewise deployment/routewise
```

The probes call:

```text
/api/health
```

## Why this runbook matters

This is the bridge between "I wrote Kubernetes YAML" and "I can operate an app on a cloud Kubernetes platform."

