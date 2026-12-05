from typing import Dict, List


SVT_DEFINITIONS: Dict[str, str] = {
    # --- Neurophysiologie et mouvement ---
    "reflexe": (
        "Un réflexe est une réponse motrice involontaire, stéréotypée et rapide "
        "déclenchée par une stimulation sensorielle."
    ),
    "reflexe myotatique": (
        "Le réflexe myotatique est la contraction involontaire et rapide d'un muscle "
        "en réponse à son propre étirement, sans intervention du cerveau."
    ),
    "fuseau neuromusculaire": (
        "Le fuseau neuromusculaire est un récepteur sensoriel situé dans un muscle "
        "squelettique qui détecte son étirement et génère un message nerveux."
    ),
    "neurone": (
        "Un neurone est une cellule nerveuse excitable et conductrice composée d'un "
        "corps cellulaire, de dendrites et d'un axone, assurant la transmission "
        "de messages nerveux."
    ),
    "synapse": (
        "Une synapse est une zone de communication entre deux neurones (ou entre un "
        "neurone et une cellule effectrice), souvent assurée par la libération de "
        "neurotransmetteurs."
    ),
    "potentiel d action": (
        "Un potentiel d'action est une brève inversion électrique transitoire et "
        "stéréotypée de la membrane d'une fibre nerveuse ou musculaire."
    ),
    "codage en frequence": (
        "Le codage en fréquence correspond à l'augmentation de la fréquence des "
        "potentiels d'action (nombre par unité de temps) lorsque l'intensité de la "
        "stimulation augmente."
    ),
    "neurotransmetteur": (
        "Un neurotransmetteur est une molécule libérée dans la fente synaptique pour "
        "transmettre un message chimique d'un neurone à la cellule suivante."
    ),
    "contraction musculaire": (
        "La contraction musculaire est le raccourcissement d'une fibre musculaire "
        "résultant du glissement des myofilaments d'actine et de myosine, "
        "consommant de l'ATP et des ions calcium."
    ),

    # --- Genetique, cellule et evolution ---
    "adn": (
        "L'ADN (acide désoxyribonucléique) est la molécule support de l'information "
        "génétique, formée de deux brins complémentaires en double hélice."
    ),
    "gene": (
        "Un gène est une portion d'ADN qui détermine un caractère biologique ou "
        "code pour une molécule fonctionnelle (ARN ou protéine)."
    ),
    "allele": (
        "Un allèle est l'une des versions possibles d'un même gène, pouvant différer "
        "par la séquence de nucléotides."
    ),
    "mutation": (
        "Une mutation est une modification aléatoire et héréditaire de la séquence "
        "nucléotidique de l'ADN."
    ),
    "genotype": (
        "Le génotype désigne l'ensemble des allèles d'un individu pour un ou "
        "plusieurs gènes étudiés."
    ),
    "phenotype": (
        "Le phénotype désigne l'ensemble des caractères observables d'un individu "
        "aux échelles macroscopique, cellulaire ou moléculaire."
    ),
    "mitose": (
        "La mitose est une division cellulaire conforme qui produit deux cellules "
        "filles génétiquement identiques à la cellule mère."
    ),
    "meiose": (
        "La méiose est une suite de deux divisions cellulaires précédée d'une "
        "réplication de l'ADN, produisant des cellules haploïdes à partir d'une "
        "cellule diploïde."
    ),
    "brassage genetique": (
        "Le brassage génétique regroupe le brassage intrachromosomique (crossing-over "
        "en prophase I de méiose) et le brassage interchromosomique (répartition "
        "aléatoire des chromosomes homologues) lors de la méiose et de la fécondation."
    ),
    "crossing over": (
        "Le crossing-over est un échange de fragments de chromatides entre "
        "chromosomes homologues appariés durant la prophase I de méiose."
    ),
    "selection naturelle": (
        "La sélection naturelle est le tri des variants génétiques par l'environnement : "
        "les individus portant des phénotypes favorisant la survie et la reproduction "
        "laissent en moyenne plus de descendants."
    ),
    "derive genetique": (
        "La dérive génétique est une variation aléatoire de la fréquence des allèles "
        "au fil des générations dans une population, particulièrement marquée dans "
        "les populations de petite taille."
    ),
    "biodiversite": (
        "La biodiversité désigne la diversité du vivant à trois niveaux : la diversité "
        "des écosystèmes, la diversité des espèces et la diversité génétique au sein "
        "des espèces."
    ),
    "endosymbiose": (
        "L'endosymbiose est l'intégration durable d'un organisme (souvent une bactérie) "
        "à l'intérieur d'une cellule hôte, à l'origine d'organites comme les "
        "mitochondries et les chloroplastes."
    ),

    # --- Metabolisme et plantes ---
    "atp": (
        "L'ATP (adénosine triphosphate) est la molécule énergétique directement "
        "utilisable par la cellule pour réaliser ses activités (synthèses, "
        "transports, contractions)."
    ),
    "respiration cellulaire": (
        "La respiration cellulaire est une dégradation de molécules organiques "
        "(comme le glucose) en présence de dioxygène, produisant du dioxyde de "
        "carbone, de l'eau et de l'ATP."
    ),
    "fermentation": (
        "La fermentation est une dégradation incomplète de matière organique sans "
        "dioxygène, produisant peu d'ATP et des composés organiques réduits "
        "(comme l'acide lactique ou l'éthanol)."
    ),
    "photosynthese": (
        "La photosynthèse est le processus par lequel les organismes chlorophylliens "
        "utilisent l'énergie lumineuse pour synthétiser de la matière organique à "
        "partir de dioxyde de carbone et d'eau, avec libération de dioxygène."
    ),
    "xyleme": (
        "Le xylème est un tissu conducteur des plantes vasculaires assurant le "
        "transport de la sève brute (eau et sels minéraux) des racines vers les "
        "organes aériens."
    ),
    "phloeme": (
        "Le phloème est un tissu conducteur des plantes vasculaires assurant le "
        "transport de la sève élaborée (riche en sucres) des feuilles vers les "
        "autres organes."
    ),

    # --- Immunite, reproduction et sante ---
    "antigene": (
        "Un antigène est une molécule étrangère à l'organisme (ou reconnue comme "
        "telle) capable de déclencher une réponse immunitaire."
    ),
    "anticorps": (
        "Un anticorps est une protéine produite par les plasmocytes (issus des "
        "lymphocytes B) capable de reconnaître spécifiquement un antigène."
    ),
    "immunite innee": (
        "L'immunité innée est la première ligne de défense de l'organisme, rapide, "
        "génétique et non spécifique, impliquant notamment la réaction inflammatoire "
        "et la phagocytose."
    ),
    "immunite adaptative": (
        "L'immunité adaptative est une réponse immunitaire plus lente à se mettre en "
        "place mais spécifique d'un antigène, mettant en jeu les lymphocytes T et B "
        "et dotée d'une mémoire immunitaire."
    ),
    "vaccination": (
        "La vaccination consiste à exposer l'organisme à un antigène atténué, "
        "inactivé ou fragmenté afin de créer une mémoire immunitaire sans "
        "provoquer la maladie."
    ),
    "microbiote": (
        "Le microbiote désigne l'ensemble des micro-organismes (bactéries, virus, "
        "champignons, protistes) vivant dans un milieu ou un organisme donné, "
        "comme le microbiote intestinal."
    ),
    "homeostasie": (
        "L'homéostasie est la capacité d'un organisme à maintenir certains paramètres "
        "internes (comme la glycémie, la température ou la pression artérielle) dans "
        "une zone stable malgré les variations externes."
    ),

    # --- Ecologie et geosciences ---
    "ecosysteme": (
        "Un écosystème est formé par l'interaction dynamique entre un milieu de vie "
        "(le biotope) et les êtres vivants qui l'occupent (la biocénose)."
    ),
    "agrosysteme": (
        "Un agrosystème est un écosystème artificiel ou modifié par l'humain en vue "
        "de produire des ressources (agricoles, forestières ou d'élevage), nécessitant "
        "des apports et une gestion."
    ),
    "lithosphere": (
        "La lithosphère est l'enveloppe superficielle rigide de la Terre, comprenant "
        "la croûte et la partie supérieure du manteau lithosphérique."
    ),
    "asthenosphere": (
        "L'asthénosphère est la couche mantellique située sous la lithosphère, plus "
        "chaude et ductile, permettant le mouvement des plaques lithosphériques."
    ),
    "subduction": (
        "La subduction est l'enfoncement d'une plaque lithosphérique (souvent "
        "océanique, plus dense) sous une autre plaque dans le manteau."
    ),
    "orogenese": (
        "L'orogenèse est l'ensemble des mécanismes géologiques (convergence, "
        "collision, épaississement crustal) qui conduisent à la formation d'une "
        "chaîne de montagnes."
    ),
    "effet de serre": (
        "L'effet de serre est un phénomène naturel par lequel certains gaz de "
        "l'atmosphère (vapeur d'eau, CO2, méthane) absorbent une partie du "
        "rayonnement infrarouge émis par la surface terrestre et réchauffent "
        "l'atmosphère et le sol."
    ),
    "albedo": (
        "L'albédo est la fraction de l'énergie solaire incidente réfléchie par une "
        "surface (entre 0 et 1) ; une surface claire comme la glace a un albédo "
        "élevé."
    ),
}


