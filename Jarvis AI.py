import argparse
import time
import threading
import ollama

# --- PAMĚŤ A HLAS (načítají se až při použití) ---
pamet = None
engine = None

def inicializuj_pamet():
    import chromadb

    client = chromadb.PersistentClient(path="./jarvis_pamet")
    return client.get_or_create_collection(name="dlouhodoba_pamet")

def promluv(text, hlas=False):
    global engine
    print(f"Jarvis: {text}")
    if hlas:
        try:
            if engine is None:
                import pyttsx3
                engine = pyttsx3.init()
                engine.setProperty("rate", 175)
            engine.say(text)
            engine.runAndWait()
        except Exception as chyba:
            # Textová odpověď zůstává dostupná i bez hlasového výstupu.
            print(f"Hlasový výstup není dostupný: {chyba}")

# --- ULOŽENÍ A VYHLEDÁVÁNÍ VZPOMÍNEK ---
def uloz_vzpominku(text):
    if pamet is None:
        return
    id_vzpominky = str(time.time())

    # K převodu textu na čísla pro databázi použijeme model z Ollamy
    vektor = ollama.embeddings(model="nomic-embed-text", prompt=text)["embedding"]

    pamet.add(
        embeddings=[vektor],
        documents=[text],
        ids=[id_vzpominky]
    )

def vybav_si_vzpominky(dotaz):
    if pamet is None:
        return ""
    # Jarvis sáhne do databáze a vytáhne 2 nejvíc relevantní staré konverzace
    vektor_dotazu = ollama.embeddings(model="nomic-embed-text", prompt=dotaz)["embedding"]
    vysledky = pamet.query(query_embeddings=[vektor_dotazu], n_results=2)

    if vysledky['documents'][0]:
        return " ".join(vysledky['documents'][0])
    return ""

# --- 3. VLASTNÍ MYŠLENÍ (Proces na pozadí) ---
def jarvis_premysli():
    """
    Toto vlákno běží neustále na pozadí, i když Jarvis mlčí.
    Analyzuje vzpomínky, plánuje, nebo kontroluje systém.
    Může si ukrojit RAM a CPU, když ty zrovna nic neděláš.
    """
    while True:
        # Příklad: Jarvis jednou za 2 minuty zhodnotí, jestli má něco dělat
        time.sleep(120)
        print("\n[Jarvis přemýšlí na pozadí...]")

        # Zde by AI model četl své poslední záznamy a sumarizoval je do jednoho,
        # aby ušetřil místo v paměti.
        # ollama.chat(model="llama3", messages=[{"role": "system", "content": "Proveď sebereflexi..."}])

# --- HLAVNÍ LOGIKA AI ---
def dotaz_na_ai(prikaz):
    # 1. Jarvis se nejprve pokusí vybavit si něco z minulosti
    davne_vzpominky = vybav_si_vzpominky(prikaz)

    # 2. Sestaví kontext (kombinuje starou paměť a nový dotaz)
    kontext = f"Tvé staré vzpomínky k tomuto tématu: {davne_vzpominky}\n\nAktuální dotaz: {prikaz}"

    response = ollama.chat(
        model="llama3",
        messages=[
            {"role": "system", "content": "Jsi Jarvis. Odpovídej česky a velmi stručně. Využívej své staré vzpomínky, pokud dávají smysl."},
            {"role": "user", "content": kontext},
        ],
    )
    odpoved = response["message"]["content"]

    # 3. Jarvis si uloží novou konverzaci do trvalé paměti na disk
    uloz_vzpominku(f"Uživatel: {prikaz}. Jarvis: {odpoved}")

    return odpoved

# --- POSLECH NA VYŽÁDÁNÍ ---
def poslouchej():
    # Tato funkce se volá pouze po explicitním příkazu /hlas.
    print("Hlasový vstup: zachycená řeč bude odeslána Googlu k přepisu.")
    print("Identita mluvčího se neověřuje.")
    try:
        import speech_recognition as sr
    except ImportError:
        print("Chybí SpeechRecognition. Pro hlasový vstup nainstaluj také PyAudio.")
        return ""

    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("Slyším (jedna promluva)...")
            recognizer.adjust_for_ambient_noise(source, duration=0.2)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)

        # Mikrofon je již zavřený. Teprve teď se provede online přepis.
        text = recognizer.recognize_google(audio, language="cs-CZ")
        print(f"Ty (hlas): {text}")
        return text.strip()
    except sr.WaitTimeoutError:
        print("Čas pro promluvu vypršel.")
    except sr.UnknownValueError:
        print("Řeč se nepodařilo rozpoznat.")
    except sr.RequestError:
        print("Online přepis není dostupný.")
    except (OSError, AttributeError, ImportError) as chyba:
        print(f"Mikrofon není dostupný: {chyba}")
    return ""

# --- HLAVNÍ SMYČKA ---
def hlavni_smycka(bez_pameti=False):
    global pamet
    pamet = None if bez_pameti else inicializuj_pamet()

    # Dosavadní proces na pozadí zachováváme; nepoužívá mikrofon.
    vlakno_mysleni = threading.Thread(target=jarvis_premysli, daemon=True)
    vlakno_mysleni.start()

    print("Jarvis je připraven. Výchozí režim: text.")
    print("/hlas = jedna hlasová promluva (online přepis Google), /konec = ukončit.")
    print("Paměť: " + ("vypnuta (bez čtení a ukládání)" if bez_pameti else
                      "zapnuta (dotazy a odpovědi v ./jarvis_pamet)."))

    while True:
        try:
            prikaz = input("Ty: ").strip()
            hlas = prikaz.lower() == "/hlas"
            if hlas:
                prikaz = poslouchej()

            if not prikaz:
                continue
            if prikaz.lower() in {"/konec", "konec", "vypni se"}:
                promluv("Vypínám se.", hlas=hlas)
                break

            odpoved = dotaz_na_ai(prikaz)
            promluv(odpoved, hlas=hlas)
        except (EOFError, KeyboardInterrupt):
            print("\nJarvis: Vypínám se.")
            break

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Jarvis AI – text nebo hlas na vyžádání")
    parser.add_argument("--bez-pameti", action="store_true",
                        help="Nečíst ani neukládat lokální historii této relace.")
    args = parser.parse_args()
    hlavni_smycka(bez_pameti=args.bez_pameti)
