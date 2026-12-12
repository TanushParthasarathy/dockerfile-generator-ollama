# Dockerfile Generator using Ollama

A Python tool that generates a Dockerfile using a local LLM running with Ollama. No cloud API is used. The model runs completely on my local machine, so the project is private, free to run, and works offline after the model is downloaded.

## Overview

Writing a Dockerfile manually for every project takes time, and it is easy to miss best practices. This project uses a local open-weight model to generate a first version of a Dockerfile. The generated file is then reviewed, tested with `docker build`, and modified as per the real project requirements.

The main idea I learned from this project is simple: **never trust model output blindly. Generate it, test it, and fix it.**

## How the workflow runs

1. **Check the machine and choose a model** that fits the available RAM, VRAM, and GPU.
2. **Read the project context**, such as `requirements.txt` for Python, `package.json` for Node.js, or `go.mod` for Go.
3. **Send the context and prompt to Ollama** running locally at `http://localhost:11434`.
4. **The local model generates a Dockerfile** with a base image, working directory, dependency installation, source code copy, and start command.
5. **Test the Dockerfile** by running `docker build`.
6. **If the build fails**, send the error back to the model so it can fix the Dockerfile, then build again.
7. **Repeat and test for different languages**, such as Python, Node.js, and Go.

## Architecture and step-by-step explanation

### Step 1: Choose a model that fits your machine

<img width="546" height="296" alt="Pic-1" src="https://github.com/user-attachments/assets/bcfbe41c-ac90-4dd6-a8c7-b299a82062e7" />

Before running a local model, I first check my machine: RAM, VRAM, and GPU. A small model, for example a 7B-parameter model, fits easily on most laptops. A big 14B model in full precision may not fit and can make the machine slow.

The solution is a **quantized model**. Quantization means compressing the model, for example to 4-bit, so a bigger model uses much less memory. The trade-off is a small loss in quality, but it runs on normal hardware.

In this project I used `llama3.1:8b` with Ollama on a Windows laptop with 32 GB RAM.

Model size and quantization decide how much memory the model needs and how fast it runs.

### Step 2: Read the project files as context

<img width="832" height="464" alt="Pic-2" src="https://github.com/user-attachments/assets/241bc13b-2a63-4a31-a436-7f1996046bb8" />

A model can only generate a good Dockerfile if it knows about the project. So the tool looks for project files that describe the application and its dependencies:

- `requirements.txt` means a Python project and lists Python packages.
- `package.json` means a Node.js project and lists Node packages and scripts.
- `go.mod` means a Go project and lists Go modules.

A Python context step collects the files found in the project folder. This context is then used in the prompt, so the model is not guessing blindly.

As per my suggestion, better context gives better model output.

### Step 2 (continued): Send context to Ollama and generate the Dockerfile

<img width="896" height="430" alt="Pic-3" src="https://github.com/user-attachments/assets/10d37a2b-0906-4840-86a4-3f9b5e3e9dcf" />

The Python script sends the project context and the instruction "Write a Dockerfile" to Ollama running locally at `localhost:11434/api/generate`.

Ollama runs the code model on my own machine and returns a Dockerfile, for example:

```dockerfile
FROM python:slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

Each line has a job:

- `FROM python:slim` - start from a small Python base image.
- `WORKDIR /app` - set the working folder inside the container.
- `COPY requirements.txt .` - copy only the dependency file first, for better Docker layer caching.
- `RUN pip install -r requirements.txt` - install the Python packages.
- `COPY . .` - copy the application code.
- `CMD ["python", "app.py"]` - run the app when the container starts.

Ollama works like a local API server. My Python code sends a prompt and receives generated text, with no cloud and no API key.

### Step 3: Test with docker build and fix errors in a loop

<img width="649" height="461" alt="Pic-4" src="https://github.com/user-attachments/assets/2d5ebd27-0027-44ff-b564-e06adf2aa69e" />

Generated output is not always correct. The model may choose an old base image, a wrong port, or a wrong start command. So the generated Dockerfile must be tested:

```bash
docker build .
```

If the build fails, the error message is sent back to Ollama with the Dockerfile. The model fixes the file, and the build is tried again. This loop continues until the build succeeds or a human reviews the problem.

This feedback loop is the most important part. Generate, test, read the error, fix, and test again. This is how AI output becomes reliable.

The script tries a maximum of three attempts. If the build still fails after three attempts, it stops and manual intervention is needed to review and fix the Dockerfile. 

### Step 4: Test the same tool for Python, Node.js, and Go

<img width="865" height="463" alt="Pic-5" src="https://github.com/user-attachments/assets/916fa15f-59eb-4736-8aed-70860fab1e27" />

The same generator flow is tested for different programming languages. Only the context file and base image change:

- Python: `requirements.txt`, base image `python:slim`
- Node.js: `package.json`, base image `node:lts-slim`
- Go: `go.mod`, base image `golang:alpine`

Each generated Dockerfile is tested with `docker build` before it is accepted.

Important takeaway:  one prompt-based tool can support many languages, as long as the context and best-practice rules are clear for each language.

## Basic requirements to run this project

### Hardware

- A laptop or desktop with at least 16 GB RAM recommended.
- Enough free disk space for the model. `llama3.1:8b` is about 4.9 GB.
- GPU is optional. The model can run on CPU, but it will be slower and will use more battery. Keep the laptop plugged in while running the model.

### Software

- Windows, macOS, or Linux
- Python 3.10 or above. I used Python 3.14.
- Docker Desktop, installed and running
- Ollama, installed and running
- Git, to clone this repository

### Model

- `llama3.1:8b`, downloaded through Ollama

## How to implement and run it

### 1. Clone the repository

```bash
git clone https://github.com/TanushParthasarathy/dockerfile-generator-ollama.git
cd dockerfile-generator-ollama
```

### 2. Install Ollama and pull the model

Download Ollama from https://ollama.com, install it, then run:

```bash
ollama --version
ollama pull llama3.1:8b
ollama list
```

`ollama list` shows downloaded models. `ollama ps` shows the model currently loaded in RAM. A downloaded model does not use CPU or battery. Only a running model does.

### 3. Check Docker is running

Start Docker Desktop first, wait until the engine is running, then:

```bash
docker --version
docker run hello-world
```

If you see "Hello from Docker!", Docker is ready.

### 4. Create a virtual environment and install dependencies

A virtual environment is a separate Python box for this project only.

Windows PowerShell:

```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\activate
pip install -r requirements.txt
```

Linux / macOS:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

The `requirements.txt` contains the `ollama` Python library, which my script uses to talk to the local Ollama server.

### 5. Run the generator

```bash
python generate_dockerfile.py
```

The script asks:

The script asks:

    Enter project folder path (press Enter for current folder):

Press Enter to use the current folder. The script reads project context files, sends them to Ollama, saves the generated Dockerfile, runs docker build, and if the build fails, sends the error back to the model to fix it.

### 6. Review and test the generated Dockerfile

Save the generated output as `Dockerfile` in your application folder, review it, and test it:

```bash
docker build -t my-app .
docker run my-app
```

Modify the base image version, port, and start command as per your real application requirements before using it.

### 7. Stop the model when finished

```bash
ollama ps
ollama stop llama3.1:8b
```

This unloads the model from RAM and saves battery.

## Project structure

```text
dockerfile-generator-ollama/
|-- generate_dockerfile.py
|-- requirements.txt
|-- README.md
|-- .gitignore
`-- images/
    |-- Pic-1.png
    |-- Pic-2.png
    |-- Pic-3.png
    |-- Pic-4.png
    `-- Pic-5.png
```

## Tech stack

- Python
- Ollama
- Llama 3.1 8B local open-weight model
- Docker

## Key Takeaways:

- Running an open-weight LLM locally with Ollama, with no cloud API.
- How model size and quantization affect memory, speed, and battery usage.
- Downloaded model vs running model: only a running model uses RAM and CPU.
- Sending prompts to a local model from Python through the Ollama API.
- Why project context, such as `requirements.txt` or `package.json`, improves generated output.
- Dockerfile basics: base image, layers, layer caching, working directory, and `CMD`.
- Why generated output must be reviewed, tested with `docker build`, and fixed using the error feedback loop.
- Python virtual environments and fixing the PowerShell execution policy issue on Windows.
- Publishing a project to GitHub with README, screenshots, and `.gitignore`.

## Limitations

- The model can generate an old base image, a wrong port, or a wrong start command. Human review is required.
- A local 8B model is weaker than large cloud models for hard problems.
- Running the model locally uses CPU/GPU, RAM, and battery. A plugged-in laptop is recommended.