SVT_SYNONYMS: Dict[str, List[str]] = {
    # --- Neurophysiologie ---
    "reflexe": ["involontaire", "rapide", "myotatique", "etirement", "moelle epiniere"],
    "myotatique": ["reflexe", "etirement", "fuseau neuromusculaire", "muscle", "contraction"],
    "muscle": ["musculaire", "squelettique", "contraction", "fuseau neuromusculaire", "fibre"],
    "nerf": ["fibre nerveuse", "axone", "dendrite", "neurone", "message nerveux"],
    "signal": ["message nerveux", "potentiel d action", "train", "frequence", "impulsion"],
    "potentiel": ["potentiel d action", "membrane", "depolarisation", "axone", "frequence"],
    "frequence": ["codage en frequence", "potentiel d action", "intensite", "stimulation"],
    "synapse": ["neurotransmetteur", "fente synaptique", "neurone", "transmission"],

    # --- Genetique et evolution ---
    "adn": ["gene", "allele", "nucleotide", "chromosome", "mutation", "sequence"],
    "gene": ["adn", "allele", "expression", "proteine", "genotype", "phenotype"],
    "allele": ["gene", "genotype", "phenotype", "dominant", "recessif", "mutation"],
    "mutation": ["adn", "allele", "variation", "hasard", "selection naturelle"],
    "mitose": ["division cellulaire", "conforme", "cellule mere", "cellules filles", "chromosome"],
    "meiose": ["division cellulaire", "gamete", "haploide", "diploide", "brassage genetique", "crossing over"],
    "brassage": ["brassage genetique", "crossing over", "meiose", "fecondation", "chromosomes"],
    "evolution": ["selection naturelle", "derive genetique", "biodiversite", "espece", "adaptation"],
    "biodiversite": ["especes", "ecosysteme", "diversite genetique", "evolution"],

    # --- Metabolisme et plantes ---
    "atp": ["energie", "respiration cellulaire", "fermentation", "mitochondrie", "metabolisme"],
    "respiration": ["respiration cellulaire", "dioxygene", "glucose", "co2", "atp", "mitochondrie"],
    "photosynthese": ["chlorophylle", "lumiere", "co2", "dioxygene", "matiere organique", "glucose"],
    "seve": ["xyleme", "phloeme", "eau", "sels mineraux", "sucres", "plante"],

    # --- Immunite et sante ---
    "immunite": ["antigene", "anticorps", "lymphocyte", "phagocytose", "vaccination", "immunite innee", "immunite adaptative"],
    "anticorps": ["antigene", "lymphocyte b", "plasmocyte", "immunite adaptative"],
    "vaccin": ["vaccination", "antigene", "memoire immunitaire", "anticorps", "lymphocyte"],
    "microbiote": ["bacteries", "micro organismes", "intestin", "symbiose", "immunite"],

    # --- Ecologie et geosciences ---
    "ecosysteme": ["biotope", "biocenose", "chaine alimentaire", "reseau trophique", "agrosysteme"],
    "plaque": ["lithosphere", "asthenosphere", "tectonique", "subduction", "divergence", "convergence"],
    "montagne": ["orogenese", "collision", "subduction", "croûte", "lithosphere"],
    "climat": ["effet de serre", "albedo", "co2", "gaz a effet de serre", "paleoclimat"],
    "serre": ["effet de serre", "co2", "methane", "infrarouge", "atmosphere"],
}
# --- Bloc complémentaire Terminale spécialité SVT ---
SVT_DEFINITIONS_TERMINALE: dict[str, str] = {
    # Génétique et expression du génome
    "epigenetique": (
        "L'épigénétique désigne l'étude des mécanismes modifiant l'expression des "
        "gènes de façon réversible et transmissible au cours des divisions cellulaires, "
        "sans changer la séquence d'ADN."
    ),
    "methylation de l adn": (
        "La méthylation de l'ADN est l'ajout de groupements méthyle sur certains "
        "nucléotides, souvent associé à une compaction de la chromatine et à une "
        "diminution de la transcription du gène concerné."
    ),
    "epissage alternatif": (
        "L'épissage alternatif est l'assemblage sélectif de différents exons d'un "
        "même pré-ARNm, permettant de produire plusieurs protéines distinctes à "
        "partir d'un seul gène."
    ),
    "speciation": (
        "La spéciation est le processus évolutif conduisant à l'apparition de "
        "nouvelles espèces à partir d'une population ancestrale, souvent par "
        "isolement géographique ou reproductif."
    ),

    # Géologie continentale et paléoclimats
    "moho": (
        "Le Moho (discontinuité de Mohorovičić) est la limite séparant la croûte "
        "terrestre (continentale ou océanique) du manteau supérieur, repérée par "
        "une augmentation brutale de la vitesse des ondes sismiques."
    ),
    "isostasie": (
        "L'isostasie est l'équilibre mécanique entre la lithosphère rigide et "
        "l'asthénosphère sous-jacente : plus une charge en surface (chaîne de "
        "montagnes ou calotte glaciaire) est importante, plus la lithosphère s'enfonce."
    ),
    "racine crustale": (
        "La racine crustale est l'épaississement de la croûte continentale en "
        "profondeur sous une chaîne de montagnes, compensant en partie le relief "
        "en surface par équilibre isostatique."
    ),
    "collision continentale": (
        "La collision continentale est l'affrontement de deux plaques portant de "
        "la croûte continentale après fermeture d'un domaine océanique, entraînant "
        "épaississement crustal, plis, failles inverses et relief montagneux."
    ),
    "delta 18o": (
        "Le delta 18O (δ18O) mesure l'écart du rapport isotopique 18O/16O d'un "
        "échantillon (glace ou carbonate marin) par rapport à un standard, utilisé "
        "pour reconstituer les variations climatiques passées."
    ),
    "cycle de milankovitch": (
        "Les cycles de Milankovitch sont des variations périodiques des paramètres "
        "orbitaux de la Terre (excentricité, obliquité, précession) qui modifient "
        "la répartition de l'énergie solaire reçue et influencent les cycles "
        "glaciaires-interglaciaires."
    ),

    # Régulation physiologique et neuro-immunité
    "retrocontrole negatif": (
        "Un rétrocontrôle négatif est un mécanisme de régulation où la variation "
        "d'un paramètre (ou d'une hormone) déclenche une réponse qui tend à "
        "réduire cette variation et à ramener le système vers sa valeur d'équilibre."
    ),
    "retrocontrole positif": (
        "Un rétrocontrôle positif est un mécanisme où la variation initiale d'un "
        "paramètre déclenche une réponse qui amplifie encore cette variation."
    ),
    "glycemie": (
        "La glycémie est la concentration de glucose dans le plasma sanguin, "
        "maintenue autour d'une valeur de référence (environ 1 g/L à jeun) par "
        "des mécanismes de régulation hormonale et nerveuse."
    ),
    "insuline": (
        "L'insuline est une hormone hypoglycémiante sécrétée par les cellules bêta "
        "des îlots de Langerhans du pancréas lorsque la glycémie augmente ; elle "
        "favorise le stockage du glucose (notamment en glycogène)."
    ),
    "glucagon": (
        "Le glucagon est une hormone hyperglycémiante sécrétée par les cellules "
        "alpha des îlots de Langerhans du pancréas lorsque la glycémie baisse ; "
        "il stimule la libération de glucose dans le sang."
    ),
    "cmh": (
        "Le CMH (complexe majeur d'histocompatibilité) regroupe des glycoprotéines "
        "membranaires propres à chaque individu qui présentent des fragments "
        "peptidiques aux lymphocytes T."
    ),
    "lymphocyte t cytotoxique": (
        "Un lymphocyte T cytotoxique (LTc, issu des LT8) détruit les cellules "
        "infectées ou anormales présentant l'antigène reconnu, notamment par "
        "libération de perforine et de granzymes."
    ),
    "plasticite cerebrale": (
        "La plasticité cérébrale désigne la capacité des réseaux de neurones et "
        "des synapses à modifier leur organisation et leur efficacité au cours "
        "de la vie, notamment lors des apprentissages ou après une lésion."
    ),
}

