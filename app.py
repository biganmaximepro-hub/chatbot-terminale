import os
import re
import uuid
from dataclasses import dataclass, field
from typing import List, Tuple

import streamlit as st
from pypdf import PdfReader

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

try:
    from openai import OpenAI

    HAS_OPENAI_SDK = True
except ImportError:
    HAS_OPENAI_SDK = False


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    doc_title: str
    text: str
    page: int | None = None


@dataclass
class DocumentItem:
    doc_id: str
    title: str
    active: bool = True
    chunks: List[Chunk] = field(default_factory=list)


def extract_pages_from_upload(uploaded_file) -> List[Tuple[int | None, str]]:
    """Extrait le texte d'un fichier PDF, TXT ou MD sous forme de liste (page, texte)."""
    filename = uploaded_file.name.lower()
    raw_bytes = uploaded_file.getvalue()

    if filename.endswith(".pdf"):
        import io

        reader = PdfReader(io.BytesIO(raw_bytes))
        pages = []
        for idx, page in enumerate(reader.pages, start=1):
            txt = page.extract_text() or ""
            txt = re.sub(r"\s+", " ", txt).strip()
            if txt:
                pages.append((idx, txt))
        return pages

    # TXT ou MD
    text = raw_bytes.decode("utf-8", errors="replace")
    text = re.sub(r"\s+", " ", text).strip()
    return [(None, text)] if text else []


def make_chunks(
    doc_id: str,
    doc_title: str,
    pages: List[Tuple[int | None, str]],
    chunk_size: int = 550,
    overlap: int = 90,
) -> List[Chunk]:
    """Découpe le texte en extraits avec chevauchement pour préserver le contexte."""
    chunks: List[Chunk] = []
    step = max(100, chunk_size - overlap)
    counter = 1

    for page_num, full_text in pages:
        for start in range(0, len(full_text), step):
            segment = full_text[start : start + chunk_size].strip()
            if len(segment) < 40:
                continue
            chunks.append(
                Chunk(
                    chunk_id=f"{doc_id}_c{counter}",
                    doc_id=doc_id,
                    doc_title=doc_title,
                    text=segment,
                    page=page_num,
                )
            )
            counter += 1
            if start + chunk_size >= len(full_text):
                break

    return chunks


def add_document_from_text(title: str, content: str) -> None:
    """Ajoute un document textuel à la session."""
    clean = re.sub(r"\s+", " ", content).strip()
    if not clean:
        return
    doc_id = f"doc_{uuid.uuid4().hex[:8]}"
    chunks = make_chunks(doc_id, title, [(None, clean)])
    st.session_state.documents.append(
        DocumentItem(doc_id=doc_id, title=title, active=True, chunks=chunks)
    )


def init_demo_corpus() -> None:
    """Charge un jeu de documents d'exemple pour tester immédiatement l'esprit critique et les données."""
    add_document_from_text(
        "Cours - Transition énergétique (synthèse)",
        "La transition énergétique vise à réduire les émissions de gaz à effet de serre liées à la "
        "production d'électricité, aux transports et au bâtiment. En France, le mix électrique "
        "présente déjà une faible intensité carbone grâce au nucléaire et à l'hydraulique, tandis "
        "que les transports restent le premier poste d'émissions. L'intermittence de certaines "
        "énergies renouvelables impose des capacités de pilotage, de stockage ou d'interconnexion.",
    )
    add_document_from_text(
        "Article A - Point de vue sur le renouvelable",
        "Le déploiement rapide du solaire et de l'éolien permet de diversifier la production et "
        "de réduire la dépendance aux importations de combustibles fossiles. Les partisans de cette "
        "approche soulignent la baisse des coûts unitaires des panneaux photovoltaïques et des "
        "éoliennes terrestres, tout en rappelant la nécessité d'adapter les réseaux électriques.",
    )
    add_document_from_text(
        "Données - Enquête locale sur la mobilité (échantillon biaisé)",
        "Sondage réalisé un mardi matin à la sortie d'une gare périurbaine auprès de 85 personnes : "
        "74 % déclarent utiliser la voiture individuelle au moins quatre jours par semaine. Limite "
        "méthodologique : l'échantillon est restreint à un seul lieu et un seul horaire, et ne "
        "représente pas l'ensemble d'un département ni les personnes télétravaillant.",
    )


