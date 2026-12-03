FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

# Instalar ffmpeg (audio OGG para navegador) y socat (puente hacia localhost)
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg socat \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY block_trafick.py record.txt ./
COPY Media ./Media

# Convertir audio a OGG y preparar main.py para pygbag
RUN ffmpeg -y -i Media/musica.mp3 -c:a libvorbis -q:a 4 Media/musica.ogg \
    && rm -f Media/musica.mp3 \
    && cp block_trafick.py main.py

EXPOSE 8080

CMD ["sh", "-c", "socat TCP-LISTEN:8080,bind=0.0.0.0,fork,reuseaddr TCP:127.0.0.1:8000 & exec python -m pygbag --no_opt --bind localhost --port 8000 ."]