SVT_SYNONYMS_TERMINALE: dict[str, list[str]] = {
    "epigenetique": ["methylation", "chromatine", "histone", "transcription", "expression", "adn"],
    "epissage": ["epissage alternatif", "exon", "intron", "arn", "proteine"],
    "moho": ["discontinuite", "croute", "manteau", "ondes sismiques", "lithosphere"],
    "isostasie": ["racine crustale", "equilibre", "croute", "montagne", "glacier", "asthenosphere"],
    "collision": ["collision continentale", "orogenese", "faille inverse", "plis", "croute continentale"],
    "paleoclimat": ["delta 18o", "glace", "carotte", "isotopes", "milankovitch", "glaciation"],
    "glycemie": ["glucose", "insuline", "glucagon", "pancreas", "glycogene", "sang"],
    "insuline": ["glycemie", "hypoglycemiante", "pancreas", "glycogene", "foie"],
    "glucagon": ["glycemie", "hyperglycemiante", "pancreas", "glucose", "foie"],
    "retrocontrole": ["retrocontrole negatif", "retrocontrole positif", "regulation", "homeostasie", "boucle"],
    "cmh": ["hla", "lymphocyte t", "antigene", "peptide", "immunite adaptative"],
    "plasticite": ["plasticite cerebrale", "synapse", "neurone", "apprentissage", "cortex"],
}

