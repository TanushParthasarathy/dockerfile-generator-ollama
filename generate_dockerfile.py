import os
import ollama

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

def clean_dockerfile(text):
    """Remove Markdown code fences if the model adds them."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:]  # remove first ``` line
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]  # remove last ``` line
        text = "\n".join(lines)
    return text.strip() + "\n"

def generate_dockerfile(project_path):
    context = read_project_context(project_path)
    if not context:
        language = input("No context file found. Enter the programming language: ")
        context = f"Programming language: {language}"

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
