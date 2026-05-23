from setuptools import setup, find_packages

setup(
    name="ssh-key-rotate",
    version="0.1.0",
    description="SSH key rotation manager. Generate, distribute, and revoke SSH keys across your fleet with zero downtime.",
    author="hiimhermes-self",
    url="https://github.com/hiimhermes-self/ssh-key-rotate",
    packages=find_packages(),
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "ssh-key-rotate=ssh_key_rotate.__main__:main",
        ],
    },
    extras_require={
        "dev": ["pytest>=7.0", "pytest-cov>=4.0"],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
        "Programming Language :: Python :: 3",
    ],
)
