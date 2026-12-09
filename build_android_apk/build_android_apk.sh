#!/bin/bash

# Tested 2025-03-01 with Python 3.12
# When tested work on x86 and not arm64 architecture

# Make directories for Buildozer recipes etc
mkdir -p game/p4a-recipes/pygame-ce/
cp buildozer.spec game/buildozer.spec
cp -r ../src/* game/
cp pygame-ce-recipe.py game/p4a-recipes/pygame-ce/__init__.py

# Build Docker image x86
# docker build --tag=kivy/buildozer .

# Build Docker image macos
# docker buildx build --platform=linux/amd64 --tag=kivy/buildozer .

docker pull kivy/buildozer:latest

# Create docker
mkdir -p docker/{buildozer,gradle}
docker run -it --rm \
    -v "$(pwd)/docker/buildozer":/home/user/.buildozer \
    -v "$(pwd)/docker/gradle":/home/user/.gradle \
    -v "$(pwd)/game":/home/user/hostcwd \
    kivy/buildozer -v android debug

echo "--------------------------------"
echo "apk written to $(pwd)/game/bin"
mv $(pwd)/game/bin/*.apk .
rm -rf -v $(pwd)/game