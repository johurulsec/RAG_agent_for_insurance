FROM python:3.12-slim

WORKDIR /app

# Install uv
RUN pip install uv

# Copy project files
COPY . .

# Install dependencies
RUN uv sync

# Set python path
ENV PYTHONPATH=/app/backend

# Expose ports
EXPOSE 8000
EXPOSE 8001

# Default command (can be overridden)
CMD ["uv", "run", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
