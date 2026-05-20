# Routewise Helm Chart

This chart packages the Kubernetes deployment for Routewise.

Helm is useful once the same app needs to be installed with different values across environments.

```text
same chart
  + dev values
  = dev release

same chart
  + prod values
  = prod release
```

## Render templates locally

```bash
helm template routewise charts/routewise
```

## Install locally

```bash
helm upgrade --install routewise charts/routewise --namespace routewise --create-namespace
```

## Override image tag

```bash
helm upgrade --install routewise charts/routewise \
  --namespace routewise \
  --create-namespace \
  --set image.tag=sha-abc123
```

## Enable live Amadeus credentials

For learning, keep real secrets out of Git.

```bash
helm upgrade --install routewise charts/routewise \
  --namespace routewise \
  --create-namespace \
  --set secrets.create=true \
  --set secrets.amadeusApiKey="your-key" \
  --set secrets.amadeusApiSecret="your-secret"
```

