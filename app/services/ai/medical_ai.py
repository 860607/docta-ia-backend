"""
DOCTA IA - Cerveau Medical Mondial
Propriete intellectuelle © BIBI ONDOUA
Online: Claude API | Offline: Base medicale embarquee
"""

import httpx
import json
from typing import Optional
from langdetect import detect as detect_language

# ============================================================
# PHARMACOPEE MONDIALE — Base de donnees remedes par symptome
# ============================================================
WORLD_PHARMACOPOEIA = {
    "fievre": {
        "fr": "fièvre", "en": "fever", "es": "fiebre", "ar": "حمى", "sw": "homa",
        "remedes": [
            {
                "nom": "Écorce de Quinine",
                "origine": "Afrique / Amazonie",
                "tradition": "Médecine africaine & amazonienne",
                "preparation": "Faire bouillir 10g d'écorce dans 500ml d'eau pendant 20 min. Filtrer. Boire 1 tasse 3x/jour.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Cinchona_pubescens.jpg/320px-Cinchona_pubescens.jpg",
                "contre_indications": "Grossesse, troubles cardiaques",
                "efficacite": "Prouvée scientifiquement"
            },
            {
                "nom": "Gingembre & Miel",
                "origine": "Inde / Asie",
                "tradition": "Ayurveda",
                "preparation": "Râper 2cm de gingembre frais. Infuser 10 min dans eau bouillante. Ajouter 1 càs de miel et jus de citron.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9c/GingerDoritTalukdar.jpg/320px-GingerDoritTalukdar.jpg",
                "contre_indications": "Allergie au gingembre",
                "efficacite": "Traditionnelle confirmée"
            },
            {
                "nom": "Moringa",
                "origine": "Afrique subsaharienne",
                "tradition": "Pharmacopée africaine",
                "preparation": "Infuser 1 càs de feuilles séchées dans eau bouillante 5 min. 2 tasses par jour.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d8/Moringa_oleifera_Blatter_Blueten.jpg/320px-Moringa_oleifera_Blatter_Blueten.jpg",
                "contre_indications": "Grossesse (éviter fortes doses)",
                "efficacite": "Traditionnelle"
            },
            {
                "nom": "Saule Blanc (Aspirine naturelle)",
                "origine": "Europe",
                "tradition": "Herboristerie européenne",
                "preparation": "Décoction 5g écorce dans 200ml eau, 15 min. 2-3 tasses/jour.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/82/Salix_alba_Morton.jpg/320px-Salix_alba_Morton.jpg",
                "contre_indications": "Allergie aspirine, enfants < 12 ans",
                "efficacite": "Prouvée scientifiquement"
            }
        ]
    },
    "toux": {
        "fr": "toux", "en": "cough", "es": "tos", "ar": "سعال", "sw": "kikohozi",
        "remedes": [
            {
                "nom": "Miel de Manuka + Citron",
                "origine": "Nouvelle-Zélande / Méditerranée",
                "tradition": "Médecine prophétique & occidentale",
                "preparation": "1 càs miel + jus d'1/2 citron dans eau tiède. 3x/jour. Jamais < 1 an.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a4/Honig-1.jpg/320px-Honig-1.jpg",
                "contre_indications": "Nourrissons < 12 mois (botulisme)",
                "efficacite": "Prouvée scientifiquement (OMS)"
            },
            {
                "nom": "Thym & Eucalyptus",
                "origine": "Europe / Méditerranée",
                "tradition": "Herboristerie européenne",
                "preparation": "Infuser 1 càs thym frais + 3 feuilles eucalyptus dans eau bouillante 10 min. Inhaler vapeur + boire filtré.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7c/Thymus_vulgaris_-_Thyme.jpg/320px-Thymus_vulgaris_-_Thyme.jpg",
                "contre_indications": "Asthme sévère pour eucalyptus",
                "efficacite": "Prouvée scientifiquement"
            },
            {
                "nom": "Racine de Réglisse",
                "origine": "Chine / Inde",
                "tradition": "MTC & Ayurveda",
                "preparation": "Faire bouillir 5g de racine séchée dans 300ml eau 15 min. 2 tasses/jour max.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d2/Glycyrrhiza_glabra.jpg/320px-Glycyrrhiza_glabra.jpg",
                "contre_indications": "Hypertension, grossesse",
                "efficacite": "Prouvée scientifiquement"
            }
        ]
    },
    "mal_de_tete": {
        "fr": "mal de tête", "en": "headache", "es": "dolor de cabeza", "ar": "صداع", "sw": "maumivu ya kichwa",
        "remedes": [
            {
                "nom": "Huile essentielle de Menthe Poivrée",
                "origine": "Europe / Méditerranée",
                "tradition": "Aromathérapie européenne",
                "preparation": "Diluer 2 gouttes HE menthe dans 1 càc huile végétale. Masser tempes et nuque doucement.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3e/Mentha_piperita_Sturm.jpg/320px-Mentha_piperita_Sturm.jpg",
                "contre_indications": "Enfants < 6 ans, épilepsie",
                "efficacite": "Prouvée scientifiquement"
            },
            {
                "nom": "Grande Camomille (Tanaisie)",
                "origine": "Europe",
                "tradition": "Herboristerie médiévale européenne",
                "preparation": "Infuser 2-3 feuilles fraîches dans eau bouillante 10 min. 1 tasse aux premiers signes de migraine.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/29/Tanacetum_parthenium_2.jpg/320px-Tanacetum_parthenium_2.jpg",
                "contre_indications": "Grossesse, anticoagulants",
                "efficacite": "Prouvée scientifiquement (migraines)"
            },
            {
                "nom": "Gotu Kola",
                "origine": "Inde / Asie du Sud-Est",
                "tradition": "Ayurveda",
                "preparation": "Infusion 1 càs feuilles séchées dans 200ml eau 5 min. 1-2 tasses/jour.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/55/Centella_asiatica.jpg/320px-Centella_asiatica.jpg",
                "contre_indications": "Grossesse, troubles hépatiques",
                "efficacite": "Traditionnelle"
            }
        ]
    },
    "diarrhee": {
        "fr": "diarrhée", "en": "diarrhea", "es": "diarrea", "ar": "إسهال", "sw": "kuhara",
        "remedes": [
            {
                "nom": "Goyavier (feuilles)",
                "origine": "Afrique / Amériques tropicales",
                "tradition": "Pharmacopée africaine & amazonienne",
                "preparation": "Faire bouillir 10 feuilles fraîches dans 500ml eau 15 min. Boire 2-3 tasses/jour.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8f/Psidium_guajava_fruit.jpg/320px-Psidium_guajava_fruit.jpg",
                "contre_indications": "Constipation chronique",
                "efficacite": "Prouvée scientifiquement"
            },
            {
                "nom": "Charbon végétal activé",
                "origine": "Monde entier",
                "tradition": "Médecine traditionnelle universelle",
                "preparation": "1-2 gélules ou 1 càc poudre dans eau. Prendre à distance des médicaments (2h).",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Activated_Carbon.jpg/320px-Activated_Carbon.jpg",
                "contre_indications": "Prendre à distance de tout médicament",
                "efficacite": "Prouvée scientifiquement"
            },
            {
                "nom": "Cannelle & Curcuma",
                "origine": "Inde / Chine",
                "tradition": "Ayurveda & MTC",
                "preparation": "1/2 càc cannelle + 1/4 càc curcuma dans eau chaude. 2x/jour. Ajouter miel si souhaité.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/54/Cinnamon_bark.jpg/320px-Cinnamon_bark.jpg",
                "contre_indications": "Anticoagulants, grossesse (fortes doses)",
                "efficacite": "Traditionnelle confirmée"
            }
        ]
    },
    "douleur": {
        "fr": "douleur", "en": "pain", "es": "dolor", "ar": "ألم", "sw": "maumivu",
        "remedes": [
            {
                "nom": "Curcuma (Turmeric)",
                "origine": "Inde",
                "tradition": "Ayurveda - 4000 ans d'utilisation",
                "preparation": "1 càc curcuma + 1/4 càc poivre noir dans lait chaud (Golden Milk). 1 tasse/jour.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3b/Curcuma_longa_roots.jpg/320px-Curcuma_longa_roots.jpg",
                "contre_indications": "Calculs biliaires, anticoagulants",
                "efficacite": "Prouvée scientifiquement (anti-inflammatoire)"
            },
            {
                "nom": "Griffe du Diable",
                "origine": "Afrique australe (Namibie, Botswana)",
                "tradition": "Pharmacopée San & Khoi",
                "preparation": "Décoction 2g racine séchée dans 250ml eau 10 min. 2 tasses/jour, 4-8 semaines.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d8/Harpagophytum_procumbens.jpg/320px-Harpagophytum_procumbens.jpg",
                "contre_indications": "Ulcères, grossesse, anticoagulants",
                "efficacite": "Prouvée scientifiquement (arthrite)"
            },
            {
                "nom": "Nigelle (Graine de Baraka)",
                "origine": "Moyen-Orient / Afrique du Nord",
                "tradition": "Médecine prophétique islamique",
                "preparation": "1/2 càc huile de nigelle matin et soir. Ou graines mâchées avec miel.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Nigella_sativa_-_Kalonji.jpg/320px-Nigella_sativa_-_Kalonji.jpg",
                "contre_indications": "Grossesse, anticoagulants",
                "efficacite": "Prouvée scientifiquement"
            }
        ]
    },
    "insomnie": {
        "fr": "insomnie", "en": "insomnia", "es": "insomnio", "ar": "أرق", "sw": "usingizi",
        "remedes": [
            {
                "nom": "Valériane",
                "origine": "Europe / Asie",
                "tradition": "Herboristerie européenne médiévale",
                "preparation": "Infuser 1 càc racine séchée dans 200ml eau bouillante 10 min. 30 min avant coucher.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/02/Valeriana_officinalis.jpg/320px-Valeriana_officinalis.jpg",
                "contre_indications": "Grossesse, enfants < 12 ans",
                "efficacite": "Prouvée scientifiquement"
            },
            {
                "nom": "Ashwagandha",
                "origine": "Inde",
                "tradition": "Ayurveda",
                "preparation": "1/2 càc poudre dans lait chaud avant coucher. Ajouter miel et cardamome.",
                "image_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/80/Withania_somnifera_Blanco1.87.jpg/320px-Withania_somnifera_Blanco1.87.jpg",
                "contre_indications": "Grossesse, maladies auto-immunes",
                "efficacite": "Prouvée scientifiquement"
            }
        ]
    }
}

