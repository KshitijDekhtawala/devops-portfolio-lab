# Routewise Kubernetes Manifests

This folder contains plain Kubernetes YAML for Routewise.

Use these files to learn the raw Kubernetes objects before Helm templates make them reusable.

## Layer map

```text
container image
  -> Deployment
  -> Pods
  -> Service
  -> Ingress
  -> user traffic
```

## Files

- `namespace.yaml` creates an isolated Kubernetes namespace for the app.
- `configmap.yaml` stores non-secret runtime configuration.
- `secret.example.yaml` shows the shape of secrets without committing real values.
- `deployment.yaml` tells Kubernetes how to run Routewise.
- `service.yaml` gives the Pods a stable internal address.
- `ingress.yaml` describes external HTTP routing.
- `kustomization.yaml` lets the folder be applied as a unit with `kubectl apply -k`.

## Example commands

From the repo root:

```bash
kubectl apply -k k8s/routewise
```

Check what Kubernetes created:

```bash
kubectl get all -n routewise
```

Port-forward for a local test without Ingress:

```bash
kubectl port-forward -n routewise service/routewise 3000:80
```

Then open:

```text
http://localhost:3000
```

