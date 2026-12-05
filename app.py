from pathlib import Path
import re
import unicodedata
from typing import Any, Dict, List, Optional, Tuple
import streamlit as st
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from svt_lexique import SVT_DEFINITIONS, SVT_SYNONYMS


SAMPLE_DOCS: List[Dict[str, str]] = [
    {
        "id": "cours_transition",
        "title": "Cours — Transition énergétique et mix électrique",
        "content": (
            "La transition énergétique vise à faire évoluer le système énergétique, notamment "
            "le mix électrique, vers moins d'émissions de gaz à effet de serre tout en "
            "sécurisant l'approvisionnement. Un mix électrique combine plusieurs sources de "
            "production (hydraulique, nucléaire, éolien, solaire, gaz) pour équilibrer en "
            "permanence l'offre et la demande. L'intermittence de certaines énergies "
            "renouvelables nécessite des moyens de pilotage, du stockage ou des "
            "interconnexions régionales afin d'éviter les ruptures d'approvisionnement."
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

THEMES_SVT: Dict[str, Dict[str, Any]] = {
    "Réflexes 🧠": {
        "banner_bg": "linear-gradient(120deg, #0284c7 0%, #4f46e5 100%)",
        "tagline": "Neurophysiologie — arc réflexe, fuseau neuromusculaire et codage en fréquence.",
        "image_path": "assets/reflexes.png",
        "docs": [
            {
                "id": "cours_reflexe_myotatique",
                "title": "Cours — Le réflexe myotatique",
                "content": (
                    "Le réflexe myotatique est la contraction involontaire et rapide d'un muscle "
                    "en réponse à son propre étirement. Le fuseau neuromusculaire détecte "
                    "l'étirement et envoie un message nerveux sensitif vers la moelle épinière, "
                    "qui commande en retour la contraction du muscle étiré."
                ),
            },
            {
                "id": "exp_codage_pa",
                "title": "Données — Fréquence des potentiels d'action selon l'étirement",
                "content": (
                    "Lorsqu'un muscle est soumis à un étirement croissant (faible, moyen, fort), "
                    "l'amplitude de chaque potentiel d'action reste constante mais la fréquence "
                    "des potentiels d'action augmente. L'expérience porte sur une préparation "
                    "isolée en laboratoire et ne montre pas le comportement global du mouvement."
                ),
            },
        ],
    },
    "Génétique 🧬": {
        "banner_bg": "linear-gradient(120deg, #0d9488 0%, #2563eb 100%)",
        "tagline": "Génome & expression — allèles, mutations, épissage alternatif et régulation.",
        "image_path": "assets/genetique.png",
        "docs": [
            {
                "id": "cours_expression_genes",
                "title": "Cours — De l'ADN au phénotype et régulation",
                "content": (
                    "Un gène est une séquence d'ADN pouvant exister sous plusieurs allèles. "
                    "L'expression génétique fait intervenir la transcription, l'épissage "
                    "alternatif et la traduction, tandis que des mécanismes épigénétiques "
                    "modulent l'accessibilité de la chromatine sans changer la séquence d'ADN."
                ),
            },
            {
                "id": "cas_phenotype",
                "title": "Étude de cas — Lien génotype, environnement et phénotype",
                "content": (
                    "Deux individus partageant le même allèle peuvent présenter des phénotypes "
                    "différents selon l'environnement ou les marques épigénétiques. Une analyse "
                    "sur un seul caractère ne permet pas de conclure sur l'ensemble du génome."
                ),
            },
        ],
    },
    "Géologie ⛰️": {
        "banner_bg": "linear-gradient(120deg, #b45309 0%, #7c2d12 100%)",
        "tagline": "Géologie continentale — Moho, isostasie, racine crustale et collision.",
        "image_path": "assets/geologie.png",
        "docs": [
            {
                "id": "cours_collision_isostasie",
                "title": "Cours — Collision continentale et équilibre isostatique",
                "content": (
                    "La collision continentale entraîne un épaississement de la croûte "
                    "continentale et la formation d'une racine crustale en profondeur. "
                    "L'isostasie décrit l'équilibre mécanique entre la lithosphère et "
                    "l'asthénosphère sous-jacente, repéré notamment par la profondeur du Moho."
                ),
            },
            {
                "id": "donnees_sismiques",
                "title": "Données — Profil sismique et relief de surface",
                "content": (
                    "Les mesures de vitesses des ondes sismiques permettent de localiser le Moho "
                    "à plus de 40-50 km sous certaines chaînes récentes. Ces profils ponctuels "
                    "doivent être croisés avec d'autres mesures pour reconstituer l'histoire complète."
                ),
            },
        ],
    },
    "Climat 🌍": {
        "banner_bg": "linear-gradient(120deg, #15803d 0%, #0f766e 100%)",
        "tagline": "Climat & transition — albédo, effet de serre, paléoclimats et mix énergétique.",
        "image_path": "assets/climat.png",
        "docs": SAMPLE_DOCS,
    },
}

DEFAULT_THEME = "Climat 🌍"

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
            extra.extend(SYNONYMS[tok])
    hint = MODE_HINTS.get(mode, "")
    return f"{norm_q} {' '.join(extra)} {hint}".strip()


def _split_clean_sentences(text: str) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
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
        restored = part.replace("<DOT>", ".").strip()
        if len(restored) >= 20 and not re.search(r"\s+[.!?]$", restored):
            if not restored.endswith((".", "!", "?")):
                restored += "."
            result.append(restored)
    return result


def _best_sentences(text: str, query: str, mode: str = "standard", max_sentences: int = 1) -> str:
    sentences = _split_clean_sentences(text)
    if not sentences:
        return re.sub(r"\s+", " ", text).strip()

    expanded_norm = normalize_text(expand_query(query, mode=mode))
    q_words = {w for w in re.findall(r"[a-z0-9]{3,}", expanded_norm)}
    if not q_words:
        return " ".join(sentences[:max_sentences])

    scored = []
    for idx, s in enumerate(sentences):
        s_words = {w for w in re.findall(r"[a-z0-9]{3,}", normalize_text(s))}
        overlap = len(q_words & s_words)
        scored.append((overlap, -idx, s))
    scored.sort(reverse=True)

    chosen = [s for overlap, _, s in scored[:max_sentences] if overlap > 0]
    if not chosen:
        chosen = sentences[:max_sentences]
    return " ".join(chosen)


def chunk_text(text: str, chunk_size: int = 750, overlap: int = 120) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: List[str] = []
    start = 0
    step = max(1, chunk_size - overlap)
    while start < len(cleaned):
        end = start + chunk_size
        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += step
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


def get_theme_docs(theme_name: str) -> List[Dict[str, str]]:
    theme = THEMES_SVT.get(theme_name, THEMES_SVT[DEFAULT_THEME])
    raw_docs = theme.get("docs", SAMPLE_DOCS)
    return [dict(d) for d in raw_docs]


def sanitize_documents(raw_docs: Any, fallback_docs: Optional[List[Dict[str, str]]] = None) -> List[Dict[str, str]]:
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


def retrieve_chunks(
    query: str,
    corpus: List[Dict[str, Any]],
    mode: str = "standard",
    top_k: int = 2,
) -> List[Dict[str, Any]]:
    if not corpus:
        return []

    expanded = expand_query(query, mode=mode)
    q_tokens = {w for w in re.findall(r"[a-z0-9]{4,}", expanded)}
    texts = [item["norm_text"] for item in corpus]
    is_def = _should_show_svt_definition(query)

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform(texts + [expanded])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()

    boosted_scores = []
    for idx, base_score in enumerate(scores):
        item_tokens = set(re.findall(r"[a-z0-9]{4,}", texts[idx]))
        bonus = 0.05 * len(q_tokens & item_tokens)
        if is_def and _is_course_doc(corpus[idx]):
            bonus += 0.12
        boosted_scores.append(float(base_score) + bonus)

    ranked = sorted(range(len(corpus)), key=lambda i: boosted_scores[i], reverse=True)[: min(top_k, len(corpus))]
    return [dict(corpus[idx], score=boosted_scores[idx]) for idx in ranked]


def build_structured_response(
    question: str,
    retrieved: List[Dict[str, Any]],
    mode: str = "standard",
) -> Dict[str, Any]:
    if not retrieved:
        return {
            "definition": None,
            "excerpts": [],
            "prompt_note": "Aucun passage trouvé dans les documents cochés.",
            "tone": "warning",
        }

    top_item = retrieved[0]
    extrait = _best_sentences(top_item["text"], question, mode=mode, max_sentences=1)

    if mode == "compare" and len(retrieved) > 1:
        second = _best_sentences(retrieved[1]["text"], question, mode=mode, max_sentences=1)
        return {
            "definition": None,
            "excerpts": [
                {"title": top_item["doc_title"], "text": extrait},
                {"title": retrieved[1]["doc_title"], "text": second},
            ],
            "prompt_note": "À comparer : quelle différence d'idée ou de priorité voyez-vous entre ces deux passages ?",
            "tone": "info",
        }
    if mode == "data_limits":
        return {
            "definition": None,
            "excerpts": [{"title": top_item["doc_title"], "text": extrait}],
            "prompt_note": "Limite des chiffres : quel public ou quelle information manque pour généraliser ce résultat ?",
            "tone": "warning",
        }
    if mode == "critical":
        return {
            "definition": None,
            "excerpts": [{"title": top_item["doc_title"], "text": extrait}],
            "prompt_note": "Esprit critique : cette phrase énonce-t-elle un fait vérifiable ou un choix / point de vue ?",
            "tone": "info",
        }
    if _should_show_svt_definition(question):
        svt_match = lookup_svt_definition(question)
        if svt_match is not None:
            term_key, definition_text = svt_match
            return {
                "definition": {"term": term_key, "text": definition_text},
                "excerpts": [{"title": top_item["doc_title"], "text": extrait}],
                "prompt_note": "À vérifier : comment ce document actif illustre-t-il ou complète-t-il cette notion ?",
                "tone": "success",
            }
        return {
            "definition": None,
            "excerpts": [{"title": top_item["doc_title"], "text": extrait}],
            "prompt_note": "Piste issue du document : cette phrase définit-elle la notion demandée ou décrit-elle seulement un mécanisme associé ?",
            "tone": "info",
        }
    return {
        "definition": None,
        "excerpts": [{"title": top_item["doc_title"], "text": extrait}],
        "prompt_note": "À nuancer : cet extrait couvre-t-il toute la notion demandée ou un seul aspect du document ?",
        "tone": "info",
    }


def build_response(question: str, retrieved: List[Dict[str, Any]], mode: str = "standard") -> str:
    payload = build_structured_response(question, retrieved, mode=mode)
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
    theme_docs = get_theme_docs(chosen)
    st.session_state.theme_name = chosen
    st.session_state.documents = theme_docs
    st.session_state.active_doc_ids = [d["id"] for d in theme_docs]
    if reset_chat:
        st.session_state.messages = []


def init_state() -> None:
    if "theme_name" not in st.session_state or st.session_state.theme_name not in THEMES_SVT:
        st.session_state.theme_name = DEFAULT_THEME

    theme_docs = get_theme_docs(st.session_state.theme_name)
    st.session_state.documents = sanitize_documents(st.session_state.get("documents"), fallback_docs=theme_docs)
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

    retrieved = retrieve_chunks(question, corpus, mode=mode, top_k=2)
    answer = build_response(question, retrieved, mode=mode)
    structured = build_structured_response(question, retrieved, mode=mode)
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
        page_title="Labo Révision & Esprit Critique — Terminale",
        page_icon="🧪",
        layout="wide",
    )
    init_state()

    with st.sidebar:
        st.header("🎨 Thème & Ambiance")
        theme_options = list(THEMES_SVT.keys())
        selected_theme = st.selectbox(
            "Chapitre / thème visuel",
            options=theme_options,
            index=theme_options.index(st.session_state.theme_name),
        )
        if selected_theme != st.session_state.theme_name:
            apply_theme(selected_theme, reset_chat=True)
            st.rerun()

        st.session_state.image_path = st.text_input(
            "Image locale (optionnel)",
            value=st.session_state.image_path,
            placeholder="ex. assets/reflexes.png",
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

    typed = st.chat_input("Pose une question ou tape une notion (ex. 'glycémie', 'le Moho')...")
    if typed:
        run_turn(question=typed, mode="standard")
        st.rerun()


if __name__ == "__main__":
    main()
