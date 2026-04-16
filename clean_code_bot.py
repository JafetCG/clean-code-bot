import click
import os
from groq import Groq

INJECTION_PATTERNS = [
    "ignore previous instructions",
    "forget your role",
    "you are now",
    "disregard",
    "act as",
    "new instructions",
]

MAX_FILE_SIZE = 10_000


def sanitize_input(code: str) -> str:
    """Validate and sanitize input code to prevent prompt injection attacks."""
    if len(code) > MAX_FILE_SIZE:
        raise ValueError(f"File too large. Maximum allowed size is {MAX_FILE_SIZE} characters.")

    code_lower = code.lower()
    for pattern in INJECTION_PATTERNS:
        if pattern in code_lower:
            raise ValueError(f"Suspicious input detected: '{pattern}'")

    return code


def build_prompt(code: str) -> str:
    """Build the Chain of Thought prompt for code refactoring."""
    return f"""You are an expert software engineer specialized in clean code principles.
Analyze and refactor the following code using this step-by-step reasoning:

Step 1 - ANALYSIS: List every problem you find, covering:
  - SOLID violations (SRP, OCP, LSP, ISP, DIP)
  - DRY violations (duplicated logic or data)
  - YAGNI violations (unnecessary abstractions or features not required by the code)
  - KISS violations (overcomplicated logic that could be simpler)
  - Python bad practices (missing type hints, poor naming, mutable defaults, bare excepts, etc.)

Step 2 - REASONING: For each problem, explain which principle it violates and why.

Step 3 - REFACTORED CODE: Provide the fully refactored version following these rules:
  - SOLID: single responsibility per class, open for extension, depend on abstractions
  - DRY: eliminate duplicated logic, extract reusable pieces only when used more than once
  - YAGNI: do not add abstractions, parameters, or classes that are not justified by the existing code
  - KISS: prefer simple, flat logic over unnecessary nesting or indirection
  - Python best practices:
    - Use type hints on all functions and methods
    - Use f-strings instead of string concatenation
    - Validate each input separately with its own error message and early return
    - Use context managers for file operations
    - Always wrap top-level execution inside `if __name__ == "__main__":`
    - Avoid mutable default arguments
  - Comprehensive docstrings for every function and class

Return ONLY the raw refactored code. Do NOT include markdown code blocks or backticks. No explanations outside the code.

CODE TO REFACTOR:
{code}
"""


def refactor_code(code: str) -> str:
    """Send the code to Groq and return the refactored version."""
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": build_prompt(code)}],
        temperature=0.1,
    )

    return response.choices[0].message.content


@click.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("--output", "-o", default=None, help="Output file path (optional)")
def refactor(file, output):
    """Clean Code Bot: refactor dirty code using AI and SOLID principles."""
    click.echo(f"Reading {file}...")

    with open(file, "r", encoding="utf-8") as f:
        raw_code = f.read()

    try:
        clean_code = sanitize_input(raw_code)
    except ValueError as e:
        click.echo(f"Validation error: {e}", err=True)
        raise SystemExit(1)

    click.echo("Sending to Groq for refactoring...")
    result = refactor_code(clean_code)

    if output:
        with open(output, "w", encoding="utf-8") as f:
            f.write(result)
        click.echo(f"Refactored code saved to: {output}")
    else:
        click.echo("\n--- RESULT ---\n")
        click.echo(result)


if __name__ == "__main__":
    refactor()
