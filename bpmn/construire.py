"""Écrit les deux processus cibles du projet en BPMN 2.0 (outil repris du projet 32) (XML standard, ouvrable dans bpmn.io ou Camunda Modeler),
avec leur mise en page : couloirs (lanes) par acteur, une colonne par étape.
Usage : python bpmn/construire.py   ->  bpmn/reception_facture.bpmn, bpmn/reporting_filiale_uk.bpmn
"""
from pathlib import Path
from xml.sax.saxutils import escape

ICI = Path(__file__).resolve().parent
TAILLE = {"task": (120, 72), "userTask": (120, 72), "serviceTask": (120, 72), "sendTask": (120, 72),
          "exclusiveGateway": (50, 50), "startEvent": (36, 36), "endEvent": (36, 36), "intermediateCatchEvent": (36, 36)}
X0, LABEL, COL, HAUT_COULOIR = 40, 30, 165, 170


def construire(nom, titre, couloirs, noeuds, flux, notes, sortie):
    """noeuds : (id, type, libellé, couloir, colonne) ; flux : (source, cible, libellé ou '') ;
    notes : (id du nœud annoté, texte) ; une note se place au-dessus de son nœud."""
    pos = {}
    for i, t, lib, c, col in noeuds:
        w, h = TAILLE[t]
        cx = X0 + LABEL + 40 + col * COL + 60
        cy = couloirs.index(c) * HAUT_COULOIR + HAUT_COULOIR / 2 + 12
        pos[i] = (cx - w / 2, cy - h / 2, w, h)
    largeur = LABEL + 80 + (max(n[4] for n in noeuds) + 1) * COL
    hauteur = len(couloirs) * HAUT_COULOIR

    def bord(i, cote):
        x, y, w, h = pos[i]
        return {"d": (x + w, y + h / 2), "g": (x, y + h / 2), "b": (x + w / 2, y + h), "h": (x + w / 2, y)}[cote]

    def chemin(s, c):
        (sx, sy, sw, sh), (tx, ty, tw, th) = pos[s], pos[c]
        scx, scy, tcx, tcy = sx + sw / 2, sy + sh / 2, tx + tw / 2, ty + th / 2
        if abs(tcx - scx) < 1:  # même colonne, autre couloir : vertical
            return [bord(s, "b"), bord(c, "h")] if tcy > scy else [bord(s, "h"), bord(c, "b")]
        if tcx > scx:  # vers la droite : coude au milieu
            a, b = bord(s, "d"), bord(c, "g")
            if abs(a[1] - b[1]) < 1:
                return [a, b]
            xm = (a[0] + b[0]) / 2
            return [a, (xm, a[1]), (xm, b[1]), b]
        couloir = int(scy // HAUT_COULOIR)
        if tcy > scy + 1:  # retour vers un couloir plus bas : par le bas du couloir de départ
            yc = (couloir + 1) * HAUT_COULOIR - 12
            return [bord(s, "b"), (scx, yc), (tcx, yc), bord(c, "h")]
        if tcy < scy - 1:  # retour vers un couloir plus haut : par le haut du couloir de départ
            yc = couloir * HAUT_COULOIR + 12
            return [bord(s, "h"), (scx, yc), (tcx, yc), bord(c, "b")]
        yc = (couloir + 1) * HAUT_COULOIR - 12  # même couloir : par le bas
        return [bord(s, "b"), (scx, yc), (tcx, yc), bord(c, "b")]

    sem, di = [], []
    lanes = []
    for k, c in enumerate(couloirs):
        refs = "".join(f"<bpmn:flowNodeRef>{n[0]}</bpmn:flowNodeRef>" for n in noeuds if n[3] == c)
        lanes.append(f'<bpmn:lane id="L{k}" name="{escape(c)}">{refs}</bpmn:lane>')
        di.append(f'<bpmndi:BPMNShape id="L{k}_di" bpmnElement="L{k}" isHorizontal="true">'
                  f'<dc:Bounds x="{X0 + LABEL}" y="{k * HAUT_COULOIR}" width="{largeur - LABEL}" height="{HAUT_COULOIR}"/></bpmndi:BPMNShape>')
    entrants = {}
    for k, (s, c, lib) in enumerate(flux):
        entrants.setdefault(c, []).append(f"F{k}")
    sortants = {}
    for k, (s, c, lib) in enumerate(flux):
        sortants.setdefault(s, []).append(f"F{k}")
    for i, t, lib, c, col in noeuds:
        io = "".join(f"<bpmn:incoming>{f}</bpmn:incoming>" for f in entrants.get(i, [])) + \
             "".join(f"<bpmn:outgoing>{f}</bpmn:outgoing>" for f in sortants.get(i, []))
        extra = "<bpmn:timerEventDefinition/>" if t in ("startEvent", "intermediateCatchEvent") and "⏱" in lib else ""
        sem.append(f'<bpmn:{t} id="{i}" name="{escape(lib.replace("⏱ ", ""))}">{io}{extra}</bpmn:{t}>')
        x, y, w, h = pos[i]
        lab = ""
        if t in ("exclusiveGateway", "startEvent", "endEvent", "intermediateCatchEvent"):
            lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{x - 30}" y="{y + h + 4}" width="{w + 60}" height="28"/></bpmndi:BPMNLabel>'
        di.append(f'<bpmndi:BPMNShape id="{i}_di" bpmnElement="{i}"{" isMarkerVisible=\"true\"" if t == "exclusiveGateway" else ""}>'
                  f'<dc:Bounds x="{x}" y="{y}" width="{w}" height="{h}"/>{lab}</bpmndi:BPMNShape>')
    for k, (s, c, lib) in enumerate(flux):
        sem.append(f'<bpmn:sequenceFlow id="F{k}" name="{escape(lib)}" sourceRef="{s}" targetRef="{c}"/>')
        pts = chemin(s, c)
        wps = "".join(f'<di:waypoint x="{px:.0f}" y="{py:.0f}"/>' for px, py in pts)
        lab = ""
        if lib:
            (ax, ay), (bx, by) = pts[0], pts[1]
            lx, ly = (ax + 10, ay - 22) if by < ay else (ax + 10, ay + 34) if by > ay else (ax + 8, ay - 18)
            lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{lx}" y="{ly}" width="30" height="14"/></bpmndi:BPMNLabel>'
        di.append(f'<bpmndi:BPMNEdge id="F{k}_di" bpmnElement="F{k}">{wps}{lab}</bpmndi:BPMNEdge>')
    for k, (i, texte) in enumerate(notes):
        x, y, w, h = pos[i]
        sem.append(f'<bpmn:textAnnotation id="N{k}"><bpmn:text>{escape(texte)}</bpmn:text></bpmn:textAnnotation>'
                   f'<bpmn:association id="A{k}" sourceRef="{i}" targetRef="N{k}"/>')
        ny = y - 44
        di.append(f'<bpmndi:BPMNShape id="N{k}_di" bpmnElement="N{k}"><dc:Bounds x="{x + 4}" y="{ny}" width="{w + 30}" height="30"/></bpmndi:BPMNShape>'
                  f'<bpmndi:BPMNEdge id="A{k}_di" bpmnElement="A{k}"><di:waypoint x="{x + w / 2}" y="{y}"/><di:waypoint x="{x + w / 2}" y="{ny + 30}"/></bpmndi:BPMNEdge>')
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"
  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" xmlns:di="http://www.omg.org/spec/DD/20100524/DI"
  id="D_{nom}" targetNamespace="https://github.com/valentinratigniet-byte/projet-39-groupe-en-mutation">
<bpmn:collaboration id="C_{nom}"><bpmn:participant id="P_{nom}" name="{escape(titre)}" processRef="{nom}"/></bpmn:collaboration>
<bpmn:process id="{nom}" isExecutable="false"><bpmn:laneSet id="LS_{nom}">{"".join(lanes)}</bpmn:laneSet>
{chr(10).join(sem)}
</bpmn:process>
<bpmndi:BPMNDiagram id="BD_{nom}"><bpmndi:BPMNPlane id="BP_{nom}" bpmnElement="C_{nom}">
<bpmndi:BPMNShape id="P_{nom}_di" bpmnElement="P_{nom}" isHorizontal="true"><dc:Bounds x="{X0}" y="0" width="{largeur}" height="{hauteur}"/></bpmndi:BPMNShape>
{chr(10).join(di)}
</bpmndi:BPMNPlane></bpmndi:BPMNDiagram>
</bpmn:definitions>
'''
    (ICI / sortie).write_text(xml, encoding="utf-8")
    print(sortie, len(noeuds), "éléments,", len(flux), "flux")


# Les tâches « serviceTask » sont celles que la spécification automatise (docs/06_SPECIFICATIONS.md) ;
# les « userTask » restent des décisions humaines.
PA, AP, ACHAT, OUTIL = "Plateforme agréée", "Comptabilité fournisseurs", "Acheteur / valideur", "Contrôles automatiques (Python)"
construire(
    "reception_facture", "Réception d'une facture fournisseur, cible (sociétés françaises)",
    [PA, OUTIL, AP, ACHAT],
    [("s", "startEvent", "Facture déposée par le fournisseur", PA, 0),
     ("conf", "serviceTask", "Contrôler le format et l'adressage", PA, 1),
     ("g_conf", "exclusiveGateway", "Conforme ?", PA, 2),
     ("rejet", "endEvent", "Statut « Rejetée »", PA, 3),
     ("integrer", "serviceTask", "Intégrer à l'ERP, rapprocher commande et réception", OUTIL, 2),
     ("g_rappro", "exclusiveGateway", "Écart avec la commande ?", OUTIL, 3),
     ("valider", "userTask", "Examiner l'écart avec l'acheteur", ACHAT, 3),
     ("g_ok", "exclusiveGateway", "Facture acceptée ?", ACHAT, 4),
     ("refus", "endEvent", "Statut « Refusée » (motif) ou « En litige »", ACHAT, 5),
     ("comptab", "serviceTask", "Comptabiliser, statut « Approuvée »", OUTIL, 4),
     ("payer", "userTask", "Mettre en paiement", AP, 5),
     ("encaisse", "serviceTask", "Statut « Encaissée » transmis par le fournisseur (prestations)", PA, 6),
     ("fin", "endEvent", "Facture soldée", PA, 7)],
    [("s", "conf", ""), ("conf", "g_conf", ""), ("g_conf", "rejet", "non"), ("g_conf", "integrer", "oui"),
     ("integrer", "g_rappro", ""), ("g_rappro", "valider", "oui"), ("g_rappro", "comptab", "non"),
     ("valider", "g_ok", ""), ("g_ok", "refus", "non"), ("g_ok", "comptab", "oui"),
     ("comptab", "payer", ""), ("payer", "encaisse", ""), ("encaisse", "fin", "")],
    [],
    "reception_facture.bpmn")

UK, OUTIL2, CDG, CONSO = "Comptable de la filiale britannique", "Contrôles automatiques (Python)", "Contrôleur de gestion groupe", "Consolidation groupe"
construire(
    "reporting_filiale_uk", "Reporting mensuel de la filiale britannique, cible : J+1 à J+3",
    [UK, OUTIL2, CDG, CONSO],
    [("s", "startEvent", "Fin du mois", UK, 0),
     ("reeval", "userTask", "Réévaluer les soldes en EUR au taux de clôture", UK, 1),
     ("tb", "userTask", "Déposer la trial balance en GBP", UK, 2),
     ("t", "intermediateCatchEvent", "⏱ J+1, 8 h", OUTIL2, 2),
     ("c1", "serviceTask", "Contrôler la correspondance des comptes (C1)", OUTIL2, 3),
     ("g_c1", "exclusiveGateway", "Compte sans correspondance ?", OUTIL2, 4),
     ("mapper", "userTask", "Décider du compte groupe, mettre la table à jour", CDG, 4),
     ("conv", "serviceTask", "Convertir (IAS 21) avec les taux BCE, expliquer l'écart (C2)", OUTIL2, 5),
     ("rappro", "serviceTask", "Rapprocher l'intragroupe des deux côtés (C3 à C5)", OUTIL2, 6),
     ("g_ecart", "exclusiveGateway", "Écart inexpliqué ?", OUTIL2, 7),
     ("arbitrer", "userTask", "Arbitrer avec les deux comptables", CDG, 7),
     ("liasse", "serviceTask", "Produire la liasse en EUR au plan groupe", OUTIL2, 8),
     ("valider", "userTask", "Commenter et valider", CDG, 9),
     ("integrer", "userTask", "Intégrer et éliminer l'intragroupe", CONSO, 10),
     ("fin", "endEvent", "Filiale consolidée", CONSO, 11)],
    [("s", "reeval", ""), ("reeval", "tb", ""), ("tb", "t", ""), ("t", "c1", ""), ("c1", "g_c1", ""),
     ("g_c1", "mapper", "oui"), ("mapper", "c1", ""), ("g_c1", "conv", "non"), ("conv", "rappro", ""),
     ("rappro", "g_ecart", ""), ("g_ecart", "arbitrer", "oui"), ("arbitrer", "rappro", ""),
     ("g_ecart", "liasse", "non"), ("liasse", "valider", ""), ("valider", "integrer", ""), ("integrer", "fin", "")],
    [],
    "reporting_filiale_uk.bpmn")

ADV, OUTIL3, PA2, COMPTA = "ADV (administration des ventes)", "Contrôles automatiques (Python)", "Plateforme agréée", "Comptabilité clients"
construire(
    "emission_facture", "Émission d'une facture client et e-reporting, cible (sociétés françaises)",
    [ADV, OUTIL3, PA2, COMPTA],
    [("s", "startEvent", "Livraison ou prestation terminée", ADV, 0),
     ("creer", "userTask", "Créer la facture dans l'ERP", ADV, 1),
     ("mentions", "serviceTask", "Contrôler les mentions et les doublons (F1 à F7)", OUTIL3, 1),
     ("g_ok", "exclusiveGateway", "Anomalie ?", OUTIL3, 2),
     ("corriger", "userTask", "Corriger la fiche client ou la facture", ADV, 2),
     ("classer", "serviceTask", "Classer le flux (RG7)", OUTIL3, 3),
     ("g_flux", "exclusiveGateway", "Client français assujetti ?", OUTIL3, 4),
     ("deposer", "serviceTask", "Déposer la facture électronique", PA2, 4),
     ("ereport", "serviceTask", "Préparer l'e-reporting (international, B2C)", OUTIL3, 5),
     ("transmettre", "serviceTask", "Transmettre l'e-reporting, 3 fois par mois", PA2, 6),
     ("g_statut", "exclusiveGateway", "Rejetée ?", PA2, 5),
     ("redeposer", "userTask", "Corriger la même facture (pas de nouveau numéro)", COMPTA, 5),
     ("comptab", "serviceTask", "Comptabiliser la vente", COMPTA, 6),
     ("encaisser", "userTask", "Lettrer l'encaissement", COMPTA, 7),
     ("encaissee", "serviceTask", "Statut « Encaissée » si TVA à l'encaissement (RG8)", PA2, 8),
     ("fin", "endEvent", "Facture soldée", COMPTA, 9)],
    [("s", "creer", ""), ("creer", "mentions", ""), ("mentions", "g_ok", ""), ("g_ok", "corriger", "oui"),
     ("corriger", "mentions", ""), ("g_ok", "classer", "non"), ("classer", "g_flux", ""),
     ("g_flux", "deposer", "oui"), ("g_flux", "ereport", "non"), ("ereport", "transmettre", ""),
     ("deposer", "g_statut", ""), ("g_statut", "redeposer", "oui"), ("redeposer", "deposer", ""), ("g_statut", "comptab", "non"),
     ("transmettre", "comptab", ""), ("comptab", "encaisser", ""), ("encaisser", "encaissee", ""), ("encaissee", "fin", "")],
    [],
    "emission_facture.bpmn")
