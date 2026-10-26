# syntax=docker/dockerfile:1

# Use a slim Python image
FROM python:3.11-slim

# Set a non‑root user for security
RUN useradd -m appuser && mkdir -p /app && chown appuser:appuser /app
USER appuser
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire project
COPY . .

# Expose Streamlit default port
EXPOSE 8501

# Run the Streamlit app
CMD ["streamlit", "run", "frontend/app.py", "--server.port", "8501", "--server.headless", "true"]
