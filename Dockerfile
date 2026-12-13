FROM python:3.12-slim

# Set working directory to /app
WORKDIR /app

# Install dependencies
COPY requirements.lock .
RUN pip install --no-cache-dir --only-binary :all: --require-hashes -r requirements.lock

# Set non-root user
USER 1000

# Copy source code
COPY generate_dockerfile.py /app/

# Run the application
CMD ["python", "generate_dockerfile.py"]
