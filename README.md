# Descargador de videos con Flask

Aplicacion web en Flask para descargar videos desde:
- YouTube
- Instagram
- TikTok
- Facebook
- LinkedIn

Usa `yt-dlp` para extraer y descargar el contenido.

## Ejecucion local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app run --host 0.0.0.0 --port 5000
```

Abrir en navegador:
- http://localhost:5000

## Docker

### Dockerfile

```bash
docker build -f Dockerfile -t video-downloader:base .
docker run --rm -p 8080:8080 video-downloader:base
```

### Dockerfile.optimizado

```bash
docker build -f Dockerfile.optimizado -t video-downloader:opt .
docker run --rm -p 8090:8090 video-downloader:opt
```

### Dockerfile.multistage

```bash
docker build -f Dockerfile.multistage -t video-downloader:ms .
docker run --rm -p 8085:8085 video-downloader:ms
```

Comandos para verificar:

```bash
docker build -f Dockerfile -t video-downloader:base .
docker build -f Dockerfile.optimizado -t video-downloader:opt .
docker build -f Dockerfile.multistage -t video-downloader:ms .
docker image ls | grep video-downloader
```

