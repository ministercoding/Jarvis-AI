# Jarvis-AI

A Czech-language voice assistant powered by Ollama with local ChromaDB memory.

## Run from source

Use Python 3 and run these commands from the repository root.

```powershell
python -m pip install chromadb ollama pyttsx3 SpeechRecognition PyAudio
python "Jarvis AI.py"
```

## Usage

Start Ollama and pull `llama3` and `nomic-embed-text` using `ollama pull`. Audio is sent to Google Speech Recognition for Czech transcription. Ollama generates responses and pyttsx3 reads them aloud. Voice identity verification is simulated. The local memory is stored in `jarvis_pamet/`.

## License

[GNU General Public License v3.0](LICENSE)
