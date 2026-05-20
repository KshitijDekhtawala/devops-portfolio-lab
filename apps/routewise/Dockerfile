FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=3000

COPY app.py ./
COPY public ./public

RUN adduser --disabled-password --gecos "" routewise \
    && chown -R routewise:routewise /app

USER routewise

EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:3000/api/health', timeout=2).read()"

CMD ["python", "app.py"]
