# \# Dockerfile Generator using Ollama

# 

# A Python tool that generates a Dockerfile using a local LLM running with Ollama.

# No cloud API is used. The model runs completely on my local machine.

# 
<img width="1092" height="591" alt="image" src="https://github.com/user-attachments/assets/4bb3890f-ef37-4730-a040-015d49b9de8d" />

# \## How it works

# 1\. User enters a programming language, for example: python

# 2\. Python script sends a prompt to Ollama running locally

# 3\. Local model llama3.1:8b generates a Dockerfile with best practices

# 4\. The generated Dockerfile is printed in the terminal

# 

# \## Tech stack

# \- Python

# \- Ollama

# \- Llama 3.1 8B local model

# \- Docker

# 

# \## How to run

# Install Ollama, then pull the model:

# 

# &#x20;   ollama pull llama3.1:8b

# 

# Create virtual environment and install dependencies:

# 

# &#x20;   python -m venv venv

# &#x20;   .\\venv\\Scripts\\activate

# &#x20;   pip install -r requirements.txt

# 

# Run the project:

# 

# &#x20;   python generate\_dockerfile.py

# 

# Enter the programming language when asked, for example: python

# 

# \## Workflow images as shown below:

# 

