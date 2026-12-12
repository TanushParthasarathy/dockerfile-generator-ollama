# Use an official Python base image
FROM python:3.12-slim

# Set the working directory to /app
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --only-binary :all: -r requirements.txt

# Copy the application code
COPY generate_dockerfile.py .

# Create a user and run as that user
RUN useradd --create-home appuser
USER appuser

# Run the command to start the application
CMD ["python", "generate_dockerfile.py"]