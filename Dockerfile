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

COPY . .
COPY --from=frontend-build /build/frontend/dist ./frontend/dist

# Rulăm ca utilizator fără drepturi de root
RUN useradd --create-home --uid 1000 santa && chown -R santa:santa /app
USER santa

EXPOSE 8000

CMD ["python", "start.py"]
