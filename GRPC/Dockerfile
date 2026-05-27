FROM python:latest

WORKDIR /app

# INSTALACIÓN CRÍTICA: Librerías gRPC y la librería Requests para hablar con Flask
RUN pip install --no-cache-dir grpcio grpcio-tools requests

# Copiamos todos los códigos y archivos compilados del proto
COPY . .

EXPOSE 5000

CMD ["python", "server.py"]