def retrieve_relevant_chunks(
    question: str, active_docs: List[DocumentItem], top_k: int = 5
) -> List[Tuple[Chunk, float]]:
    """Sélectionne les extraits les plus pertinents uniquement dans les documents actifs."""
    candidate_chunks: List[Chunk] = []
    for doc in active_docs:
        candidate_chunks.extend(doc.chunks)

    if not candidate_chunks:
        return []

    corpus_texts = [c.text for c in candidate_chunks]

    if HAS_SKLEARN and len(candidate_chunks) >= 1:
        vectorizer = TfidfVectorizer(stop_words=None)
        matrix = vectorizer.fit_transform(corpus_texts + [question])
        q_vec = matrix[-1]
        doc_vecs = matrix[:-1]
        scores = cosine_similarity(q_vec, doc_vecs).flatten()
        ranked_indices = scores.argsort()[::-1][:top_k]
        return [(candidate_chunks[i], float(scores[i])) for i in ranked_indices if scores[i] > 0]

    # Repli simple par recouvrement de mots-clés
    keywords = {w.lower() for w in re.findall(r"\w{3,}", question)}
    scored: List[Tuple[Chunk, float]] = []
    for ch in candidate_chunks:
        words = {w.lower() for w in re.findall(r"\w{3,}", ch.text)}
        overlap_count = len(keywords & words)
        if overlap_count > 0:
            scored.append((ch, float(overlap_count)))
    scored.sort(key=lambda item: item[1], reverse=True)
    return scored[:top_k]


SYSTEM_PROMPT = """Tu es un assistant pédagogique pour des élèves de Terminale.
Règles strictes :
1. Appuie-toi UNIQUEMENT sur les extraits de documents fournis dans le contexte.
2. Si une information ne figure pas dans les extraits sélectionnés, dis-le clairement au lieu d'inventer.
3. Cite toujours les sources entre crochets, par exemple [Source 1].
4. Aide l'élève à développer son esprit critique : signale les limites des données, les points de vue partiels ou les contradictions entre documents lorsque c'est pertinent.
5. Réponds en français, de manière claire, structurée et adaptée au niveau Terminale."""


def generate_answer(
    question: str, retrieved: List[Tuple[Chunk, float]], model_name: str, api_key: str
) -> str:
    """Appelle l'API OpenAI ou génère une réponse locale de démonstration sans clé API."""
    context_blocks = []
    for idx, (chunk, score) in enumerate(retrieved, start=1):
        page_info = f", p. {chunk.page}" if chunk.page else ""
        context_blocks.append(
            f"[Source {idx} — {chunk.doc_title}{page_info} (score: {score:.2f})]\n{chunk.text}"
        )
    context_text = "\n\n".join(context_blocks)

    if api_key and HAS_OPENAI_SDK:
        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=model_name,
            instructions=SYSTEM_PROMPT,
            input=(
                f"Extraits sélectionnés :\n{context_text}\n\n"
                f"Question de l'élève :\n{question}"
            ),
        )
        return response.output_text

    # Mode démonstration hors ligne / sans clé API : synthétise à partir des extraits trouvés
    lines = [
        "**Mode démonstration actif (aucune clé API détectée)** — voici les éléments repérés dans vos documents cochés :\n"
    ]
    for idx, (chunk, _) in enumerate(retrieved, start=1):
        page_info = f" (p. {chunk.page})" if chunk.page else ""
        lines.append(f"* **[Source {idx} — {chunk.doc_title}{page_info}]** : {chunk.text}")
    lines.append(
        "\n*Conseil pédagogique : comparez ces extraits avec votre question et vérifiez ce qui manque "
        "ou ce qui nécessite d'autres sources.*"
    )
    return "\n".join(lines)