# --- Bloc complémentaire Terminale spécialité SVT ---
SVT_DEFINITIONS_TERMINALE: dict[str, str] = {
    # Génétique et expression du génome
    "epigenetique": (
        "L'épigénétique désigne l'étude des mécanismes modifiant l'expression des "
        "gènes de façon réversible et transmissible au cours des divisions cellulaires, "
        "sans changer la séquence d'ADN."
    ),
    "methylation de l adn": (
        "La méthylation de l'ADN est l'ajout de groupements méthyle sur certains "
        "nucléotides, souvent associé à une compaction de la chromatine et à une "
        "diminution de la transcription du gène concerné."
    ),
    "epissage alternatif": (
        "L'épissage alternatif est l'assemblage sélectif de différents exons d'un "
        "même pré-ARNm, permettant de produire plusieurs protéines distinctes à "
        "partir d'un seul gène."
    ),
    "speciation": (
        "La spéciation est le processus évolutif conduisant à l'apparition de "
        "nouvelles espèces à partir d'une population ancestrale, souvent par "
        "isolement géographique ou reproductif."
    ),

    # Géologie continentale et paléoclimats
    "moho": (
        "Le Moho (discontinuité de Mohorovičić) est la limite séparant la croûte "
        "terrestre (continentale ou océanique) du manteau supérieur, repérée par "
        "une augmentation brutale de la vitesse des ondes sismiques."
    ),
    "isostasie": (
        "L'isostasie est l'équilibre mécanique entre la lithosphère rigide et "
        "l'asthénosphère sous-jacente : plus une charge en surface (chaîne de "
        "montagnes ou calotte glaciaire) est importante, plus la lithosphère s'enfonce."
    ),
    "racine crustale": (
        "La racine crustale est l'épaississement de la croûte continentale en "
        "profondeur sous une chaîne de montagnes, compensant en partie le relief "
        "en surface par équilibre isostatique."
    ),
    "collision continentale": (
        "La collision continentale est l'affrontement de deux plaques portant de "
        "la croûte continentale après fermeture d'un domaine océanique, entraînant "
        "épaississement crustal, plis, failles inverses et relief montagneux."
    ),
    "delta 18o": (
        "Le delta 18O (δ18O) mesure l'écart du rapport isotopique 18O/16O d'un "
        "échantillon (glace ou carbonate marin) par rapport à un standard, utilisé "
        "pour reconstituer les variations climatiques passées."
    ),
    "cycle de milankovitch": (
        "Les cycles de Milankovitch sont des variations périodiques des paramètres "
        "orbitaux de la Terre (excentricité, obliquité, précession) qui modifient "
        "la répartition de l'énergie solaire reçue et influencent les cycles "
        "glaciaires-interglaciaires."
    ),

    # Régulation physiologique et neuro-immunité
    "retrocontrole negatif": (
        "Un rétrocontrôle négatif est un mécanisme de régulation où la variation "
        "d'un paramètre (ou d'une hormone) déclenche une réponse qui tend à "
        "réduire cette variation et à ramener le système vers sa valeur d'équilibre."
    ),
    "retrocontrole positif": (
        "Un rétrocontrôle positif est un mécanisme où la variation initiale d'un "
        "paramètre déclenche une réponse qui amplifie encore cette variation."
    ),
    "glycemie": (
        "La glycémie est la concentration de glucose dans le plasma sanguin, "
        "maintenue autour d'une valeur de référence (environ 1 g/L à jeun) par "
        "des mécanismes de régulation hormonale et nerveuse."
    ),
    "insuline": (
        "L'insuline est une hormone hypoglycémiante sécrétée par les cellules bêta "
        "des îlots de Langerhans du pancréas lorsque la glycémie augmente ; elle "
        "favorise le stockage du glucose (notamment en glycogène)."
    ),
    "glucagon": (
        "Le glucagon est une hormone hyperglycémiante sécrétée par les cellules "
        "alpha des îlots de Langerhans du pancréas lorsque la glycémie baisse ; "
        "il stimule la libération de glucose dans le sang."
    ),
    "cmh": (
        "Le CMH (complexe majeur d'histocompatibilité) regroupe des glycoprotéines "
        "membranaires propres à chaque individu qui présentent des fragments "
        "peptidiques aux lymphocytes T."
    ),
    "lymphocyte t cytotoxique": (
        "Un lymphocyte T cytotoxique (LTc, issu des LT8) détruit les cellules "
        "infectées ou anormales présentant l'antigène reconnu, notamment par "
        "libération de perforine et de granzymes."
    ),
    "plasticite cerebrale": (
        "La plasticité cérébrale désigne la capacité des réseaux de neurones et "
        "des synapses à modifier leur organisation et leur efficacité au cours "
        "de la vie, notamment lors des apprentissages ou après une lésion."
    ),
}

