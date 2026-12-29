FROM python:3.12-slim AS preview
RUN apt-get update && apt-get install -y --no-install-recommends fonts-dejavu-core
RUN pip install --no-cache-dir Pillow==12.2.0 imageio-ffmpeg==0.6.0
COPY make_preview.py .
RUN python make_preview.py

FROM python:3.12-alpine3.23@sha256:9a7b46da82fe49a9118e0aa7e35ac3b831aa53ad4f4ebf3e16654732bc958a62 AS runtime
RUN apk upgrade --no-cache
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip check && pip uninstall -y pip
COPY . .
COPY --from=preview /sample.webm /app/sample.webm
USER 10001
CMD ["uvicorn","studio:api","--host","0.0.0.0","--no-access-log","--no-server-header"]
