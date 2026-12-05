import hashlib
from pathlib import Path
import re
import unicodedata
from typing import Any, Dict, List, Optional, Tuple
import streamlit as st
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from svt_lexique import SVT_DEFINITIONS, SVT_SYNONYMS


STARTUP_DOCS_DIR = Path("docs_lancement")

SAMPLE_DOCS: List[Dict[str, str]] = [
    {
        "id": "cours_climats_passe_futur",
        "title": "Cours — Variations climatiques passées, conséquences et actions",
        "content": (
            "La reconstitution des variations climatiques passées repose sur des archives "
            "naturelles (sédiments, glaces, marqueurs isotopiques et paramètres orbitaux) "
            "et permet de distinguer variabilité naturelle et forçage anthropique. "
            "Le réchauffement climatique actuel entraîne des conséquences sur les calottes, "
            "le niveau marin, la biodiversité et les sociétés, tout en ouvrant des leviers "
            "d'atténuation et d'adaptation."
        ),
    },
    {
        "id": "tribune_renouvelable",
        "title": "Point de vue A — Accélérer les renouvelables locales",
        "content": (
            "Le développement rapide du solaire et de l'éolien réduit les émissions de gaz à effet "
            "de serre liées à la production d'électricité et diminue la dépendance aux combustibles "
            "fossiles importés. Les partisans de cette approche soulignent la baisse des coûts unitaires "
            "des équipements et l'intérêt de projets décentralisés à l'échelle des territoires."
        ),
    },
    {
        "id": "tribune_pilotage",
        "title": "Point de vue B — Sécuriser le pilotage et les réseaux",
        "content": (
            "Une part élevée d'énergies variables impose d'investir massivement dans les réseaux "
            "électriques, les capacités d'effacement ou de stockage et les centrales pilotables. "
            "Les auteurs de ce point de vue mettent en garde contre les coûts système supplémentaires "
            "et les tensions possibles lors des pics de consommation hivernaux sans vent ni soleil."
        ),
    },
    {
        "id": "enquete_mobilite",
        "title": "Données — Enquête locale sur la mobilité des lycéens (n = 180)",
        "content": (
            "Enquête déclarative menée en octobre auprès de 180 lycéens d'un établissement urbain "
            "(taux de réponse : 72 %). Résultats : 48 % utilisent les transports en commun, "
            "27 % la marche ou le vélo, 15 % un deux-roues motorisé et 10 % la voiture "
            "(comme conducteur ou passager). L'enquête ne mesure pas les distances parcourues "
            "ni les comportements des lycéens des zones rurales."
        ),
    },
]

ALL_PROGRAM_THEME = "Tout le programme 📚"

