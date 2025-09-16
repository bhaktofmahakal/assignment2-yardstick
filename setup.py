"""
Setup script for the Conversation Management & Classification project
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="conversation-management-classification",
    version="1.0.0",
    author="Senior Developer",
    description="Conversation Management & Classification using Groq API",
    long_description=long_description,
    long_description_content_type="text/markdown",
    py_modules=["conversation_manager"],
    install_requires=requirements,
    python_requires=">=3.7",
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    keywords="conversation management, groq api, openai, nlp, information extraction",
    project_urls={
        "Bug Reports": "https://github.com/username/assignment-yardstick/issues",
        "Source": "https://github.com/username/assignment-yardstick",
    },
)