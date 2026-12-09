FROM node:22-bookworm-slim AS frontend-build

WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build
# Variante comprimate, făcute o singură dată: serverul le trimite gata, fără să consume procesor.
RUN find dist -type f \( -name '*.js' -o -name '*.css' -o -name '*.svg' -o -name '*.html' -o -name '*.json' \) -size +1k -exec gzip -9 -k {} \;

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Rulăm ca utilizator fără drepturi de root. Fișierele sunt copiate direct ca ale lui
# (un chown -R după copiere ar dubla mărimea imaginii).
RUN useradd --create-home --uid 1000 santa
COPY --chown=santa:santa . .
COPY --chown=santa:santa --from=frontend-build /build/frontend/dist ./frontend/dist
USER santa

# Versiunea (ex. 1.0.0), dată de deploy/release.sh; se vede la /health.
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
LABEL org.opencontainers.image.version=$APP_VERSION

EXPOSE 8000

CMD ["python", "start.py"]
