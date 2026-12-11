FROM mcr.microsoft.com/playwright/python:v1.64.1-noble
WORKDIR /app
RUN pip install --no-cache-dir playwright==1.64.1
COPY app.py .
USER pwuser
ENV PYTHONUNBUFFERED=1
CMD ["python", "app.py"]
