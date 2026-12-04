# Vefer Gestão – imagem única: Angular compilado + API Django servidos pelo Gunicorn

# 1) Compila a interface Angular
FROM node:22-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npx ng build

# 2) Backend Python com a interface compilada
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FRONTEND_DIST=/app/frontend_dist
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY --from=frontend /app/frontend/dist/frontend/browser /app/frontend_dist
RUN DJANGO_SECRET_KEY=somente-para-o-build python manage.py collectstatic --noinput

EXPOSE 8000
# A cada início: aplica migrações, prepara o usuário do sócio e sobe o servidor
CMD python manage.py migrate --noinput && \
    python manage.py preparar_ambiente && \
    gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2 --timeout 60
