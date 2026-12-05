import os
import re
from typing import Any, Dict, List
import streamlit as st
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


SAMPLE_DOCS: List[Dict[str, str]] = [
    {
        "id": "cours_transition",
        "title": "Cours — Transition énergétique et mix électrique",
        "content": (
            "Un mix électrique combine plusieurs sources de production (hydraulique, nucléaire, "
            "éolien, solaire, gaz) pour équilibrer en permanence l'offre et la demande. "
            "L'intermittence de certaines énergies renouvelables nécessite des moyens de pilotage, "
            "du stockage ou des interconnexions régionales afin d'éviter les ruptures d'approvisionnement."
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

QUICK_PROMPTS: Dict[str, Dict[str, str]] = {
    "esprit_critique": {
        "button": "🔍 Esprit critique",
        "question": (
            "Analyse de manière critique ce que disent (et ne disent pas) les documents actifs : "
            "repère les affirmations à nuancer, les présupposés et les informations manquantes."
        ),
        "mode": "critical",
    },
    "comparer_sources": {
        "button": "⚖️ Comparer les sources",
        "question": (
            "Compare les documents actifs entre eux : identifie les points de convergence, "
            "les divergences ou tensions d'arguments et le rôle de chaque source."
        ),
        "mode": "compare",
    },
    "limites_donnees": {
        "button": "📊 Limites des données",
        "question": (
            "Examine les données chiffrées ou enquêtes présentes dans les documents actifs : "
            "distingue ce que les chiffres montrent vraiment de ce qu'ils ne permettent pas de conclure "
            "(biais, échantillon, variables manquantes)."
        ),
        "mode": "data_limits",
    },
}


def chunk_text(text: str, chunk_size: int = 450, overlap: int = 80) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]
    chunks = []
    start = 0
    step = max(1, chunk_size - overlap)
    while start < len(cleaned):
        chunk = cleaned[start : start + chunk_size].strip()
        if chunk:
            chunks.append(chunk)
        start += step
    return chunks


def extract_text_from_upload(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages_text = []
        for idx, page in enumerate(reader.pages, start=1):
            txt = page.extract_text() or ""
            if txt.strip():
                pages_text.append(f"[Page {idx}] {txt.strip()}")
        return "\n".join(pages_text)
    return uploaded_file.read().decode("utf-8", errors="ignore")


def sanitize_documents(raw_docs: Any) -> List[Dict[str, str]]:
    if not isinstance(raw_docs, list):
        return [dict(d) for d in SAMPLE_DOCS]
    valid = []
    for d in raw_docs:
        if (
            isinstance(d, dict)
            and isinstance(d.get("id"), str)
            and isinstance(d.get("title"), str)
            and isinstance(d.get("content"), str)
        ):
            valid.append({"id": d["id"], "title": d["title"], "content": d["content"]})
    return valid if valid else [dict(d) for d in SAMPLE_DOCS]


def build_corpus(documents: List[Dict[str, str]], active_ids: List[str]) -> List[Dict[str, Any]]:
    corpus = []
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
                }
            )
    return corpus


def retrieve_chunks(query: str, corpus: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
    if not corpus:
        return []
    texts = [item["text"] for item in corpus]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(texts + [query])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
    ranked = scores.argsort()[::-1][: min(top_k, len(corpus))]
    return [dict(corpus[idx], score=float(scores[idx])) for idx in ranked]


def build_demo_response(question: str, retrieved: List[Dict[str, Any]], mode: str = "standard") -> str:
    if not retrieved:
        return "Aucun extrait trouvé dans les documents cochés."
    lines = [
        "**Mode démonstration (sans clé API)** — extraits sélectionnés :\n"
    ]
    for i, item in enumerate(retrieved, start=1):
        lines.append(f"- **[Source {i} — {item['doc_title']}]** : {item['text']}")
    lines.append(f"\n*Question / action :* {question} *(mode : {mode})*")
    return "\n".join(lines)


def generate_llm_response(
    api_key: str,
    model_name: str,
    question: str,
    retrieved: List[Dict[str, Any]],
    mode: str = "standard",
) -> str:
    if OpenAI is None:
        raise RuntimeError("Le paquet 'openai' n'est pas installé.")
    client = OpenAI(api_key=api_key)
    sources_block = "\n\n".join(
        f"[Source {i}] Titre : {item['doc_title']}\nExtrait : {item['text']}"
        for i, item in enumerate(retrieved, start=1)
    )
    instructions = {
        "standard": "Réponds clairement et pédagogiquement à partir des sources.",
        "critical": "Repère faits, arguments, nuances, limites et informations manquantes dans les sources.",
        "compare": "Compare les sources : points communs, divergences et rôle de chacune.",
        "data_limits": "Analyse les chiffres : ce qu'ils montrent vraiment et ce qu'ils ne permettent pas de conclure.",
    }
    system_prompt = (
        "Tu es un assistant pédagogique pour des élèves de Terminale. "
        "Appuie-toi prioritairement sur les sources fournies, cite [Source 1], etc., "
        "et signale ce qui manque. " + instructions.get(mode, instructions["standard"])
    )
    user_prompt = f"Demande : {question}\n\nSources :\n{sources_block}"
    response = client.responses.create(
        model=model_name,
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.output_text


def init_state() -> None:
    st.session_state.documents = sanitize_documents(st.session_state.get("documents"))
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


def run_turn(question: str, mode: str, api_key: str, model_name: str) -> None:
    st.session_state.messages.append({"role": "user", "content": question})
    corpus = build_corpus(st.session_state.documents, st.session_state.active_doc_ids)
    if not corpus:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": "Cochez au moins un document dans la barre latérale gauche.",
                "sources": [],
            }
        )
        return

    retrieved = retrieve_chunks(question, corpus, top_k=5)
    if api_key.strip():
        try:
            answer = generate_llm_response(api_key.strip(), model_name, question, retrieved, mode=mode)
        except Exception as exc:
            answer = f"Erreur API ({exc}). Repli démonstration :\n\n" + build_demo_response(
                question, retrieved, mode=mode
            )
    else:
        answer = build_demo_response(question, retrieved, mode=mode)

    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": retrieved})


def main() -> None:
    st.set_page_config(page_title="Chatbot Pédagogique — Terminale", page_icon="🎓", layout="wide")
    init_state()
    env_key = os.getenv("OPENAI_API_KEY", "")

    with st.sidebar:
        st.header("1. Documents actifs")
        selected_ids = []
        for doc in st.session_state.documents:
            if st.checkbox(doc["title"], value=doc["id"] in st.session_state.active_doc_ids, key=f"chk_{doc['id']}"):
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
                    st.session_state.documents.append({"id": doc_id, "title": up.name, "content": txt})
                    st.session_state.active_doc_ids.append(doc_id)
            st.rerun()

        st.divider()
        st.header("3. Clé API (optionnel)")
        if env_key:
            st.success("Clé API détectée dans les Secrets.")
            api_key = env_key
        else:
            api_key = st.text_input("Clé API OpenAI", type="password", placeholder="sk-...")
        model_name = st.selectbox("Modèle", ["gpt-4o-mini", "gpt-4.1-mini"], index=0)

        if st.button("Effacer la conversation"):
            st.session_state.messages = []
            st.rerun()

    st.title("Assistant de révision et d'esprit critique — Terminale")
    st.caption(
        f"{len(st.session_state.active_doc_ids)} document(s) actif(s) sur {len(st.session_state.documents)} disponible(s)."
    )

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
        run_turn(turn["question"], turn["mode"], api_key, model_name)
        st.rerun()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("sources"):
                with st.expander("Voir les extraits utilisés"):
                    for idx, src in enumerate(msg["sources"], start=1):
                        st.markdown(f"**[Source {idx}] {src['doc_title']}** *(extrait {src['chunk_index']})*")
                        st.write(src["text"])

    typed = st.chat_input("Posez une question sur les documents cochés...")
    if typed:
        run_turn(typed, "standard", api_key, model_name)
        st.rerun()


if __name__ == "__main__":
    main()
