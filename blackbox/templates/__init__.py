"""Templates for Black Box Discovery artifacts."""

from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent


def get_template(name: str) -> str:
    """
    Load a template by name.

    Args:
        name: Template filename (with extension)

    Returns:
        Template content as string
    """
    template_path = TEMPLATES_DIR / name
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {name}")
    return template_path.read_text()
