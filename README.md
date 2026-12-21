# Jarvis-AI

Česky mluvící hlasový asistent s Ollama a pamětí v ChromaDB.

## Spuštění

Použijte Python 3 a spusťte příkazy z kořenové složky repozitáře.

```powershell
python -m pip install chromadb ollama pyttsx3 SpeechRecognition PyAudio
python "Jarvis AI.py"
```

## Použití

Spusťte Ollama a stáhněte modely `llama3` a `nomic-embed-text` pomocí `ollama pull`. Skript používá mikrofon a pro rozpoznávání češtiny odesílá audio do služby Google Speech Recognition. Odpovědi generuje přes Ollama a přehrává přes pyttsx3. Ověření identity je v této verzi simulované. Lokální paměť se ukládá do složky `jarvis_pamet/`.

## Licence

[GNU General Public License v3.0](LICENSE)
