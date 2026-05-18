# Lab 1 — Containers with Routewise

## Goal

Package `apps/routewise` into a container image so it can run consistently on any machine with a container runtime.

## The mental model

```text
source code  --build-->  image  --run-->  container
```

- **Source code** is the project we edit.
- An **image** is a packaged blueprint containing the runtime, files, and startup instructions.
- A **container** is a running instance of that image.

If a virtual machine is like shipping an entire furnished apartment building, a container image is more like shipping one carefully packed apartment unit with exactly what it needs.

## Why containers matter in DevOps

Containers reduce the gap between:

- “it works on my machine”
- “it works in test”
- “it works in production”

They give teams a repeatable unit to:

- build
- scan
- store
- deploy
- roll back

That repeatable unit becomes the foundation for Kubernetes, Helm, CI pipelines, and release workflows later in this portfolio.

## Files added in this lab

### `apps/routewise/Dockerfile`

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY app.py ./
COPY public ./public

ENV PORT=3000

EXPOSE 3000

CMD ["python", "app.py"]
```

What each line means:

- `FROM python:3.13-slim`
  - Start from a small image that already includes Python.
- `WORKDIR /app`
  - Treat `/app` as the working folder inside the image.
- `COPY app.py ./`
  - Copy the backend file into the image.
- `COPY public ./public`
  - Copy the frontend assets into the image.
- `ENV PORT=3000`
  - Set a default port inside the image.
- `EXPOSE 3000`
  - Document that the app listens on port `3000`.
- `CMD ["python", "app.py"]`
  - Tell the container what to run when it starts.

### `apps/routewise/.dockerignore`

```text
.env
__pycache__/
*.pyc
```

Why it exists:

- `.env` may contain secrets and should not be baked into the image.
- cache files make builds noisier without helping the app run.

## Important distinction

`EXPOSE 3000` does **not** publish the app to your laptop by itself.

It only documents the port inside the image.

When running the container, we will still need to map:

```text
host port 3000  --->  container port 3000
```

## Practical steps

### 1. Build the image

Concept first:

Building turns the recipe into an actual reusable image. Think of it as producing the artifact we can later run locally, push to a registry, or deploy through Kubernetes.

Command:

```bash
docker build -t routewise:lab1 apps/routewise
```

### 2. Run the container

Concept first:

Running creates a live container from the image. The `-p` flag connects a port on your laptop to the port where the app listens inside the container.

Command:

```bash
docker run --rm -p 3000:3000 --name routewise-lab1 routewise:lab1
```

### 3. Open the app

Concept first:

The browser is still talking to `localhost:3000`, but the process answering that request now lives inside the container rather than directly on your machine.

Open:

```text
http://localhost:3000
```

## Checkpoints

- Can explain the difference between an image and a container
- Can explain why `.dockerignore` matters
- Can explain why `EXPOSE` and `-p` are not the same thing
- Can build and run Routewise as a container

## Reflection

The first container version is intentionally simple. Later labs will improve it by asking sharper production questions:

- How large is the image?
- What user does the process run as?
- How should health checks work?
- What belongs in the image versus in runtime configuration?