THEMES_SVT: Dict[str, Dict[str, Any]] = {
    ALL_PROGRAM_THEME: {
        "banner_bg": "linear-gradient(120deg, #1e293b 0%, #0f766e 55%, #4f46e5 100%)",
        "tagline": "Vue transversale — tous les chapitres du programme de Terminale SVT réunis.",
        "image_path": "assets/tout_le_programme.png",
        "docs": [],
    },
    "Passé géologique 🪨": {
        "banner_bg": "linear-gradient(120deg, #92400e 0%, #451a03 100%)",
        "tagline": "Le temps et les roches • Les traces du passé mouvementé de la Terre.",
        "image_path": "assets/passe_geologique.png",
        "docs": [
            {
                "id": "cours_temps_roches",
                "title": "Cours — Le temps et les roches",
                "content": (
                    "La chronologie relative et la radiochronologie permettent d'ordonner et "
                    "de dater les événements géologiques enregistrés dans les roches et les "
                    "formations superficielles. Les discontinuités et les fossiles stratigraphiques "
                    "aident à reconstituer l'enchaînement des phénomènes au cours du temps."
                ),
            },
            {
                "id": "donnees_traces_passe",
                "title": "Données — Traces du passé mouvementé de la Terre",
                "content": (
                    "Les roches sédimentaires, déformations tectoniques et marqueurs géologiques "
                    "conservent la trace de cycles d'ouverture, de fermeture océanique ou "
                    "d'érosion. L'interprétation d'un affleurement isolé exige de croiser plusieurs "
                    "indices avant d'établir une histoire régionale complète."
                ),
            },
        ],
    },
    "Plantes sauvages à domestiquées 🌸": {
        "banner_bg": "linear-gradient(120deg, #db2777 0%, #7e22ce 100%)",
        "tagline": (
            "Organisation des plantes à fleurs • Productrice de matière organique • "
            "Reproduction • Domestication."
        ),
        "image_path": "assets/plantes.png",
        "docs": [
            {
                "id": "cours_plantes_fleurs",
                "title": "Cours — Organisation, métabolisme et reproduction des plantes à fleurs",
                "content": (
                    "La plante à fleurs présente une organisation adaptée à la vie fixée : "
                    "système racinaire, tiges et feuilles, circulation des sèves, photosynthèse "
                    "et mécanismes de reproduction. La domestication sélectionne des caractères "
                    "d'intérêt agronomique (rendement, absence de dispersion des graines, port)."
                ),
            },
            {
                "id": "cas_domestication",
                "title": "Étude de cas — Sélection et biodiversité cultivée",
                "content": (
                    "La domestication modifie la diversité génétique des populations cultivées par "
                    "rapport aux espèces sauvages apparentées. Un caractère sélectionné pour l'usage "
                    "humain peut s'accompagner d'une moindre autonomie face aux contraintes du milieu."
                ),
            },
        ],
    },
    "Système nerveux & mouvement 🧠": {
        "banner_bg": "linear-gradient(120deg, #0284c7 0%, #3730a3 100%)",
        "tagline": (
            "Les réflexes • Cerveau et mouvement volontaire • "
            "Le cerveau, un organe fragile à préserver."
        ),
        "image_path": "assets/systeme_nerveux.png",
        "docs": [
            {
                "id": "cours_reflexe_volontaire",
                "title": "Cours — Réflexes, mouvement volontaire et fragilité du cerveau",
                "content": (
                    "Le réflexe myotatique assure une réponse motrice rapide et involontaire "
                    "impliquant récepteurs sensoriels, fibres nerveuses et moelle épinière, tandis "
                    "que le mouvement volontaire mobilise les aires motrices corticales et la "
                    "plasticité cérébrale. Le cerveau reste sensible aux chocs, aux substances "
                    "psychoactives et aux perturbations de son fonctionnement."
                ),
            },
            {
                "id": "donnees_codage_nerveux",
                "title": "Données — Message nerveux et prévention",
                "content": (
                    "L'intensité d'une stimulation est codée en fréquence de potentiels d'action "
                    "et intégrée au niveau des synapses. Les observations expérimentales ou cliniques "
                    "doivent être replacées dans leur contexte biologique pour éviter les extrapolations."
                ),
            },
        ],
    },
    "Contraction musculaire & énergie 💪": {
        "banner_bg": "linear-gradient(120deg, #dc2626 0%, #9a3412 100%)",
        "tagline": (
            "Cellule musculaire et raccourcissement • Origine de l'ATP • "
            "Contrôle des flux de glucose."
        ),
        "image_path": "assets/contraction_musculaire.png",
        "docs": [
            {
                "id": "cours_muscle_atp_glucose",
                "title": "Cours — Fibre musculaire, ATP et régulation de la glycémie",
                "content": (
                    "La contraction de la cellule musculaire repose sur l'hydrolyse de l'ATP "
                    "et le glissement des myofilaments. L'ATP est régénéré par différentes voies "
                    "métaboliques selon l'effort, tandis que la glycémie est régulée par des "
                    "hormones comme l'insuline et le glucagon pour assurer l'apport en glucose."
                ),
            },
            {
                "id": "donnees_effort_glycemie",
                "title": "Données — Besoins énergétiques et flux de glucose",
                "content": (
                    "Lors d'un effort physique, la consommation de glucose et d'ATP augmente dans "
                    "les muscles actifs. Une mesure ponctuelle de glycémie ou de lactate ne résume "
                    "pas à elle seule l'ensemble des régulations de l'organisme."
                ),
            },
        ],
    },
    "Comportements et stress 🩺": {
        "banner_bg": "linear-gradient(120deg, #7c3aed 0%, #be185d 100%)",
        "tagline": "L'adaptabilité de l'organisme • L'organisme débordé dans ses capacités d'adaptation.",
        "image_path": "assets/stress.png",
        "docs": [
            {
                "id": "cours_stress_adaptabilite",
                "title": "Cours — Adaptation au stress et débordement des capacités",
                "content": (
                    "Face à un agent stresseur, l'organisme mobilise des réponses neuro-endocriniennes "
                    "(adrénaline, glucocorticoïdes comme le cortisol) favorisant l'adaptation à court "
                    "terme. Lorsque la stimulation est intense ou chronique, ces mécanismes peuvent "
                    "être débordés et nuire à la santé."
                ),
            },
            {
                "id": "cas_stress_chronique",
                "title": "Analyse — Réponse adaptative ou dérégulation durable",
                "content": (
                    "La frontière entre adaptation efficace et épuisement dépend de la durée, de "
                    "l'intensité du stress et du contexte individuel. Les données d'une étude ne "
                    "permettent pas toujours d'isoler un seul facteur causal."
                ),
            },
        ],
    },
    "Génétique et évolution 🧬": {
        "banner_bg": "linear-gradient(120deg, #0d9488 0%, #1d4ed8 100%)",
        "tagline": (
            "Origine du génotype • Accidents de méiose • Transferts horizontaux & endosymbioses • "
            "Évolution dans les populations • Autres mécanismes."
        ),
        "image_path": "assets/genetique_evolution.png",
        "docs": [
            {
                "id": "cours_genetique_evolution",
                "title": "Cours — Diversification des génomes et évolution des populations",
                "content": (
                    "La diversité génétique résulte des brassages de la méiose et de la fécondation, "
                    "d'accidents génétiques, des mutations, ainsi que de transferts horizontaux ou "
                    "d'endosymbioses. Au sein des populations, sélection naturelle, dérive génétique "
                    "et d'autres mécanismes font évoluer les fréquences alléliques."
                ),
            },
            {
                "id": "cas_evolution_genomes",
                "title": "Étude de cas — Lecture évolutive de la biodiversité",
                "content": (
                    "Comparer des séquences ou des phénotypes permet de retracer des liens de "
                    "parenté et des mécanismes évolutifs. Une ressemblance superficielle ne suffit "
                    "pas à prouver une même origine sans analyse rigoureuse."
                ),
            },
        ],
    },
    "Climats de la Terre 🌍": {
        "banner_bg": "linear-gradient(120deg, #15803d 0%, #0f766e 100%)",
        "tagline": (
            "Variations climatiques passées • Conséquences du réchauffement climatique "
            "et possibilités d'actions."
        ),
        "image_path": "assets/climats.png",
        "docs": SAMPLE_DOCS,
    },
}

