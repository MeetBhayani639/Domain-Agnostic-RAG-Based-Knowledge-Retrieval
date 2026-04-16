from setuptools import find_packages, setup

setup(
    name = 'Generative AI Project',
    version= '0.0.0',
    author= 'Pramod Kondur',
    author_email= 'pramodkondur@gmail.com',
    packages= find_packages(),
    install_requires = [
        'sentence-transformers',
        'langchain',
        'flask',
        'pypdf',
        'python-dotenv',
        'pinecone',
        'langchain-pinecone',
        'langchain_community',
        'groq'
    ]

)