FROM python:3.11-slim
WORKDIR /app
COPY relay.py .
ENV DATA_PORT=4059
ENV CTRL_PORT=4060
EXPOSE 4059 4060
CMD ["python", "relay.py"]