DEFAULT_THEME = ALL_PROGRAM_THEME

QUICK_PROMPTS: Dict[str, Dict[str, str]] = {
    "esprit_critique": {
        "button": "🔍 Esprit critique",
        "question": (
            "Analyse de manière critique ce que disent (et ne disent pas) les documents actifs : "
            "nuances, présupposés et informations manquantes."
        ),
        "mode": "critical",
    },
    "comparer_sources": {
        "button": "⚖️ Comparer les sources",
        "question": (
            "Compare les documents actifs : points communs, divergences d'arguments "
            "et rôle de chaque source."
        ),
        "mode": "compare",
    },
    "limites_donnees": {
        "button": "📊 Limites des données",
        "question": (
            "Examine les données chiffrées des documents actifs : ce que les chiffres montrent "
            "et ce qu'ils ne permettent pas de conclure."
        ),
        "mode": "data_limits",
    },
}

TRANSVERSAL_MARKERS = (
    "transversal",
    "lien entre",
    "liens entre",
    "relier",
    "comparer les chapitres",
    "tout le programme",
    "global",
    "synthese",
    "synthèse",
)

LOCAL_IMAGE_CANDIDATES: List[str] = [
    "assets/banner_svt.png",
    "assets/banniere_svt.png",
    "assets/illustration.png",
    "assets/illustration.jpg",
    "assets/svt.png",
    "assets/svt.jpg",
    "banner_svt.png",
    "illustration.png",
]

BASE_SYNONYMS: Dict[str, List[str]] = {
    "voiture": ["automobile", "conducteur", "passager", "mobilite"],
    "bus": ["transports", "commun", "collectifs", "mobilite"],
    "velo": ["marche", "mobilite", "douces"],
    "cout": ["couts", "prix", "investissement", "financier"],
    "panne": ["rupture", "intermittence", "pic", "tension", "pilotage"],
    "biais": ["echantillon", "enquete", "declarative", "representativite", "limite"],
    "chiffre": ["pourcentage", "enquete", "resultats", "donnees", "taux"],
    "renouvelable": ["solaire", "eolien", "variables", "hydraulique"],
    "reseau": ["reseaux", "stockage", "effacement", "pilotage", "interconnexions"],
    "ecologique": ["transition", "emissions", "renouvelables", "solaire", "eolien", "climat"],
    "definition": ["mix", "electrique", "sources", "production", "transition"],
    "transition": ["ecologique", "mix", "electrique", "renouvelables", "emissions"],
    "climat": ["ecologique", "emissions", "renouvelables", "transition"],
    "carbone": ["emissions", "ecologique", "renouvelables", "fossiles"],
}

STOPWORDS_NOMINAUX = {
    "le",
    "la",
    "les",
    "un",
    "une",
    "des",
    "du",
    "de",
    "d",
    "l",
    "au",
    "aux",
    "en",
    "sur",
    "dans",
    "pour",
    "par",
    "avec",
}


def _merge_synonyms(
    base: Dict[str, List[str]],
    extra: Dict[str, List[str]],
) -> Dict[str, List[str]]:
    merged: Dict[str, List[str]] = {k: list(dict.fromkeys(v)) for k, v in base.items()}
    for key, vals in extra.items():
        current = merged.get(key, [])
        merged[key] = list(dict.fromkeys(current + vals))
    return merged


SYNONYMS: Dict[str, List[str]] = _merge_synonyms(BASE_SYNONYMS, SVT_SYNONYMS)

MODE_HINTS: Dict[str, str] = {
    "critical": "fait point de vue nuance limite manque",
    "compare": "difference point de vue contraire mais cependant",
    "data_limits": "pourcentage enquete echantillon taux mesure",
    "standard": "",
}


def normalize_text(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.lower())
    no_accents = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9\s]", " ", no_accents)


def _strip_nominal_stopwords(query: str) -> Tuple[str, List[str]]:
    norm = normalize_text(query)
    raw_tokens = re.findall(r"[a-z0-9]+", norm)
    filtered = [tok for tok in raw_tokens if tok not in STOPWORDS_NOMINAUX]
    return " ".join(filtered), filtered


def _is_definition_query(query: str) -> bool:
    norm = normalize_text(query).strip()
    patterns = (
        r"\bdefinir\b",
        r"\bdefinition\b",
        r"\bqu est ce que\b",
        r"\bquest ce que\b",
        r"\bc est quoi\b",
        r"\bcest quoi\b",
    )
    return any(re.search(pat, norm) for pat in patterns)


def _is_explicit_transversal_query(query: str) -> bool:
    norm_q = normalize_text(query)
    return any(marker in norm_q for marker in TRANSVERSAL_MARKERS)


