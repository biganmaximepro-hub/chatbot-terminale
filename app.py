import os
import re
from typing import List, Dict, Any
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

QUICK_PROMPTS = {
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
        end = start + chunk_size
        chunk = cleaned[start:end].strip()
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
    raw_bytes = uploaded_file.read()
    return raw_bytes.decode("utf-8", errors="ignore")


def build_corpus(documents: List[Dict[str, Any]], active_ids: List[str]) -> List[Dict[str, Any]]:
    corpus = []
    for doc in documents:
        if doc["id"] not in active_ids:
            continue
        chunks = chunk_text(doc["content"])
        for i, ch in enumerate(chunks, start=1):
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
    doc_vectors = matrix[:-1]
    query_vector = matrix[-1]
    scores = cosine_similarity(query_vector, doc_vectors).flatten()

    ranked_indices = scores.argsort()[::-1][: min(top_k, len(corpus))]
    results = []
    for idx in ranked_indices:
        item = dict(corpus[idx])
        item["score"] = float(scores[idx])
        results.append(item)
    return results


def build_demo_response(question: str, retrieved: List[Dict[str, Any]], mode: str = "standard") -> str:
    if not retrieved:
        return (
            "Aucun extrait pertinent n'a pu être sélectionné dans les documents actuellement cochés. "
            "Cochez au moins un document dans la barre latérale ou reformulez votre demande."
        )

    lines = [
        "**Mode démonstration actif (aucune clé API configurée)** — voici une structuration guidée à partir des extraits actifs :\n"
    ]

    if mode == "critical":
        lines.append("1. **Ce qui est appuyé par les extraits sélectionnés :**")
    elif mode == "compare":
        lines.append("1. **Mise en regard des extraits sélectionnés :**")
    elif mode == "data_limits":
        lines.append("1. **Lecture critique des chiffres et limites méthodologiques :**")
    else:
        lines.append("1. **Repères issus des documents cochés :**")

    for i, item in enumerate(retrieved, start=1):
        lines.append(f"- **[Source {i} — {item['doc_title']}]** : {item['text']}")

    lines.append("\n2. **Pistes de vérification pour l'élève :**")
    if mode == "compare":
        lines.append(
            "- Comparez les arguments et le vocabulaire d'une source à l'autre : qu'est-ce qui converge et qu'est-ce qui entre en tension ?"
        )
    elif mode == "data_limits":
        lines.append(
            "- Repérez la taille de l'échantillon, le public interrogé, les variables absentes et ce que la statistique ne permet pas de généraliser."
        )
    else:
        lines.append(
            "- Vérifiez ce qui est affirmé avec certitude, ce qui reste un point de vue ou une hypothèse, et ce qui manque dans les documents cochés."
        )

    lines.append(f"\n*Demande traitée :* {question}")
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

    mode_instructions = {
        "standard": "Réponds de façon claire, structurée et pédagogique à partir des sources fournies.",
        "critical": (
            "Adopte une démarche d'esprit critique : distingue faits, arguments et hypothèses ; "
            "signale les nuances, les limites des sources et ce qui n'est pas établi par les extraits."
        ),
        "compare": (
            "Structure ta réponse en comparant les sources : points communs / complémentarités, "
            "divergences ou tensions argumentatives, et limites de chaque point de vue."
        ),
        "data_limits": (
            "Concentre-toi sur l'analyse des données et des limites méthodologiques : ce que les chiffres "
            "montrent réellement, ce qu'ils ne permettent pas de conclure, biais d'échantillon ou variables manquantes."
        ),
    }

    system_prompt = (
        "Tu es un assistant pédagogique pour des élèves de Terminale. "
        "Tu dois t'appuyer prioritairement sur les sources fournies. "
        "Cite les sources sous la forme [Source 1], [Source 2], etc. "
        "Si une information ne figure pas dans les sources actives, indique-le clairement au lieu d'inventer. "
        + mode_instructions.get(mode, mode_instructions["standard"])
    )

    user_prompt = (
        f"Consigne / Question : {question}\n\n"
        f"Documents actifs (extraits sélectionnés) :\n{sources_block}"
    )

    response = client.responses.create(
        model=model_name,
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.output_text


def init_state() -> None:
    if "documents" not in st.session_state:
        st.session_state.documents = list(SAMPLE_DOCS)
    if "active_doc_ids" not in st.session_state:
        st.session_state.active_doc_ids = [d["id"] for d in SAMPLE_DOCS]
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_turn" not in st.session_state:
        st.session_state.pending_turn = None


def process_user_turn(question: str, mode: str = "standard", api_key: str = "", model_name: str = "gpt-4o-mini") -> None:
    st.session_state.messages.append({"role": "user", "content": question})

    corpus = build_corpus(st.session_state.documents, st.session_state.active_doc_ids)
    if not corpus:
        assistant_msg = (
            "Aucun document n'est actuellement coché dans la barre latérale. "
            "Cochez au moins un document pour que je puisse m'appuyer sur des sources."
        )
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": assistant_msg,
                "sources": [],
            }
        )
        return

    retrieved = retrieve_chunks(question, corpus, top_k=5)

    if api_key.strip():
        try:
            answer = generate_llm_response(
                api_key=api_key.strip(),
                model_name=model_name,
                question=question,
                retrieved=retrieved,
                mode=mode,
            )
        except Exception as exc:
            answer = (
                f"Erreur lors de l'appel API ({exc}). "
                "Voici un repli en mode démonstration sur les extraits sélectionnés :\n\n"
                + build_demo_response(question, retrieved, mode=mode)
            )
    else:
        answer = build_demo_response(question, retrieved, mode=mode)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "sources": retrieved,
        }
    )


