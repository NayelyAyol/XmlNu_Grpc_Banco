#imagen de python en la ultima version
FROM python:latest

#Copia el archivo al contenedor, el segundo argumento es para poner la ubicacion 
COPY server.py .

#Para ejecutar comandos (Nota: xmlrpc ya viene instalado de forma nativa en Python, no requiere pip)

#Puerto en el que trabaja la aplicacion
EXPOSE 9000

#Ejecuta el comadno de la aplicacion
CMD ["python", "server.py"]