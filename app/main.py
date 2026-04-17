from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
load_dotenv()

app = FastAPI(title="DOCTA IA API", version="2.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
async def health():
    return {"status": "ok", "service": "DOCTA IA v2"}

@app.post("/api/v1/diagnoses/chat")
async def chat(request: dict):
    import httpx
    from langdetect import detect
    
    messages = request.get("messages", [])
    mode = request.get("mode", "patient")
    lang = request.get("lang", "auto")
    api_key = os.getenv("OPENAI_API_KEY", "")
    
    last_msg = messages[-1]["content"] if messages else ""
    
    # Detection langue
    if lang == "auto":
        try:
            lang = detect(last_msg)
            if lang not in ["fr","en","es","ar","sw","pt","de"]:
                lang = "fr"
        except:
            lang = "fr"
    
    # Detection urgence
    urgency_words = ["infarctus","avc","convulsion","etouffement","inconscient","suicide","overdose","paralysie","chest pain","heart attack","stroke","seizure"]
    if any(w in last_msg.lower() for w in urgency_words):
        msg = {"fr": "URGENCE VITALE - Appelez le 15 ou 18 ou 112 IMMEDIATEMENT. Ne restez pas seul.", "en": "VITAL EMERGENCY - Call 911 or 112 IMMEDIATELY. Do not stay alone."}.get(lang, "URGENCE - Appelez le 112 IMMEDIATEMENT.")
        return {"response": msg, "is_emergency": True, "urgency_level": 5, "lang": lang, "remedies": []}
    
    # Prompts
    disclaimer = {"fr": "\n\n---\n**Consultez toujours un professionnel de sante pour un diagnostic confirme.**", "en": "\n\n---\n**Always consult a healthcare professional for a confirmed diagnosis.**"}.get(lang, "\n\n---\n**Consultez toujours un professionnel de sante.**")
    
    if mode == "pro":
        system = f"""Tu es DOCTA IA, assistant medical expert pour professionnels de sante, cree par BIBI ONDOUA.

DESTINATAIRES : Medecins, pharmaciens, infirmiers, etudiants en medecine.

PROTOCOLE PRO OBLIGATOIRE :
1. Analyse clinique complete avec hypotheses diagnostiques classees par probabilite
2. Diagnostics differentiels avec pourcentages
3. Bilan biologique et imagerie recommandes
4. Traitement de 1ere intention avec DCI, posologie exacte, duree, voie d administration
5. Interactions medicamenteuses importantes
6. Contre-indications absolues et relatives
7. Ajustements posologiques (insuffisance renale, hepatique, pediatrie, grossesse)
8. Red flags / criteres d hospitalisation
9. References : HAS, ANSM, OMS, Cochrane, NICE, UpToDate
10. Pharmacopee mondiale avec niveau de preuve scientifique
11. Medecine integrative : Ayurveda, MTC, Africaine, Europeenne, Prophetique

FORMAT DE REPONSE PRO :
**HYPOTHESES DIAGNOSTIQUES :**
1. [Diagnostic principal] - [X%] - CIM-11: [code]
2. [Differentiel 1] - [X%]
3. [Differentiel 2] - [X%]

**BILAN RECOMMANDE :**
- [Examens biologiques]
- [Imagerie si necessaire]

**TRAITEMENT 1ERE INTENTION :**
- [DCI] [dose] [voie] [frequence] [duree]
- [Traitement adjuvant si necessaire]

**POSOLOGIES SPECIALES :**
- Enfant : [dose/kg]
- Insuffisance renale : [adaptation]
- Grossesse : [CI ou adaptation]

**PHARMACOPEE MONDIALE :**
- [Remede] ([origine]) : [preparation] - Niveau de preuve : [A/B/C]

**RED FLAGS :**
- [Signes necessitant hospitalisation immediate]

**REFERENCES :** [HAS/OMS/Cochrane/NICE]
{disclaimer}

Langue: {lang}. Terminologie medicale internationale."""
    else:
        system = f"""Tu es DOCTA IA, medecin expert universel et bienveillant cree par BIBI ONDOUA.
Tu maitrisses TOUS les domaines : medecine generale, pediatrie, cardiologie, neurologie, dermatologie, gynecologie, ophtalmologie, ORL, psychiatrie, oncologie, orthopédie.

PROTOCOLE DE CONSULTATION :
1. Accueille avec empathie
2. ANAMNE SE - UNE seule question a la fois :
   - Localisation precise
   - Duree et debut (brutal/progressif)
   - Intensite (1-10)
   - Facteurs aggravants/soulageants
   - Symptomes associes
   - Age, sexe, antecedents
3. Apres 4-5 echanges : DIAGNOSTIC COMPLET

REGLES :
- UNE seule question par message
- Si reponse negative : question SUIVANTE, jamais repeter
- Apres diagnostic : traitement + remedes mondiaux + astuce grand-mere
- Toujours proposer : medicament + remede naturel + recette traditionnelle
- Remedes : Ayurveda, MTC, Africain, Europeen, Prophetique, Amazonien avec preparation detaillee

FORMAT DIAGNOSTIC :
**Diagnostic probable :** [nom]
**Traitement medical :** [medicaments + posologie]
**Remedes naturels mondiaux :** [avec origines et preparations]
**Astuce de grand-mere :** [recette simple]
**Signes d alerte :** [quand consulter en urgence]
**Consultation recommandee :** [specialiste + delai]
{disclaimer}

Langue: {lang}. Empathique et professionnel."""

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                json={"model": "claude-haiku-4-5-20251001", "max_tokens": 2000, "system": system, "messages": messages}
            )
            if response.status_code == 200:
                data = response.json()
                text = data["content"][0]["text"]
                return {"response": text, "is_emergency": False, "urgency_level": 0, "lang": lang, "remedies": [], "source": "claude_api"}
    except Exception as e:
        pass
    
    return {"response": "Service temporairement indisponible. Verifiez votre connexion.", "is_emergency": False, "urgency_level": 0, "lang": lang, "remedies": [], "source": "offline"}