def main() -> None:
    st.set_page_config(
        page_title="Chatbot Pédagogique — Terminale",
        page_icon="🎓",
        layout="wide",
    )
    init_state()

    env_key = os.getenv("OPENAI_API_KEY", "")

    with st.sidebar:
        st.header("1. Documents actifs")
        st.caption("Cochez ou décochez les sources pour observer l'impact sur les réponses.")

        selected_ids = []
        for doc in st.session_state.documents:
            is_checked = doc["id"] in st.session_state.active_doc_ids
            checked = st.checkbox(doc["title"], value=is_checked, key=f"chk_{doc['id']}")
            if checked:
                selected_ids.append(doc["id"])
        st.session_state.active_doc_ids = selected_ids

        st.divider()
        st.header("2. Ajouter des documents")
        uploaded_files = st.file_uploader(
            "Importer des fichiers (PDF, TXT, MD)",
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
        )
        if st.button("Ajouter les fichiers sélectionnés") and uploaded_files:
            existing_ids = {d["id"] for d in st.session_state.documents}
            for up in uploaded_files:
                text_content = extract_text_from_upload(up)
                if text_content.strip():
                    base_id = re.sub(r"[^a-zA-Z0-9_-]", "_", up.name)
                    doc_id = base_id
                    counter = 1
                    while doc_id in existing_ids:
                        doc_id = f"{base_id}_{counter}"
                        counter += 1
                    existing_ids.add(doc_id)
                    st.session_state.documents.append(
                        {
                            "id": doc_id,
                            "title": up.name,
                            "content": text_content,
                        }
                    )
                    st.session_state.active_doc_ids.append(doc_id)
            st.rerun()

        st.divider()
        st.header("3. Paramètres IA (optionnel)")
        if env_key:
            st.success("Clé API détectée dans les variables d'environnement / Secrets.")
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

    st.markdown("**Actions rapides d'analyse :**")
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
        process_user_turn(
            question=turn["question"],
            mode=turn["mode"],
            api_key=api_key,
            model_name=model_name,
        )
        st.rerun()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("sources"):
                with st.expander("Voir les extraits utilisés"):
                    for idx, src in enumerate(msg["sources"], start=1):
                        st.markdown(
                            f"**[Source {idx}] {src['doc_title']}** *(extrait {src['chunk_index']})*"
                        )
                        st.write(src["text"])

    typed_question = st.chat_input("Posez une question sur les documents cochés...")
    if typed_question:
        process_user_turn(
            question=typed_question,
            mode="standard",
            api_key=api_key,
            model_name=model_name,
        )
        st.rerun()


if __name__ == "__main__":
    main()
