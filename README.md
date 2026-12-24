# Jarvis-AI

A Czech-language text and on-demand voice assistant powered by Ollama with optional local ChromaDB memory.

## Run from source

Use Python 3 and run these commands from the repository root.

```powershell
python -m pip install chromadb ollama
ollama pull llama3
ollama pull nomic-embed-text
python "Jarvis AI.py"
```

Install these additional packages only if you want to use voice input and output:

```powershell
python -m pip install SpeechRecognition PyAudio pyttsx3
```

## Usage

Start Ollama before launching Jarvis.

- Type a message and press Enter. Text mode does not initialize the microphone or the speech engine.
- Type `/hlas` and press Enter to capture one utterance. Jarvis sends the captured audio to Google Speech Recognition for Czech transcription, then returns to the text prompt. Voice responses are read aloud with pyttsx3 if available. There is no continuous listening or voice identity verification.
- Type `/konec` to exit.
- Ollama generates responses. By default, successful questions and replies are read from and saved to the local ChromaDB memory in `jarvis_pamet/`. Use the following command to disable both reading and writing this memory for the session; existing records are not deleted:

```powershell
python "Jarvis AI.py" --bez-pameti
```

## Tests

```powershell
python -m unittest -v test_jarvis.py
```

The tests use simulated audio, Ollama and memory; no microphone, Google connection or model download is needed.

## License

[GNU General Public License v3.0](LICENSE)