def _is_transversal_query(query: str, current_theme: str = "") -> bool:
    if current_theme == ALL_PROGRAM_THEME and _is_explicit_transversal_query(query):
        return True
    return _is_explicit_transversal_query(query)


def _is_course_doc(item: Dict[str, Any]) -> bool:
    doc_id = normalize_text(str(item.get("doc_id", "")))
    doc_title = normalize_text(str(item.get("doc_title", "")))
    return doc_id.startswith("cours_") or "cours" in doc_title.split()


def lookup_svt_definition(query: str) -> Optional[Tuple[str, str]]:
    cleaned_q, _ = _strip_nominal_stopwords(query)
    padded_q = f" {cleaned_q} " if cleaned_q else ""
    if not padded_q.strip():
        return None
    sorted_keys = sorted(SVT_DEFINITIONS.keys(), key=len, reverse=True)
    for key in sorted_keys:
        norm_key = normalize_text(key).strip()
        if norm_key and f" {norm_key} " in padded_q:
            return norm_key, SVT_DEFINITIONS[key]
    return None


def _should_show_svt_definition(query: str) -> bool:
    if _is_definition_query(query):
        return True
    _, tokens = _strip_nominal_stopwords(query)
    if 1 <= len(tokens) <= 3 and lookup_svt_definition(query) is not None:
        return True
    return False


def expand_query(query: str, mode: str = "standard") -> str:
    norm_q = normalize_text(query)
    tokens = re.findall(r"[a-z0-9]{2,}", norm_q)
    extra: List[str] = []
    for tok in tokens:
        if tok in SYNONYMS:
            for syn in SYNONYMS[tok]:
                syn_norm = normalize_text(syn).strip()
                if syn_norm and syn_norm not in norm_q:
                    extra.append(syn_norm)
    merged_extra = " ".join(dict.fromkeys(extra))
    return f"{norm_q} {merged_extra}".strip()


def _clean_pdf_fragment(text: str) -> str:
    cleaned = re.sub(r"^\[Page\s+\d+\]\s*", "", text.strip())
    if re.match(r"^[a-zàâäéèêëîïôöùûüç]{2,}\b", cleaned) and not cleaned.startswith(
        ("le ", "la ", "les ", "un ", "une ", "des ", "du ", "de ", "en ", "sur ", "dans ")
    ):
        first_space = cleaned.find(" ")
        if 0 < first_space < 15:
            cleaned = cleaned[first_space + 1 :].lstrip()
    return cleaned


def _looks_like_raw_equation_dump(sentence: str) -> bool:
    symbols = len(re.findall(r"[=+\-→<>0-9]+", sentence))
    words = len(re.findall(r"\b[a-zàâäéèêëîïôöùûüç]{3,}\b", sentence.lower()))
    return symbols >= 6 and words < 10


def _query_content_terms(query: str, mode: str = "standard") -> set:
    expanded = normalize_text(expand_query(query, mode=mode))
    return {
        w
        for w in re.findall(r"[a-z0-9]{3,}", expanded)
        if w not in STOPWORDS_NOMINAUX and w != "definition"
    }


def _has_real_keyword_match(query: str, text: str, mode: str = "standard") -> bool:
    q_terms = _query_content_terms(query, mode=mode)
    if not q_terms:
        return True
    t_terms = set(re.findall(r"[a-z0-9]{3,}", normalize_text(text)))
    return bool(q_terms & t_terms)


def _split_clean_sentences(text: str) -> List[str]:
    cleaned = _clean_pdf_fragment(re.sub(r"\s+", " ", text).strip())
    if not cleaned:
        return []
    protected = re.sub(
        r"\b(ex|fig|art|vol|chap|env|dr|mme|mr)\.",
        r"\1<DOT>",
        cleaned,
        flags=re.IGNORECASE,
    )
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", protected)
    raw_parts = re.split(r"(?<=[.!?])\s+", protected)
    result: List[str] = []
    for part in raw_parts:
        restored = _clean_pdf_fragment(part.replace("<DOT>", ".").strip())
        if len(restored) < 20 or re.search(r"\s+[.!?]$", restored):
            continue
        if _looks_like_raw_equation_dump(restored):
            continue
        if not restored.endswith((".", "!", "?")):
            restored += "."
        result.append(restored)
    return result


def _best_sentences(text: str, query: str, mode: str = "standard", max_sentences: int = 2) -> str:
    sentences = _split_clean_sentences(text)
    if not sentences:
        return _clean_pdf_fragment(re.sub(r"\s+", " ", text).strip())

    q_words = _query_content_terms(query, mode=mode)
    if not q_words:
        return " ".join(sentences[:max_sentences])

    scored = []
    for idx, s in enumerate(sentences):
        s_words = set(re.findall(r"[a-z0-9]{3,}", normalize_text(s)))
        overlap = len(q_words & s_words)
        scored.append((overlap, -idx, s))
    scored.sort(reverse=True)

    chosen = [s for overlap, _, s in scored[:max_sentences] if overlap > 0]
    if not chosen:
        return ""

    order_map = {s: i for i, s in enumerate(sentences)}
    chosen.sort(key=lambda s: order_map.get(s, 0))
    return " ".join(chosen)


