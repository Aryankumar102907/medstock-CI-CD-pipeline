# Start from official Python 3.11 slim image
# "slim" means minimal OS — smaller image size, faster deploys
FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# Copy requirements first — before your code
# Why? Docker caches each step. If requirements didn't change,
# Docker skips reinstalling them even if your code changed.
# This makes rebuilds much faster.
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the rest of your code
COPY app/ ./app/

# Tell Docker this container listens on port 8080
# GCP Cloud Run expects port 8080 by default
EXPOSE 8080

# Command to run when container starts
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]