FROM python:3.11-slim

WORKDIR /app

# Install basic dependencies
RUN pip install --no-cache-dir langgraph langchain-openai mcp pydantic docker

# Copy local code
COPY . /app

# Ensure Uploads directory exists internally
RUN mkdir -p /app/Uploads

CMD ["python", "main.py"]
