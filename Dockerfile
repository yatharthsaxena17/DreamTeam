# Use the official Python image
FROM python:3.10-slim

# Set the working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file
COPY requirements.txt .

# Install Python dependencies
# Note: We include the specific ADK library here
RUN pip3 install -r requirements.txt
RUN pip3 install google-adk streamlit google-generativeai

# Copy the application code
COPY app.py .

# Expose the port Streamlit runs on
EXPOSE 8080

# Healthcheck for Cloud Run
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Run the application
# We bind to 0.0.0.0 for Cloud Run compatibility
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8080", "--server.address=0.0.0.0"]
