import math
import re

VALID = re.compile(r"\s*[+-]?\d+(\s*[+\-*]\s*\d+)*\s*", re.ASCII)


def evaluate(text):
    """Work out integers joined by +, - and *. Never uses eval(), because the text comes from a client."""
    if not VALID.fullmatch(text):
        raise ValueError("only whole numbers with +, - and * are supported")
    terms = re.findall(r"[+-]?\d+(?:\*\d+)*", re.sub(r"\s", "", text))
    return sum(math.prod(int(n) for n in term.split("*")) for term in terms)


def reply(data):
    """Turn the bytes a client sent into the bytes to send back."""
    try:
        return str(evaluate(data.decode())).encode()
    except ValueError as error:  # also covers bytes that are not valid text
        return f"Error: {error}".encode()
