import os
<<<<<<< HEAD
import ollama

=======
import subprocess
import ollama

MODEL = "llama3.1:8b"
MAX_ATTEMPTS = 3

>>>>>>> bc06247 (Add project context reading and docker build fix loop)
# Files that describe a project and its dependencies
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
"""

<<<<<<< HEAD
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

=======
FIX_PROMPT = """
ONLY generate a corrected Dockerfile. Do not provide any description.

Project context:
{context}

Current Dockerfile:
{dockerfile}

Docker build error:
{error}

Fix the Dockerfile so the build succeeds.
"""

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

>>>>>>> bc06247 (Add project context reading and docker build fix loop)
def clean_dockerfile(text):
    """Remove Markdown code fences if the model adds them."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
<<<<<<< HEAD
        lines = lines[1:]  # remove first ``` line
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]  # remove last ``` line
        text = "\n".join(lines)
    return text.strip() + "\n"

def generate_dockerfile(project_path):
=======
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
    output = result.stdout + "\n" + result.stderr
    print(output)
    return result.returncode == 0, output

if __name__ == "__main__":
    project_path = input("Enter project folder path (press Enter for current folder): ").strip() or "."

>>>>>>> bc06247 (Add project context reading and docker build fix loop)
    context = read_project_context(project_path)
    if not context:
        language = input("No context file found. Enter the programming language: ")
        context = f"Programming language: {language}"

<<<<<<< HEAD
    response = ollama.chat(
        model="llama3.1:8b",
        messages=[{"role": "user", "content": PROMPT.format(context=context)}],
    )
    return clean_dockerfile(response["message"]["content"])

if __name__ == "__main__":
    project_path = input("Enter project folder path (press Enter for current folder): ").strip() or "."
    dockerfile = generate_dockerfile(project_path)
    print("\nGenerated Dockerfile:\n")
    print(dockerfile)

    output_path = os.path.join(project_path, "Dockerfile")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(dockerfile)
    print(f"Saved to: {output_path}")
=======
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
>>>>>>> bc06247 (Add project context reading and docker build fix loop)
