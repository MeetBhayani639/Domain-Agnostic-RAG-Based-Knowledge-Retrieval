from setuptools import find_packages, setup

setup(
    name='Domain-Agnostic-RAG-Based-Knowledge-Retrieval-Platform',
    version='1.0.0',
    author='Your Name',
    author_email='your.email@example.com',
    description='Domain-Agnostic RAG-Based Knowledge Retrieval Platform - A professional, production-ready RAG system for intelligent document management and AI-powered question answering',
    long_description='A professional, production-ready RAG system supporting multiple domains with multi-workspace support, intelligent document management, and conversation history.',
    url='https://github.com/yourusername/domain-agnostic-rag-platform',
    packages=find_packages(),
    install_requires=[
        'python-dotenv>=1.0.0',
        'fastapi>=0.104.0',
        'uvicorn[standard]>=0.24.0',
        'groq>=0.4.0',
        'chromadb>=0.4.0',
        'python-multipart>=0.0.6',
        'sentence-transformers>=2.2.0',
        'langchain_community>=0.0.10',
        'pydantic>=2.0.0'
    ],
    classifiers=[
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.11',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.11',
)