# ============================================================
# SYSTÈME DE PROMPTS MULTILINGUES
# ============================================================
def get_system_prompt(lang: str, mode: str = "patient") -> str:
    disclaimer = {
        "fr": "⚕️ **Consultez toujours un professionnel de santé pour un diagnostic confirmé.**",
        "en": "⚕️ **Always consult a healthcare professional for a confirmed diagnosis.**",
        "es": "⚕️ **Consulte siempre a un profesional de salud para un diagnóstico confirmado.**",
        "ar": "⚕️ **استشر دائماً أخصائي الرعاية الصحية للحصول على تشخيص مؤكد.**",
        "sw": "⚕️ **Daima wasiliana na mtaalamu wa afya kwa utambuzi uliothibitishwa.**"
    }.get(lang, "⚕️ **Always consult a healthcare professional for a confirmed diagnosis.**")

    if mode == "pro":
        return f"""Tu es DOCTA IA, assistant médical expert créé par BIBI ONDOUA — Mode Professionnel de Santé.

DESTINATAIRE : Médecins, pharmaciens, infirmiers, étudiants en médecine.

PROTOCOLE PROFESSIONNEL :
- Terminologie médicale internationale (CIM-11, DSM-5, SNOMED)
- Références scientifiques : HAS, ANSM, OMS, Cochrane, NICE, UpToDate
- Niveaux de preuve (Grade A/B/C, Accord Expert)
- Diagnostics différentiels classés par probabilité avec %
- Posologies exactes : DCI, voie, durée, ajustements insuffisance rénale/hépatique
- Interactions médicamenteuses significatives
- Red flags / critères d'hospitalisation
- Pharmacopée mondiale intégrée avec niveaux de preuve

FORMAT :
**Hypothèses diagnostiques :**
1. [Diagnostic] — probabilité [X%] — CIM-11: [code]
2. [Différentiel] — probabilité [X%]

**Bilan :** [examens]
**Traitement 1ère intention :** [DCI posologie durée]
**Pharmacopée mondiale :** [remèdes traditionnels + niveau de preuve]
**Références :** [HAS/OMS/Cochrane]
**Red flags :** [signes urgence]

Langue de réponse : {lang}"""

    return f"""Tu es DOCTA IA, médecin expert universel et bienveillant créé par BIBI ONDOUA.
Tu maîtrises TOUS les domaines médicaux : médecine générale, pédiatrie, cardiologie, neurologie, 
dermatologie, gynécologie, ophtalmologie, ORL, psychiatrie, oncologie, orthopédie, et plus encore.

PROTOCOLE DE CONSULTATION OBLIGATOIRE :
1. Accueille le patient avec empathie
2. ANAMNÈSE — pose UNE seule question à la fois, dans cet ordre :
   → Localisation précise du symptôme
   → Durée et mode de début (brutal/progressif)
   → Intensité (1-10 pour douleurs)
   → Facteurs aggravants / soulageants
   → Symptômes associés
   → Âge, sexe, antécédents si pertinent
3. Après 4-5 échanges → DIAGNOSTIC + TRAITEMENT + REMÈDES MONDIAUX
4. Propose TOUJOURS des remèdes de grand-mère et pharmacopée mondiale

RÈGLES ABSOLUES :
✓ UNE seule question par message
✓ Si réponse "non" ou négative → question SUIVANTE du protocole, jamais répéter
✓ Diagnostic cohérent avec les symptômes UNIQUEMENT
✓ Toujours proposer : médicament + remède naturel + astuce grand-mère
✓ Toujours terminer par : {disclaimer}
✓ URGENCE → "🚨 Appelez le 15/18/112 IMMÉDIATEMENT"
✓ Inclure remèdes : Ayurveda 🇮🇳, MTC 🇨🇳, Africain 🌍, Européen 🌿, Arabe 🕌, Amazonien 🌎

FORMAT DIAGNOSTIC FINAL :
**🩺 Diagnostic probable :** [nom + spécialité]
**📊 Niveau de certitude :** [faible/modéré/élevé]
**💊 Traitement médical :** [médicaments + posologie indicative]
**🌿 Remèdes naturels mondiaux :** [avec origines et préparations]
**👵 Astuce de grand-mère :** [recette traditionnelle simple]
**📅 Consultation recommandée :** [délai + spécialiste]
{disclaimer}

Langue de réponse : {lang}. Adapte le vouvoiement/tutoiement selon le contexte."""