def main() -> None:
    st.set_page_config(
        page_title="Chatbot Pédagogique - Terminale",
        page_icon="📚",
        layout="wide",
    )

    if "documents" not in st.session_state:
        st.session_state.documents = []
        init_demo_corpus()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    st.title("Assistant de révision et d'esprit critique — Terminale")
    st.caption(
        "Cochez ou décochez les documents dans la barre latérale pour observer l'impact des sources "
        "et des données sur la réponse."
    )

    # --- Barre latérale : gestion des documents ---
    with st.sidebar:
        st.header("1. Sélection des documents")

        if not st.session_state.documents:
            st.info("Aucun document chargé. Ajoutez un fichier ci-dessous.")
        else:
            for doc in st.session_state.documents:
                col_chk, col_del = st.columns([0.82, 0.18])
                with col_chk:
                    checked = st.checkbox(
                        f"{doc.title} ({len(doc.chunks)} extraits)",
                        value=doc.active,
                        key=f"chk_{doc.doc_id}",
                    )
                    doc.active = checked
                with col_del:
                    if st.button("🗑️", key=f"del_{doc.doc_id}", help="Retirer ce document"):
                        st.session_state.documents = [
                            d for d in st.session_state.documents if d.doc_id != doc.doc_id
                        ]
                        st.rerun()

        st.divider()
        st.header("2. Ajouter des documents")
        uploaded_files = st.file_uploader(
            "Importer des fichiers (PDF, TXT, MD)",
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
        )
        if uploaded_files and st.button("Ajouter les fichiers sélectionnés", type="primary"):
            added = 0
            for uf in uploaded_files:
                pages = extract_pages_from_upload(uf)
                doc_id = f"doc_{uuid.uuid4().hex[:8]}"
                chunks = make_chunks(doc_id, uf.name, pages)
                if chunks:
                    st.session_state.documents.append(
                        DocumentItem(doc_id=doc_id, title=uf.name, active=True, chunks=chunks)
                    )
                    added += 1
                else:
                    st.warning(f"Aucun texte exploitable extrait de {uf.name}.")
            if added:
                st.success(f"{added} document(s) ajouté(s).")
                st.rerun()

        st.divider()
        st.header("3. Paramètres")
        top_k = st.slider("Nombre d'extraits utilisés", min_value=2, max_value=8, value=4)
        api_key = st.text_input(
            "Clé API OpenAI (optionnelle pour démo)",
            value=os.getenv("OPENAI_API_KEY", ""),
            type="password",
        )
        model_name = st.text_input("Modèle", value="gpt-4o-mini")

        if st.button("Effacer l'historique de discussion"):
            st.session_state.messages = []
            st.rerun()

    # --- Zone principale : indicateur de contexte & discussion ---
    active_docs = [d for d in st.session_state.documents if d.active]
    total_active_chunks = sum(len(d.chunks) for d in active_docs)

    c1, c2, c3 = st.columns(3)
    c1.metric("Documents actifs", f"{len(active_docs)} / {len(st.session_state.documents)}")
    c2.metric("Extraits disponibles", total_active_chunks)
    c3.metric("Extraits max par réponse", top_k)

    if not active_docs:
        st.warning(
            "Aucun document n'est coché : cochez au moins un document dans la barre latérale "
            "pour que le chatbot puisse s'appuyer sur des sources."
        )

    # Affichage de l'historique
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                with st.expander(f"Voir les extraits utilisés ({len(msg['sources'])})"):
                    for idx, src in enumerate(msg["sources"], start=1):
                        page_txt = f" — Page {src['page']}" if src.get("page") else ""
                        st.markdown(
                            f"**[Source {idx}] {src['doc_title']}{page_txt}** *(pertinence : {src['score']:.2f})*"
                        )
                        st.write(src["text"])
                        st.markdown("---")

    # Saisie de la question
    question = st.chat_input("Posez une question sur les documents cochés...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        retrieved = retrieve_relevant_chunks(question, active_docs, top_k=top_k)

        with st.chat_message("assistant"):
            if not active_docs:
                answer = (
                    "Vous n'avez sélectionné aucun document. Cochez une ou plusieurs sources dans la "
                    "barre latérale afin que je puisse répondre à partir de documents précis."
                )
                sources_payload = []
            elif not retrieved:
                answer = (
                    "Aucun extrait des documents actuellement cochés ne semble correspondre à votre "
                    "question. Essayez d'activer d'autres documents ou de reformuler."
                )
                sources_payload = []
            else:
                with st.spinner("Analyse des extraits sélectionnés..."):
                    answer = generate_answer(question, retrieved, model_name, api_key)
                sources_payload = [
                    {
                        "doc_title": ch.doc_title,
                        "page": ch.page,
                        "score": sc,
                        "text": ch.text,
                    }
                    for ch, sc in retrieved
                ]

            st.markdown(answer)
            if sources_payload:
                with st.expander(f"Voir les extraits utilisés ({len(sources_payload)})"):
                    for idx, src in enumerate(sources_payload, start=1):
                        page_txt = f" — Page {src['page']}" if src.get("page") else ""
                        st.markdown(
                            f"**[Source {idx}] {src['doc_title']}{page_txt}** *(pertinence : {src['score']:.2f})*"
                        )
                        st.write(src["text"])
                        st.markdown("---")

        st.session_state.messages.append(
            {"role": "assistant", "content": answer, "sources": sources_payload}
        )


if __name__ == "__main__":
    main()