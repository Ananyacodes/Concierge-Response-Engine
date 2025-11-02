from setuptools import setup, find_packages

setup(
    name='qiskit-qubo-workspace',
    version='0.1.0',
    author='Your Name',
    author_email='your.email@example.com',
    description='A workspace for formulating and solving QUBO problems (classical solvers).',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=[
        'numpy',
        'scipy',
        'pandas',
        'matplotlib',
    ],
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
)