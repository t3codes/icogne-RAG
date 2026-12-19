FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir ".[api,database]"
EXPOSE 8000
CMD ["uvicorn", "icogne.api:create_app", "--factory", "--host", "0.0.0.0"]
