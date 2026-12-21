import os
import time
import threading
import chromadb
import ollama
import pyttsx3
import speech_recognition as sr

# --- 1. ÚLOŽIŠTĚ A PAMĚŤ (ChromaDB) ---
# Tímto Jarvis dostává část tvého disku pro ukládání vzpomínek.
# Data se uloží do složky "jarvis_pamet" v místě, kde je skript.
chroma_client = chromadb.PersistentClient(path="./jarvis_pamet")
pamet = chroma_client.get_or_create_collection(name="dlouhodoba_pamet")

# --- INICIALIZACE HLASU ---
engine = pyttsx3.init()
engine.setProperty("rate", 175)

def promluv(text):
    print(f"Jarvis: {text}")
    engine.say(text)
    engine.runAndWait()

# --- 2. ROZPOZNÁNÍ MÉHO HLASU (Biometrie - Placeholder) ---
def over_identitu(audio_data):
    """
    Zde by běžela knihovna SpeechBrain pro porovnání hlasového otisku.
    Nyní simulujeme, že systém hlas ověřil na 95%.
    """
    shoda_hlasu = 0.95 
    if shoda_hlasu > 0.8:
        return True
    return False

# --- ULOŽENÍ A VYHLEDÁVÁNÍ VZPOMÍNEK ---
def uloz_vzpominku(text):
    # Jarvis si uloží důležitá fakta na disk
    id_vzpominky = str(time.time())
    
    # K převodu textu na čísla pro databázi použijeme model z Ollamy
    vektor = ollama.embeddings(model="nomic-embed-text", prompt=text)["embedding"]
    
    pamet.add(
        embeddings=[vektor],
        documents=[text],
        ids=[id_vzpominky]
    )

def vybav_si_vzpominky(dotaz):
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

# --- POSLECH ---
def poslouchej():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("\nSlyším...")
        recognizer.adjust_for_ambient_noise(source, duration=0.2)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            # Bezpečnostní ověření hlasu (zatím simulované)
            if over_identitu(audio):
                text = recognizer.recognize_google(audio, language="cs-CZ")
                print(f"Ty (Ověřeno): {text}")
                return text.lower()
            else:
                promluv("Hlas nerozpoznán. Odmítám přístup.")
                return ""
                
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            return ""
        except sr.RequestError:
            return ""

# --- HLAVNÍ SMYČKA ---
def hlavni_smycka():
    # Spuštění "vlastního myšlení" do nezávislého vlákna na pozadí
    vlakno_mysleni = threading.Thread(target=jarvis_premysli, daemon=True)
    vlakno_mysleni.start()
    
    promluv("Systém je plně online. Paměťové moduly načteny.")

    # Pro tento příklad nepoužíváme wake-word, rovnou posloucháme
    while True:
        prikaz = poslouchej()

        if not prikaz:
            continue

        if "vypni se" in prikaz or "konec" in prikaz:
            promluv("Ukládám paměť na disk. Vypínám se.")
            break

        odpoved = dotaz_na_ai(prikaz)
        promluv(odpoved)

if __name__ == "__main__":
    hlavni_smycka()
    