FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir flask werkzeug
COPY . /app
RUN mkdir -p /app/Uploads && chmod 777 /app/Uploads
EXPOSE 5000
ENV FLASK_APP=app.py
CMD ["python", "app.py"]