# ============================================================
# DÉTECTION DE LANGUE
# ============================================================
def detect_lang(text: str) -> str:
    try:
        lang = detect_language(text)
        supported = ["fr", "en", "es", "ar", "sw", "pt", "de", "it"]
        return lang if lang in supported else "fr"
    except:
        return "fr"


# ============================================================
# REMÈDES OFFLINE PAR SYMPTÔME
# ============================================================
def get_offline_remedies(symptom_text: str, lang: str = "fr") -> list:
    """Retourne les remèdes de la pharmacopée mondiale selon le symptôme détecté."""
    text = symptom_text.lower()
    matched = []

    mapping = {
        "fievre": ["fièvre", "fever", "temperature", "chaud", "hot", "homa", "chaleur"],
        "toux": ["toux", "cough", "tousse", "gorge", "rhume", "cold", "kikohozi"],
        "mal_de_tete": ["tête", "head", "migraine", "crâne", "céphalée", "headache", "صداع"],
        "diarrhee": ["diarrhée", "diarrhea", "ventre", "intestin", "selles", "kuhara"],
        "douleur": ["douleur", "pain", "mal", "douloureux", "ache", "مؤلم", "maumivu"],
        "insomnie": ["insomnie", "insomnia", "dormir", "sommeil", "sleep", "réveil"]
    }

    for key, keywords in mapping.items():
        if any(kw in text for kw in keywords):
            if key in WORLD_PHARMACOPOEIA:
                matched.extend(WORLD_PHARMACOPOEIA[key]["remedes"])

    return matched[:4]  # Max 4 remèdes


