# The machine of a GitHub Codespace (docs/DEVELOPING.md, "In the browser"): Ubuntu 24.04, as GitHub's own test machines, and the packages of
# "Set up and build" in AGENTS.md. The image is pinned; it has git, curl, xz and the ordinary user "vscode".
FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04@sha256:d94c97dd9cacf183d0a6fd12a8e87b526e9e928307674ae9c94139139c0c6eae
RUN apt-get update -qq \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
    curl xz-utils git cmake make gcc g++ ccache 7zip libpng16-16t64 python3-pil python3-numpy python3-sympy \
 && rm -rf /var/lib/apt/lists/*
