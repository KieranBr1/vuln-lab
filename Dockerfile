FROM python:3.12-slim

WORKDIR /srv

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home labuser
COPY --chown=labuser:labuser app ./app
COPY --chown=labuser:labuser app_secure ./app_secure
USER labuser

EXPOSE 5000 5001
