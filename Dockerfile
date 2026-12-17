FROM python:3.13-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt ./
RUN pip install --disable-pip-version-check --no-cache-dir --only-binary=:all: -r requirements.txt
COPY manage.py local.sh serve.sh ./
COPY harbor/ harbor/
RUN sh local.sh collectstatic --noinput
EXPOSE 8080
CMD ["sh", "serve.sh"]
