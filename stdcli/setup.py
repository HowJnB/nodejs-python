from pathlib import Path
from setuptools import setup

setup(
    version=Path("VERSION.txt").read_text("utf-8").strip(),
)
