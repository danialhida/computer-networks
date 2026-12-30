import pathlib

HERE = pathlib.Path(__file__).resolve().parent


def load(*names):
    """Read 'domain address' lines from the given files."""
    lines = [line.split() for name in names for line in (HERE / name).read_text().splitlines()]
    return dict(line for line in lines if len(line) == 2)
