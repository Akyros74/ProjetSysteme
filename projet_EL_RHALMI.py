#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Projet Systeme HAI724I - Elias EL RHALMI
# Aide de l'IA pour la redaction du code et sa verification.
# Utilisation : python3 projet_EL_RHALMI.py repertoire mot-clef1 mot-clef2 ...

import os
import sys
import re
import pymupdf


def extraire_passages(chemin):
    """Renvoie les passages du PDF sous la forme [numero, titre, contenu]."""
    document = pymupdf.open(chemin)
    texte = ""
    for page in document:
        texte += page.get_text() + "\n"
    document.close()

    passages = []
    numero = ""
    titre = ""
    contenu = ""

    for ligne in texte.split("\n"):
        # Un numero de paragraphe (1.1) OU de chapitre (1), puis le titre.
        # Le numero peut etre suivi d'un point ou d'un deux-points.
        resultat = re.search(
            r"^(\d+\.\d+\s*[.:]?|\d+\s*[.:]?)\s+(.+)$",
            ligne.strip()
        )

        if resultat and resultat.group(2).strip(" .:\t") != "":
            # Le nouveau titre marque la fin du passage precedent.
            if numero != "":
                passages.append([numero, titre, contenu.strip()])

            numero = resultat.group(1).strip()
            titre = resultat.group(2).strip()
            contenu = ""
        elif numero != "":
            # Les lignes avant le premier titre numerote sont ignorees.
            contenu += ligne + "\n"

    # Il n'y a pas de titre suivant pour declencher l'ajout du dernier passage.
    if numero != "":
        passages.append([numero, titre, contenu.strip()])

    return passages


def parcours(repertoire, donnees):
    """Explore les dossiers recursivement et remplit le dictionnaire donnees."""
    try:
        liste = os.listdir(repertoire)
    except OSError as erreur:
        print("Dossier inaccessible :", repertoire, "-", erreur)
        return

    liste.sort()
    for fichier in liste:
        chemin = os.path.join(repertoire, fichier)

        # Ne pas suivre un lien qui pourrait ramener vers un dossier deja visite.
        if os.path.islink(chemin):
            print("Lien ignore :", chemin)
        elif os.path.isdir(chemin):
            parcours(chemin, donnees)
        elif os.path.isfile(chemin) and fichier.lower().endswith(".pdf"):
            try:
                passages = extraire_passages(chemin)
            except (OSError, ValueError, RuntimeError) as erreur:
                print("PDF non exploitable :", chemin, "-", erreur)
            else:
                # La clef est relative au dossier depuis lequel on lance Python.
                try:
                    clef = os.path.relpath(chemin)
                except ValueError:
                    # Sous Windows, deux lecteurs differents n'ont pas de chemin relatif.
                    clef = os.path.abspath(chemin)
                donnees[clef] = passages
                print("PDF lu :", clef, "-", len(passages), "passage(s)")


def creer_resultat(donnees, mots_clefs):
    """Propose les passages correspondants et ecrit ceux qui sont acceptes."""
    # Garder les resultats des executions precedentes.
    nom_resultat = "resultat.txt"
    indice = 1
    while os.path.exists(nom_resultat):
        nom_resultat = "resultat_" + str(indice) + ".txt"
        indice += 1

    fichier_resultat = open(nom_resultat, "w", encoding="utf-8")
    proposes = 0
    conserves = 0

    for chemin in donnees:
        for passage in donnees[chemin]:
            titre_minuscule = passage[1].lower()
            correspondance = False

            # Un seul mot-clef present dans le titre suffit.
            for mot in mots_clefs:
                if mot in titre_minuscule:
                    correspondance = True

            if correspondance:
                proposes += 1
                print("\nSource :", chemin)
                print(passage[0], passage[1])
                print(passage[2])

                reponse = input("Conserver ce passage ? (o/n) : ").strip().lower()
                while reponse not in ["o", "oui", "n", "non"]:
                    reponse = input("Repondre par o ou n : ").strip().lower()

                if reponse in ["o", "oui"]:
                    fichier_resultat.write(passage[1] + "\n")
                    fichier_resultat.write(passage[2] + "\n\n")
                    conserves += 1

    fichier_resultat.close()
    print("\nPassages proposes :", proposes)
    print("Passages conserves :", conserves)
    print("Fichier resultat :", os.path.abspath(nom_resultat))


def main():
    """Verifie les parametres, puis lance les deux etapes du projet."""
    if len(sys.argv) < 3:
        print("Utilisation : python3 projet_EL_RHALMI.py repertoire mot-clef1 ...")
        sys.exit(1)

    repertoire = sys.argv[1]
    if not os.path.isdir(repertoire):
        print("Ce dossier n'existe pas :", repertoire)
        sys.exit(1)

    mots_clefs = []
    for mot in sys.argv[2:]:
        mot = mot.strip().lower()
        if mot != "":
            mots_clefs.append(mot)
    if len(mots_clefs) == 0:
        print("Il faut donner au moins un mot-clef non vide.")
        sys.exit(1)

    donnees = {}
    parcours(repertoire, donnees)
    print("\nNombre de PDF exploites :", len(donnees))
    creer_resultat(donnees, mots_clefs)


if __name__ == "__main__":
    main()