SVT_SYNONYMS_TERMINALE: dict[str, list[str]] = {
    "epigenetique": ["methylation", "chromatine", "histone", "transcription", "expression", "adn"],
    "epissage": ["epissage alternatif", "exon", "intron", "arn", "proteine"],
    "moho": ["discontinuite", "croute", "manteau", "ondes sismiques", "lithosphere"],
    "isostasie": ["racine crustale", "equilibre", "croute", "montagne", "glacier", "asthenosphere"],
    "collision": ["collision continentale", "orogenese", "faille inverse", "plis", "croute continentale"],
    "paleoclimat": ["delta 18o", "glace", "carotte", "isotopes", "milankovitch", "glaciation"],
    "glycemie": ["glucose", "insuline", "glucagon", "pancreas", "glycogene", "sang"],
    "insuline": ["glycemie", "hypoglycemiante", "pancreas", "glycogene", "foie"],
    "glucagon": ["glycemie", "hyperglycemiante", "pancreas", "glucose", "foie"],
    "retrocontrole": ["retrocontrole negatif", "retrocontrole positif", "regulation", "homeostasie", "boucle"],
    "cmh": ["hla", "lymphocyte t", "antigene", "peptide", "immunite adaptative"],
    "plasticite": ["plasticite cerebrale", "synapse", "neurone", "apprentissage", "cortex"],
}

SVT_DEFINITIONS.update(SVT_DEFINITIONS_TERMINALE)
for _k, _v in SVT_SYNONYMS_TERMINALE.items():
    existing = SVT_SYNONYMS.get(_k, [])
    SVT_SYNONYMS[_k] = list(dict.fromkeys(existing + _v))
