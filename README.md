# Project: Real-Time Voice AI Agent

This project aims to build a sophisticated, real-time voice AI agent that can engage in human-like conversations. The agent will be capable of answering questions from a knowledge base, performing specific tasks like data collection, and scheduling calls.

The primary goal is to achieve this using free or low-cost technologies, with a strong emphasis on minimizing latency for a natural conversational flow.

## Core Architecture

The system is built on a streaming pipeline architecture. This means that audio is processed in chunks, and data flows continuously through the system, rather than waiting for each component to finish its task completely. This is crucial for reducing delays and allowing for features like user interruption.

The pipeline is as follows:

`User's Voice -> Streaming STT -> Streaming LLM -> Streaming TTS -> AI's Voice`

## Technology Stack

- **Orchestration:** Python
- **Speech-to-Text (STT):** We will explore options like OpenAI Whisper (run locally), Vosk, or a free tier of a cloud service. The key is support for streaming transcription.
- **Large Language Model (LLM):** To keep costs down and latency low, we will use an open-source model (e.g., Llama 3, Mistral) accessed via an API with a generous free tier and fast inference, such as Groq or Together.ai. We will use the model's function-calling capabilities for tasks.
- **Text-to-Speech (TTS):** We will use a fast, high-quality open-source engine like Piper or a free-tier service like ElevenLabs to generate natural-sounding speech.
- **Knowledge Base (RAG):**
  - **Vector Store:** A local vector database like ChromaDB or LanceDB will be used.
  - **Embeddings:** We will use a free, high-performance sentence-transformer model to create vector embeddings of the knowledge base documents.
- **Database:** For the prototype, user data and scheduled calls will be saved to a simple SQLite database or CSV files.

## Features

- **Real-Time Conversation:** Low-latency, streaming-based interaction.
- **Knowledge Base Integration:** Answers questions based on provided documents.
- **Task Fulfillment:**
  - Collects and saves user information (name, email, phone).
  - Schedules calls based on user requests.
- **Human-like Mannerisms:** The LLM will be prompted to use conversational fillers and a natural tone.

## How to Run

Follow these steps to set up and run the voice AI agent.

### 1. Prerequisites

This application requires the PortAudio library for audio I/O. On Debian/Ubuntu, you can install it with:

```bash
sudo apt-get update && sudo apt-get install -y portaudio19-dev
```

### 2. Setup

First, clone the repository and navigate into the project directory. It is highly recommended to use a Python virtual environment.

```bash
# Create a virtual environment
python -m venv venv

# Activate it
source venv/bin/activate

# Install the required Python packages
pip install -r requirements.txt
```

### 3. Configuration

The application requires API keys for Groq (LLM) and ElevenLabs (TTS).

1.  Rename the example `.env.example` file to `.env`:
    ```bash
    mv .env.example .env
    ```
2.  Open the `.env` file and add your API keys:
    ```
    GROQ_API_KEY="your_groq_api_key_here"
    ELEVENLABS_API_KEY="your_elevenlabs_api_key_here"
    OPENAI_API_KEY="" # Optional, for future use
    ```

### 4. Populate the Knowledge Base

1.  Add your own text documents (`.txt` files) to the `knowledge_base` directory.
2.  The first time you run the application, the `rag_manager` will automatically process these files and create a vector database in the `database/lancedb` directory.
3.  If you update the knowledge base files, you will need to delete the `database/lancedb` directory to force the system to re-index your documents on the next run.

### 5. Run the Application

Once the setup and configuration are complete, you can run the main application:

```bash
python -m src.main
```

The script will start, and because it currently uses a mock for the user's voice input, it will proceed with a pre-defined conversation turn to demonstrate the RAG and Tool-Use functionality.

**Next Steps:** To make the application fully interactive, the `transcribe_audio_mock()` function in `src/main.py` should be replaced with a real-time Speech-to-Text implementation.