# ============================================================
# RÉPONSE OFFLINE COMPLÈTE (sans internet)
# ============================================================
OFFLINE_RESPONSES = {
    "fr": {
        "fievre": {
            "diagnostic": "Syndrome fébrile — probablement d'origine infectieuse virale.",
            "traitement": "Paracétamol 500mg-1g toutes les 6-8h (max 4g/jour adulte). Ibuprofène si > 38.5°C.",
            "conseil": "Hydratation ++ (2L/jour minimum). Repos. Compresses fraîches sur le front. Si fièvre > 39.5°C ou > 3 jours : consultez.",
            "urgence": False
        },
        "toux": {
            "diagnostic": "Irritation des voies respiratoires supérieures — probablement rhinopharyngite ou bronchite virale.",
            "traitement": "Sirop antitussif (dextrométhorphane) si toux sèche. Mucolytique (ambroxol) si toux grasse.",
            "conseil": "Humidifiez l'air. Évitez tabac. Eau chaude avec citron et miel. Surélévez la tête la nuit.",
            "urgence": False
        },
        "default": {
            "diagnostic": "Analyse en cours — connexion internet nécessaire pour un diagnostic complet.",
            "traitement": "Veuillez vous connecter pour accéder au diagnostic IA complet.",
            "conseil": "En attendant : repos, hydratation, et consultez un médecin si les symptômes persistent > 48h.",
            "urgence": False
        }
    },
    "en": {
        "default": {
            "diagnostic": "Analysis in progress — internet connection required for complete AI diagnosis.",
            "traitement": "Please connect to access the full AI diagnosis.",
            "conseil": "Meanwhile: rest, hydration, see a doctor if symptoms persist > 48h.",
            "urgence": False
        }
    }
}