def chunk_text(text: str, chunk_size: int = 750, overlap: int = 120) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: List[str] = []
    start = 0
    n = len(cleaned)
    while start < n:
        end = min(start + chunk_size, n)
        if end < n:
            boundary = max(
                cleaned.rfind(". ", start + chunk_size // 2, end),
                cleaned.rfind("! ", start + chunk_size // 2, end),
                cleaned.rfind("? ", start + chunk_size // 2, end),
            )
            if boundary != -1:
                end = boundary + 1
            else:
                space = cleaned.rfind(" ", start + chunk_size // 2, end)
                if space != -1:
                    end = space

        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= n:
            break
        start = max(start + 1, end - overlap)
    return chunks


def _clean_line_breaks(raw_text: str) -> str:
    dehyphenated = re.sub(r"-\s*\r?\n\s*", "", raw_text)
    return re.sub(r"\s+", " ", dehyphenated).strip()


def extract_text_from_upload(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages_text: List[str] = []
        for idx, page in enumerate(reader.pages, start=1):
            raw_page = page.extract_text() or ""
            txt = _clean_line_breaks(raw_page)
            if txt:
                pages_text.append(f"[Page {idx}] {txt}")
        return "\n".join(pages_text)
    raw = uploaded_file.read().decode("utf-8", errors="ignore")
    return _clean_line_breaks(raw)


@st.cache_data(show_spinner=False)
def _load_startup_files_cached(dir_path: str) -> List[Dict[str, str]]:
    directory = Path(dir_path)
    if not directory.exists() or not directory.is_dir():
        return []

    loaded: List[Dict[str, str]] = []
    allowed_exts = {".pdf", ".txt", ".md"}
    for file_path in sorted(directory.iterdir()):
        if not file_path.is_file() or file_path.suffix.lower() not in allowed_exts:
            continue
        try:
            if file_path.suffix.lower() == ".pdf":
                reader = PdfReader(str(file_path))
                pages: List[str] = []
                for idx, page in enumerate(reader.pages, start=1):
                    raw_page = page.extract_text() or ""
                    txt = _clean_line_breaks(raw_page)
                    if txt:
                        pages.append(f"[Page {idx}] {txt}")
                content = "\n".join(pages)
            else:
                content = _clean_line_breaks(
                    file_path.read_text(encoding="utf-8", errors="ignore")
                )
        except Exception:
            continue

        if content.strip():
            slug = re.sub(r"[^a-zA-Z0-9_-]", "_", file_path.stem) or f"doc_{len(loaded) + 1}"
            loaded.append(
                {
                    "id": f"startup_{slug}",
                    "title": f"Fichier — {file_path.name}",
                    "content": content,
                }
            )
    return loaded


def load_startup_files(directory: Path = STARTUP_DOCS_DIR) -> List[Dict[str, str]]:
    return [dict(d) for d in _load_startup_files_cached(str(directory))]


def get_theme_docs(theme_name: str, include_startup: bool = False) -> List[Dict[str, str]]:
    if theme_name == ALL_PROGRAM_THEME:
        combined: List[Dict[str, str]] = []
        seen_ids = set()
        if include_startup:
            for doc in load_startup_files():
                if doc["id"] not in seen_ids:
                    seen_ids.add(doc["id"])
                    combined.append(doc)
        for key, cfg in THEMES_SVT.items():
            if key == ALL_PROGRAM_THEME:
                continue
            for doc in cfg.get("docs", []):
                doc_id = str(doc.get("id", "")).strip()
                if doc_id and doc_id not in seen_ids:
                    seen_ids.add(doc_id)
                    combined.append(dict(doc))
        return combined if combined else [dict(d) for d in SAMPLE_DOCS]

    theme = THEMES_SVT.get(theme_name, THEMES_SVT.get(DEFAULT_THEME, {}))
    raw_docs = theme.get("docs", SAMPLE_DOCS)
    return [dict(d) for d in raw_docs]


def sanitize_documents(
    raw_docs: Any,
    fallback_docs: Optional[List[Dict[str, str]]] = None,
) -> List[Dict[str, str]]:
    default_list = fallback_docs if fallback_docs else [dict(d) for d in SAMPLE_DOCS]
    if not isinstance(raw_docs, list):
        return [dict(d) for d in default_list]
    valid: List[Dict[str, str]] = []
    for d in raw_docs:
        if (
            isinstance(d, dict)
            and isinstance(d.get("id"), str)
            and isinstance(d.get("title"), str)
            and isinstance(d.get("content"), str)
            and d["content"].strip()
        ):
            valid.append({"id": d["id"], "title": d["title"], "content": d["content"]})
    return valid if valid else [dict(d) for d in default_list]


def build_corpus(documents: List[Dict[str, str]], active_ids: List[str]) -> List[Dict[str, Any]]:
    corpus: List[Dict[str, Any]] = []
    for doc in documents:
        if doc["id"] not in active_ids:
            continue
        for i, ch in enumerate(chunk_text(doc["content"]), start=1):
            corpus.append(
                {
                    "doc_id": doc["id"],
                    "doc_title": doc["title"],
                    "chunk_index": i,
                    "text": ch,
                    "norm_text": normalize_text(ch),
                }
            )
    return corpus


def _corpus_signature(corpus: List[Dict[str, Any]]) -> str:
    payload = "|".join(
        f"{item.get('doc_id', '')}:{item.get('chunk_index', '')}:{item.get('norm_text', '')}"
        for item in corpus
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@st.cache_resource(show_spinner=False)
def _build_tfidf_index(corpus_sig: str, texts: Tuple[str, ...]) -> Tuple[TfidfVectorizer, Any]:
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform(list(texts))
    return vectorizer, matrix


def retrieve_chunks_cached(
    query: str,
    corpus: List[Dict[str, Any]],
    mode: str = "standard",
    top_k: int = 3,
    current_theme: str = "",
) -> List[Dict[str, Any]]:
    if not corpus:
        return []

    explicit_transversal = _is_explicit_transversal_query(query)
    diversify_docs = explicit_transversal or (current_theme == ALL_PROGRAM_THEME and mode == "compare")
    effective_k = max(top_k, 3) if explicit_transversal else top_k

    expanded = expand_query(query, mode=mode)
    q_tokens = {w for w in re.findall(r"[a-z0-9]{3,}", expanded) if w not in STOPWORDS_NOMINAUX}
    texts = tuple(item["norm_text"] for item in corpus)
    sig = _corpus_signature(corpus)
    is_def = _should_show_svt_definition(query)

    vectorizer, matrix = _build_tfidf_index(sig, texts)
    q_vec = vectorizer.transform([expanded])
    scores = cosine_similarity(q_vec, matrix).flatten()

    candidates: List[Tuple[int, float]] = []
    for idx, base_score in enumerate(scores):
        item_tokens = set(re.findall(r"[a-z0-9]{3,}", texts[idx]))
        overlap_count = len(q_tokens & item_tokens)
        bonus = 0.05 * overlap_count
        if is_def and _is_course_doc(corpus[idx]):
            bonus += 0.12
        final_score = float(base_score) + bonus

        has_match = _has_real_keyword_match(query, texts[idx], mode=mode)
        if has_match or final_score >= 0.12:
            candidates.append((idx, final_score))

    if not candidates:
        return []

    candidates.sort(key=lambda pair: pair[1], reverse=True)

    selected: List[Dict[str, Any]] = []
    used_docs = set()
    for idx, final_score in candidates:
        doc_id = corpus[idx]["doc_id"]
        if diversify_docs and doc_id in used_docs:
            continue
        selected.append(dict(corpus[idx], score=final_score))
        used_docs.add(doc_id)
        if len(selected) >= min(effective_k, len(candidates)):
            break

    if len(selected) < min(effective_k, len(candidates)):
        already_picked = {(s["doc_id"], s["chunk_index"]) for s in selected}
        for idx, final_score in candidates:
            key = (corpus[idx]["doc_id"], corpus[idx]["chunk_index"])
            if key not in already_picked:
                selected.append(dict(corpus[idx], score=final_score))
                already_picked.add(key)
            if len(selected) >= min(effective_k, len(candidates)):
                break

    return selected


def retrieve_chunks(
    query: str,
    corpus: List[Dict[str, Any]],
    mode: str = "standard",
    top_k: int = 3,
    current_theme: str = "",
) -> List[Dict[str, Any]]:
    return retrieve_chunks_cached(
        query=query,
        corpus=corpus,
        mode=mode,
        top_k=top_k,
        current_theme=current_theme,
    )


def build_structured_response(
    question: str,
    retrieved: List[Dict[str, Any]],
    mode: str = "standard",
    current_theme: str = "",
) -> Dict[str, Any]:
    svt_match = lookup_svt_definition(question) if _should_show_svt_definition(question) else None
    definition_payload = {"term": svt_match[0], "text": svt_match[1]} if svt_match else None

    if not retrieved:
        if definition_payload:
            return {
                "definition": definition_payload,
                "excerpts": [],
                "prompt_note": "Aucun extrait précis trouvé dans les documents actifs pour compléter cette définition.",
                "tone": "info",
            }
        return {
            "definition": None,
            "excerpts": [],
            "prompt_note": "Aucun passage pertinent trouvé dans les documents cochés.",
            "tone": "warning",
        }

    excerpts: List[Dict[str, str]] = []
    limit = 3 if _is_explicit_transversal_query(question) or mode == "compare" else 2
    for item in retrieved[:limit]:
        extrait = _best_sentences(item["text"], question, mode=mode, max_sentences=2)
        if extrait:
            excerpts.append({"title": item["doc_title"], "text": extrait})

    if not excerpts and not definition_payload:
        return {
            "definition": None,
            "excerpts": [],
            "prompt_note": "Aucun extrait lisible et pertinent trouvé dans les documents cochés.",
            "tone": "warning",
        }

    if mode == "compare" and len(excerpts) > 1:
        note = "À comparer : quelle différence d'idée ou de priorité voyez-vous entre ces passages ?"
        tone = "info"
    elif mode == "data_limits":
        note = "Limite des chiffres : quel public ou quelle information manque pour généraliser ce résultat ?"
        tone = "warning"
    elif mode == "critical":
        note = "Esprit critique : ces extraits énoncent-ils des faits vérifiables ou des choix / points de vue ?"
        tone = "info"
    elif _is_explicit_transversal_query(question) and len(excerpts) > 1:
        note = "Synthèse transversale : quel fil conducteur ou quelle complémentarité relie ces extraits ?"
        tone = "info"
    elif definition_payload:
        note = "À vérifier : comment les documents actifs illustrent-ils ou complètent-ils cette notion ?"
        tone = "success"
    else:
        note = "À nuancer : ces extraits couvrent-ils toute la notion demandée ou un seul aspect du document ?"
        tone = "info"

    return {
        "definition": definition_payload,
        "excerpts": excerpts,
        "prompt_note": note,
        "tone": tone,
    }


def build_response(
    question: str,
    retrieved: List[Dict[str, Any]],
    mode: str = "standard",
    current_theme: str = "",
) -> str:
    payload = build_structured_response(question, retrieved, mode=mode, current_theme=current_theme)
    parts: List[str] = []
    if payload.get("definition"):
        d = payload["definition"]
        parts.append(f"**Définition SVT ({d['term']}) :** {d['text']}")
    for exc in payload.get("excerpts", []):
        parts.append(f"**{exc['title']} :** {exc['text']}")
    if payload.get("prompt_note"):
        parts.append(f"**{payload['prompt_note']}**")
    return "\n\n".join(parts)


def find_local_image(theme_name: str, custom_path: str = "") -> Optional[Path]:
    theme = THEMES_SVT.get(theme_name, THEMES_SVT[DEFAULT_THEME])
    candidates: List[str] = []
    if custom_path.strip():
        candidates.append(custom_path.strip())
    theme_img = str(theme.get("image_path", "")).strip()
    if theme_img:
        candidates.append(theme_img)
    candidates.extend(LOCAL_IMAGE_CANDIDATES)

    seen = set()
    for rel in candidates:
        if rel in seen:
            continue
        seen.add(rel)
        p = Path(rel)
        if p.exists() and p.is_file():
            return p
    return None


def apply_theme(theme_name: str, reset_chat: bool = True) -> None:
    chosen = theme_name if theme_name in THEMES_SVT else DEFAULT_THEME
    theme_docs = get_theme_docs(chosen, include_startup=(chosen == ALL_PROGRAM_THEME))
    st.session_state.theme_name = chosen
    st.session_state.documents = theme_docs
    st.session_state.active_doc_ids = [d["id"] for d in theme_docs]
    if reset_chat:
        st.session_state.messages = []


def init_state() -> None:
    if "theme_name" not in st.session_state or st.session_state.theme_name not in THEMES_SVT:
        st.session_state.theme_name = DEFAULT_THEME

    startup_docs = load_startup_files()
    theme_docs = get_theme_docs(
        st.session_state.theme_name,
        include_startup=(st.session_state.theme_name == ALL_PROGRAM_THEME),
    )

    if "documents" not in st.session_state:
        if startup_docs:
            st.session_state.documents = startup_docs
        else:
            st.session_state.documents = theme_docs
    else:
        st.session_state.documents = sanitize_documents(
            st.session_state.get("documents"),
            fallback_docs=startup_docs if startup_docs else theme_docs,
        )

    valid_ids = {d["id"] for d in st.session_state.documents}
    raw_active = st.session_state.get("active_doc_ids")
    if not isinstance(raw_active, list):
        st.session_state.active_doc_ids = [d["id"] for d in st.session_state.documents]
    else:
        st.session_state.active_doc_ids = [doc_id for doc_id in raw_active if doc_id in valid_ids]

    if not isinstance(st.session_state.get("messages"), list):
        st.session_state.messages = []
    if "pending_turn" not in st.session_state:
        st.session_state.pending_turn = None
    if "image_path" not in st.session_state:
        st.session_state.image_path = ""


def run_turn(question: str, mode: str = "standard") -> None:
    st.session_state.messages.append({"role": "user", "content": question})
    current_theme = st.session_state.get("theme_name", DEFAULT_THEME)
    corpus = build_corpus(st.session_state.documents, st.session_state.active_doc_ids)
    if not corpus:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": "Cochez au moins un document dans la barre latérale gauche avant de lancer une analyse.",
                "structured": {
                    "definition": None,
                    "excerpts": [],
                    "prompt_note": "Aucun document actif sélectionné.",
                    "tone": "warning",
                },
                "sources": [],
            }
        )
        return

    retrieved = retrieve_chunks_cached(
        question, corpus, mode=mode, top_k=3, current_theme=current_theme
    )
    answer = build_response(question, retrieved, mode=mode, current_theme=current_theme)
    structured = build_structured_response(question, retrieved, mode=mode, current_theme=current_theme)
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "structured": structured,
            "sources": retrieved,
        }
    )


def render_assistant_message(msg: Dict[str, Any]) -> None:
    structured = msg.get("structured")
    if not isinstance(structured, dict):
        st.markdown(msg["content"])
        return

    definition = structured.get("definition")
    if isinstance(definition, dict):
        st.success(f"**🧬 Définition SVT — {definition['term']}** : {definition['text']}")

    for exc in structured.get("excerpts", []):
        st.markdown(f"**📄 {exc['title']} :** {exc['text']}")

    note = structured.get("prompt_note")
    tone = structured.get("tone", "info")
    if note:
        if tone == "warning":
            st.warning(f"💡 {note}")
        elif tone == "success":
            st.info(f"🔎 {note}")
        else:
            st.info(f"💡 {note}")


def main() -> None:
    st.set_page_config(
        page_title="Labo Révision & Esprit Critique — Terminale SVT",
        page_icon="🧪",
        layout="wide",
    )
    init_state()

    with st.sidebar:
        st.header("🎨 Thème & Ambiance")
        theme_options = list(THEMES_SVT.keys())
        selected_theme = st.selectbox(
            "Thème du programme (2026-2027)",
            options=theme_options,
            index=theme_options.index(st.session_state.theme_name),
        )
        if selected_theme != st.session_state.theme_name:
            apply_theme(selected_theme, reset_chat=True)
            st.rerun()

        st.session_state.image_path = st.text_input(
            "Image locale (optionnel)",
            value=st.session_state.image_path,
            placeholder="ex. assets/tout_le_programme.png",
        )

        st.divider()
        st.header("1. Documents actifs")
        st.caption("Cochez ou décochez les documents pour observer l'effet sur l'analyse.")

        selected_ids: List[str] = []
        for doc in st.session_state.documents:
            checked = st.checkbox(
                doc["title"],
                value=doc["id"] in st.session_state.active_doc_ids,
                key=f"chk_{doc['id']}",
            )
            if checked:
                selected_ids.append(doc["id"])
        st.session_state.active_doc_ids = selected_ids

        st.divider()
        st.header("2. Ajouter des documents")
        uploaded_files = st.file_uploader(
            "Importer (PDF, TXT, MD)",
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
        )
        if st.button("Ajouter les fichiers sélectionnés") and uploaded_files:
            existing_ids = {d["id"] for d in st.session_state.documents}
            added = False
            for up in uploaded_files:
                txt = extract_text_from_upload(up)
                if txt.strip():
                    base_id = re.sub(r"[^a-zA-Z0-9_-]", "_", up.name)
                    doc_id = base_id
                    n = 1
                    while doc_id in existing_ids:
                        doc_id = f"{base_id}_{n}"
                        n += 1
                    existing_ids.add(doc_id)
                    st.session_state.documents.append(
                        {"id": doc_id, "title": up.name, "content": txt}
                    )
                    st.session_state.active_doc_ids.append(doc_id)
                    added = True
            if added:
                st.rerun()

        st.divider()
        if st.button("Réinitialiser les documents du thème"):
            apply_theme(st.session_state.theme_name, reset_chat=False)
            st.rerun()

        if st.button("Effacer la conversation"):
            st.session_state.messages = []
            st.rerun()

    current_theme = THEMES_SVT[st.session_state.theme_name]
    st.markdown(
        f"""
        <div style="
            background: {current_theme['banner_bg']};
            color: white;
            padding: 1.1rem 1.4rem;
            border-radius: 14px;
            margin-bottom: 0.9rem;
        ">
            <div style="font-size: 1.45rem; font-weight: 700;">
                🧪 Labo SVT — {st.session_state.theme_name}
            </div>
            <div style="font-size: 0.95rem; opacity: 0.95; margin-top: 0.25rem;">
                {current_theme['tagline']}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    local_img = find_local_image(st.session_state.theme_name, st.session_state.image_path)
    if local_img is not None:
        st.image(str(local_img), caption=f"Illustration locale : {local_img.name}", use_container_width=True)

    c1, c2 = st.columns(2)
    c1.metric("Documents actifs", f"{len(st.session_state.active_doc_ids)} / {len(st.session_state.documents)}")
    c2.metric("Notions SVT prêtes", len(SVT_DEFINITIONS))

    if st.session_state.theme_name == ALL_PROGRAM_THEME:
        if st.button(
            "🔗 Question transversale type : lien entre régulation, énergie et adaptation",
            use_container_width=True,
        ):
            st.session_state.pending_turn = {
                "question": (
                    "Question transversale : quel lien entre régulation, énergie et adaptation "
                    "dans les différents chapitres du programme de SVT ?"
                ),
                "mode": "standard",
            }

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button(QUICK_PROMPTS["esprit_critique"]["button"], use_container_width=True):
            st.session_state.pending_turn = QUICK_PROMPTS["esprit_critique"]
    with col2:
        if st.button(QUICK_PROMPTS["comparer_sources"]["button"], use_container_width=True):
            st.session_state.pending_turn = QUICK_PROMPTS["comparer_sources"]
    with col3:
        if st.button(QUICK_PROMPTS["limites_donnees"]["button"], use_container_width=True):
            st.session_state.pending_turn = QUICK_PROMPTS["limites_donnees"]

    if st.session_state.pending_turn is not None:
        turn = st.session_state.pending_turn
        st.session_state.pending_turn = None
        run_turn(question=turn["question"], mode=turn["mode"])
        st.rerun()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant":
                render_assistant_message(msg)
            else:
                st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("sources"):
                with st.expander("Voir les extraits utilisés"):
                    for idx, src in enumerate(msg["sources"], start=1):
                        st.markdown(
                            f"**[Source {idx}] {src['doc_title']}** *(extrait {src['chunk_index']})*"
                        )
                        st.write(src["text"])

    typed = st.chat_input(
        "Pose une question (ou une question transversale / une notion ex. 'glycémie', 'le Moho')..."
    )
    if typed:
        run_turn(question=typed, mode="standard")
        st.rerun()


if __name__ == "__main__":
    main()
