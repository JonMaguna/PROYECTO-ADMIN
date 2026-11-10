FROM python:3.12-slim

WORKDIR /app

RUN mkdir -p /logs

COPY servidor_logger.py .

ENV PYTHONUNBUFFERED=1

EXPOSE 9000/udp

CMD ["python", "servidor_logger.py"]
