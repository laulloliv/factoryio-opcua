FROM python:3.11-slim
WORKDIR /code

RUN apt-get update && \
    apt-get install -y --no-install-recommends openssl ca-certificates && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

COPY . .

EXPOSE 4840
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["python", "-u", "main.py"]
