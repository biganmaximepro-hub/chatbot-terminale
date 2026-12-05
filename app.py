def build_demo_response(question: str, retrieved: List[Dict[str, Any]], mode: str = "standard") -> str:
    if not retrieved:
        return (
            "Aucun passage correspondant n'a été trouvé dans les documents cochés. "
            "Cochez au moins un document ou essayez d'autres mots-clés."
        )

    by_doc: Dict[str, List[str]] = {}
    for item in retrieved:
        title = item["doc_title"]
        txt = item["text"].strip()
        if txt not in by_doc.setdefault(title, []):
            by_doc[title].append(txt)

    lines = ["### Synthèse sans IA externe (lecture directe des sources cochées)\n"]

    if mode == "compare":
        lines.append("**Mise en parallèle des documents sélectionnés :**\n")
        for idx, (title, passages) in enumerate(by_doc.items(), start=1):
            lines.append(f"- **Source {idx} — {title} :** {' '.join(passages)}")
        lines.append(
            "\n**À comparer :** repérez ce qui est affirmé dans les deux sources, ce qui diverge "
            "et quel angle d'analyse adopte chaque auteur."
        )
    elif mode == "data_limits":
        lines.append("**Repères chiffrés et points de vigilance méthodologique :**\n")
        for idx, (title, passages) in enumerate(by_doc.items(), start=1):
            lines.append(f"- **Source {idx} — {title} :** {' '.join(passages)}")
        lines.append(
            "\n**À vérifier sur les chiffres :** périmètre exact, taille et type d'échantillon, "
            "données absentes et conclusions abusives à éviter."
        )
    elif mode == "critical":
        lines.append("**Ce que disent les passages sélectionnés :**\n")
        for idx, (title, passages) in enumerate(by_doc.items(), start=1):
            lines.append(f"- **Source {idx} — {title} :** {' '.join(passages)}")
        lines.append(
            "\n**Pistes d'esprit critique :** distinguez les faits rapportés des prises de position, "
            "et relevez ce que ces extraits ne précisent pas."
        )
    else:
        lines.append("**Éléments relevés dans vos documents :**\n")
        for idx, (title, passages) in enumerate(by_doc.items(), start=1):
            lines.append(f"- **Source {idx} — {title} :** {' '.join(passages)}")

    lines.append(f"\n*Question traitée :* {question}")
    return "\n".join(lines)
