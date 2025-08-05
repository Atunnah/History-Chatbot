# History-Chatbot

### 1. Initial ELK Stack with Docker Compose

```bash
mkdir -p es_data kibana_data

docker compose -f elastic-docker-compose.yaml up -d

## Access Kibana

1. Open browser and access: http://localhost:5601
2. Log in with the account:
   - Username: `elastic`
   - Password: `myelasticpass`
```

### 2. Initial Chatbot with Docker Compose
# Chatbot
Using LangChain, Qdrant, and Ollama for document-based question answering (RAG), with document parsing and embedding support.

## Prerequisite
This repo run in Python 3.9 and C++ for onnxruntime. You might use [Anaconda](https://www.anaconda.com/) to manage and install packages above.

## Usage
Install dependencies:

- conda:
    ```
    conda env create -f environment.yml 
    ```
- pip:

    you need install gcc before run bellow command
    ```
    pip install -r requirements.txt
    ```
Run:
```
python fast_api.py
```

Use can build docker image for this repo by running the following cmd:
```
DOCKER_BUILDKIT=1 docker build -t history-chatbot -f Dockerfile .
```
You should make sure you can run the program before building docker image.

Run docker container:
```
docker run --rm -it -p 8000:8000 history-chatbot
```