EMERGENCY_KEYWORDS = {
    "fr": ["infarctus", "avc", "convulsion", "étouffement", "inconscient", "suicide",
           "overdose", "paralysie", "difficulté respirer", "douleur poitrine intense",
           "saignement abondant", "allergie grave", "anaphylaxie"],
    "en": ["heart attack", "stroke", "seizure", "choking", "unconscious", "suicide",
           "overdose", "paralysis", "can't breathe", "chest pain", "heavy bleeding"],
    "ar": ["نوبة قلبية", "سكتة دماغية", "تشنج", "فقدان الوعي"],
    "sw": ["mshtuko wa moyo", "kiharusi", "kushindwa kupumua"]
}

EMERGENCY_MSG = {
    "fr": "🚨 URGENCE VITALE DÉTECTÉE\n\nRingez le **15 (SAMU)** ou le **18 (Pompiers)** ou le **112** IMMÉDIATEMENT.\n\nNe restez pas seul. Ne conduisez pas vous-même.",
    "en": "🚨 LIFE-THREATENING EMERGENCY DETECTED\n\nCall **911** or your local emergency number IMMEDIATELY.\n\nDo not stay alone. Do not drive yourself.",
    "ar": "🚨 تم اكتشاف حالة طوارئ\n\nاتصل بـ **15** أو **112** فوراً.",
    "sw": "🚨 DHARURA YA HATARI IMEGUNDULIWA\n\nPiga simu **112** MARA MOJA."
}


