import re
from typing import Any, Dict, List
import streamlit as st
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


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


def extract_text_from_upload(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages_text: List[str] = []
        for idx, page in enumerate(reader.pages, start=1):
            txt = page.extract_text() or ""
            txt = re.sub(r"\s+", " ", txt).strip()
            if txt:
                pages_text.append(f"[Page {idx}] {txt}")
        return "\n".join(pages_text)
    raw = uploaded_file.read().decode("utf-8", errors="ignore")
    return re.sub(r"\s+", " ", raw).strip()


def sanitize_documents(raw_docs: Any) -> List[Dict[str, str]]:
    if not isinstance(raw_docs, list):
        return [dict(d) for d in SAMPLE_DOCS]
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
    return valid if valid else [dict(d) for d in SAMPLE_DOCS]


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
                }
            )
    return corpus


def retrieve_chunks(query: str, corpus: List[Dict[str, Any]], top_k: int = 4) -> List[Dict[str, Any]]:
    if not corpus:
        return []
    texts = [item["text"] for item in corpus]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(texts + [query])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
    ranked = scores.argsort()[::-1][: min(top_k, len(corpus))]
    return [dict(corpus[idx], score=float(scores[idx])) for idx in ranked]


def build_response(question: str, retrieved: List[Dict[str, Any]], mode: str = "standard") -> str:
    if not retrieved:
        return (
            "Aucun extrait pertinent n'a été trouvé dans les documents cochés. "
            "Cochez au moins un document dans la barre latérale gauche ou essayez d'autres mots-clés."
        )

    by_doc: Dict[str, List[str]] = {}
    for item in retrieved:
        title = item["doc_title"]
        txt = item["text"].strip()
        if txt not in by_doc.setdefault(title, []):
            by_doc[title].append(txt)

    if mode == "compare":
        header = "### Mise en parallèle des sources cochées"
        guide = (
            "**À comparer en classe :** repérez ce qui converge entre les sources, "
            "ce qui diverge ou s'oppose, et quel rôle joue chaque document (cours, prise de position, données)."
        )
    elif mode == "data_limits":
        header = "### Lecture des chiffres et limites des données"
        guide = (
            "**Points de vigilance sur les données :** vérifiez le public concerné, "
            "la taille et le mode de recueil (déclaratif, échantillon local), les variables absentes "
            "et ce que les chiffres ne permettent pas de généraliser."
        )
    elif mode == "critical":
        header = "### Analyse critique à partir des extraits cochés"
        guide = (
            "**Pistes d'esprit critique :** distinguez ce qui est un fait établi ou une donnée "
            "de ce qui relève d'un argument ou d'une hypothèse, et notez ce que ces extraits ne disent pas."
        )
    else:
        header = "### Repères extraits des documents cochés"
        guide = (
            "**Vérification conseillée :** ouvrez *Voir les extraits utilisés* sous cette réponse "
            "pour contrôler le contexte exact de chaque passage."
        )

    lines = [header, ""]
    for idx, (title, passages) in enumerate(by_doc.items(), start=1):
        merged = " ".join(passages)
        lines.append(f"- **Source {idx} — {title} :** {merged}")

    lines.extend(["", guide, "", f"*Demande :* {question}"])
    return "\n".join(lines)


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


def run_turn(question: str, mode: str = "standard") -> None:
    st.session_state.messages.append({"role": "user", "content": question})
    corpus = build_corpus(st.session_state.documents, st.session_state.active_doc_ids)
    if not corpus:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": "Cochez au moins un document dans la barre latérale gauche avant de lancer une analyse.",
                "sources": [],
            }
        )
        return

    retrieved = retrieve_chunks(question, corpus, top_k=4)
    answer = build_response(question, retrieved, mode=mode)
    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": retrieved})


def main() -> None:
    st.set_page_config(
        page_title="Chatbot Pédagogique — Terminale",
        page_icon="🎓",
        layout="wide",
    )
    init_state()

    with st.sidebar:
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
        if st.button("Réinitialiser les documents de démo"):
            st.session_state.documents = [dict(d) for d in SAMPLE_DOCS]
            st.session_state.active_doc_ids = [d["id"] for d in SAMPLE_DOCS]
            st.rerun()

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
        run_turn(question=turn["question"], mode=turn["mode"])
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

    typed = st.chat_input("Posez une question sur les documents cochés...")
    if typed:
        run_turn(question=typed, mode="standard")
        st.rerun()


if __name__ == "__main__":
    main()
