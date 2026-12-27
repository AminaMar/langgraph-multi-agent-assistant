def text(content) -> str:
    """Extract plain text from a model response (string or list of content blocks)."""
    if isinstance(content, str):
        return content
    return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
