"""Small helpers shared by more than one module.

Code that several modules need lives here, so it is written once and imported
where needed instead of being copied into each file.
"""


def response_text(response: object) -> str:
    """Convert a LangChain model response into plain text for printing.

    Chat-model replies are not always a simple string: they may be None, an
    object whose .content is a string, or an object whose .content is a list
    of parts. This handles each case and always returns a string.
    """
    # No response at all: return an empty string so the caller can show a fallback.
    if response is None:
        return ""

    # Chat model replies keep their text in a .content attribute.
    content = getattr(response, "content", None)
    if isinstance(content, str):
        return content.strip()

    # Content can also be a list of pieces; turn each piece into text and join them.
    if isinstance(content, list):
        return " ".join(str(item) for item in content).strip()

    # Last resort: no usable .content, so print the whole object as text.
    return str(response).strip()
