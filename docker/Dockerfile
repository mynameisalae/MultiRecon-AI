FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       nmap \
       whois \
       dnsutils \
       git \
       curl \
       perl \
    && rm -rf /var/lib/apt/lists/* \
    && git clone https://github.com/sullo/nikto.git /opt/nikto \
    && ln -s /opt/nikto/program/nikto.pl /usr/local/bin/nikto

WORKDIR /app

COPY pyproject.toml README.md ./
COPY multiRecon ./multiRecon
COPY multiRecon.py ./

RUN pip install --no-cache-dir .

ENTRYPOINT ["multirecon"]
