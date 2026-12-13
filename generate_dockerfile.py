import os
import subprocess
import ollama
from pathlib import Path

MODEL = "llama3.1:8b"
MAX_ATTEMPTS = 3

CONTEXT_FILES = ["requirements.txt", "package.json", "go.mod", "pom.xml", "build.gradle"]

PROMPT = """
ONLY generate an ideal Dockerfile with best practices. Do not provide any description.
Use this real project context:
{context}

Include:
- Base image
- Installing dependencies
- Setting working directory
- Adding source code
- Running the application

Security and quality rules:
- Use a current base image version, for example python:3.12-slim
- Copy only the files needed. Never use COPY . . for the whole project
- For pip, use: pip install --no-cache-dir --only-binary :all: -r requirements.txt
- Create and use a non-root user
- Use the real application file name from the project context for CMD
- Do not add EXPOSE unless the project is a web server with a known port
"""

FIX_PROMPT = """
ONLY generate a corrected Dockerfile. Do not provide any description.

Project context:
{context}

Current Dockerfile:
{dockerfile}

Docker build error:
{error}

Fix the Dockerfile so the build succeeds.

Security and quality rules:
- Use a current base image version, for example python:3.12-slim
- Copy only the files needed. Never use COPY . . for the whole project
- For pip, use: pip install --no-cache-dir --only-binary :all: -r requirements.txt
- Create and use a non-root user
- Use the real application file name from the project context for CMD
- Do not add EXPOSE unless the project is a web server with a known port
"""

def validate_project_path(user_input):
    """Return a safe absolute project folder path, or stop with a clear error.

    The folder must exist and must be inside the current working folder.
    This blocks path traversal such as ../../etc and stops a path starting
    with '-' from being treated as a docker command option.
    """
    base = Path.cwd().resolve()
    candidate = (base / user_input).resolve() if not Path(user_input).is_absolute() else Path(user_input).resolve()
    if candidate != base and base not in candidate.parents:
        raise ValueError("Project folder must be inside the current folder.")
    if not candidate.is_dir():
        raise ValueError(f"Project folder does not exist: {candidate}")
    return str(candidate)


def read_project_context(project_path):
    """Read dependency files from the project folder and return them as text."""
    context_parts = []
    for file_name in CONTEXT_FILES:
        file_path = os.path.join(project_path, file_name)
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            context_parts.append(f"File: {file_name}\n{content}")
            print(f"Found context file: {file_name}")
    return "\n\n".join(context_parts)

def list_project_files(project_path):
    """List files in the project folder so the model knows real file names."""
    files = []
    for name in sorted(os.listdir(project_path)):
        if name in ("venv", ".git", "__pycache__", "images"):
            continue
        files.append(name)
    return "Project files:\n" + "\n".join(files)

def clean_dockerfile(text):
    """Remove Markdown code fences if the model adds them."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    return text.strip() + "\n"

def ask_model(prompt):
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return clean_dockerfile(response["message"]["content"])

def save_dockerfile(project_path, dockerfile):
    output_path = os.path.join(project_path, "Dockerfile")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(dockerfile)
    print(f"Saved to: {output_path}")
    return output_path

def docker_build(project_path):
    """Run docker build. Return (success, output)."""
    print("\nRunning docker build...")
    result = subprocess.run(
        ["docker", "build", "-t", "ai-generated-app", project_path],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    output = (result.stdout or "") + "\n" + (result.stderr or "")
    print(output)
    return result.returncode == 0, output

if __name__ == "__main__":
    raw_path = input("Enter project folder path (press Enter for current folder): ").strip() or "."
    try:
        project_path = validate_project_path(raw_path)
    except ValueError as error:
        print(f"Error: {error}")
        raise SystemExit(1)
    context = list_project_files(project_path) + "\n\n" + read_project_context(project_path)
    if "File:" not in context:
        language = input("No context file found. Enter the programming language: ")
        context = context + f"\n\nProgramming language: {language}"

    dockerfile = ask_model(PROMPT.format(context=context))
    print("\nGenerated Dockerfile:\n")
    print(dockerfile)
    save_dockerfile(project_path, dockerfile)

    for attempt in range(1, MAX_ATTEMPTS + 1):
        success, build_output = docker_build(project_path)
        if success:
            print(f"Docker build succeeded on attempt {attempt}.")
            break

        print(f"Docker build failed on attempt {attempt}.")
        if attempt == MAX_ATTEMPTS:
            print("Reached maximum attempts. Please review the Dockerfile manually.")
            break

        print("Sending error to the model to fix the Dockerfile...")
        dockerfile = ask_model(FIX_PROMPT.format(
            context=context,
            dockerfile=dockerfile,
            error=build_output[-3000:],
        ))
        print("\nFixed Dockerfile:\n")
        print(dockerfile)
        save_dockerfile(project_path, dockerfile)
