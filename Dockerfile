# Stage 1: build the web page. Node is needed only for this.
FROM node:26-slim AS page
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web/ ./
RUN npm run build

# Stage 2: the server. It only reads the Java files, so Java and Maven are not needed.
FROM python:3.12-slim
WORKDIR /app
COPY api/requirements.txt api/
COPY engine/requirements.txt engine/
RUN pip install --no-cache-dir -r api/requirements.txt

COPY api/ api/
COPY engine/ engine/
COPY demo-app/src/ demo-app/src/
COPY --from=page /web/dist/ web/dist/

# A public server should not run as root.
USER nobody

# Render says which port to use in PORT; "exec" lets the server receive the stop signal.
CMD ["sh", "-c", "exec uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