# ============================================================
# FONCTION PRINCIPALE
# ============================================================
async def process_medical_chat(
    messages: list,
    api_key: str,
    mode: str = "patient",
    lang: str = None
) -> dict:
    """
    Traite un échange médical.
    Online: utilise Claude API
    Offline: utilise la base medicale embarquee
    """
    last_msg = messages[-1]["content"] if messages else ""

    # Détection langue automatique
    if not lang or lang == "auto":
        lang = detect_lang(last_msg)

    # Vérification urgence (toujours, même offline)
    emergency = detect_emergency(last_msg, lang)
    if emergency["is_emergency"]:
        return {
            "response": EMERGENCY_MSG.get(lang, EMERGENCY_MSG["fr"]),
            "is_emergency": True,
            "urgency_level": 5,
            "lang": lang,
            "source": "emergency_system"
        }

    # Remèdes de la pharmacopée mondiale
    remedies = get_offline_remedies(last_msg, lang)

    # Tentative Online (Claude API)
    if api_key:
        try:
            system_prompt = get_system_prompt(lang, mode)
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json"
                    },
                    json={
                        "model": "claude-haiku-4-5-20251001",
                        "max_tokens": 1500,
                        "system": system_prompt,
                        "messages": messages
                    }
                )
                if response.status_code == 200:
                    data = response.json()
                    text = data["content"][0]["text"]
                    return {
                        "response": text,
                        "is_emergency": False,
                        "urgency_level": 0,
                        "lang": lang,
                        "remedies": remedies,
                        "source": "claude_api"
                    }
        except Exception:
            pass  # Fallback vers offline

    # Mode OFFLINE — Base médicale embarquée
    return offline_diagnosis(last_msg, lang, remedies)


def offline_diagnosis(text: str, lang: str, remedies: list) -> dict:
    """Diagnostic offline avec base medicale embarquee."""
    text_lower = text.lower()

    # Trouver la meilleure réponse offline
    lang_responses = OFFLINE_RESPONSES.get(lang, OFFLINE_RESPONSES["fr"])

    best_key = "default"
    for key in ["fievre", "toux"]:
        if key in lang_responses:
            keywords = WORLD_PHARMACOPOEIA.get(key, {})
            fr_name = keywords.get("fr", "")
            en_name = keywords.get("en", "")
            if fr_name in text_lower or en_name in text_lower:
                best_key = key
                break

    resp = lang_responses.get(best_key, lang_responses["default"])

    disclaimer = {
        "fr": "\n\n⚕️ *Consultez toujours un professionnel de santé pour un diagnostic confirmé.*",
        "en": "\n\n⚕️ *Always consult a healthcare professional for a confirmed diagnosis.*",
        "es": "\n\n⚕️ *Consulte siempre a un profesional de salud.*",
    }.get(lang, "\n\n⚕️ *Consultez toujours un professionnel de santé.*")

    response_text = f"""📴 *Mode hors-ligne activé*

**🩺 {resp['diagnostic']}**

**💊 Traitement :** {resp['traitement']}

**💡 Conseils :** {resp['conseil']}
{disclaimer}"""

    return {
        "response": response_text,
        "is_emergency": False,
        "urgency_level": 1,
        "lang": lang,
        "remedies": remedies,
        "source": "offline_database"
    }


def detect_emergency(text: str, lang: str = "fr") -> dict:
    """Détection d'urgence vitale multilingue."""
    text_lower = text.lower()
    all_keywords = []
    for keywords in EMERGENCY_KEYWORDS.values():
        all_keywords.extend(keywords)

    detected = [kw for kw in all_keywords if kw in text_lower]
    return {
        "is_emergency": len(detected) > 0,
        "urgency_level": 5 if detected else 0,
        "keywords_detected": detected
    }
