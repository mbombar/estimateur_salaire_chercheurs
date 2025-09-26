#!/bin/python3

import pandas as pd
import argparse

RIPEC_C1_ANNUEL = 4800 # update 2025-06-24

TPP_ANNUEL_CATEG_A = 389.00

def calculer_salaire_net_avec_indemnite(echelon, corps='MCF', classe='normale', verbose=False, dSMIC=True, C1=RIPEC_C1_ANNUEL, C2=0, C3=0, mutuelle=15, autre=0):
    valeur_point = 4.92278

    # SMIC brut mensuel au 1er janvier 2025
    smic_mensuel = 1801.80  # En euros
    seuil_2_smic = 2 * smic_mensuel  # Seuil de 2 SMICs

    # Grilles indiciaires pour les différents corps
    grilles = {
        'MCF': {
            'normale': {
                1: {'indice': 479},
                2: {'indice': 536},
                3: {'indice': 589},
                4: {'indice': 648},
                5: {'indice': 698},
                6: {'indice': 744},
                7: {'indice': 774},
                8: {'indice': 808},
                9: {'indice': 835},
            },
            'hors_classe': {
                1: {'indice': 683},
                2: {'indice': 721},
                3: {'indice': 759},
                4: {'indice': 801},
                5: {'indice': 835},
                6: {'indice': 895},
                7: {'indice': 930},
                8: {'indice': 977},
            },
            'exceptionelle': {
                1: {'indice': 977},
                2: {'indice': 1027},
                3: {'indice': 1027},
            }
        },
        'PU': {
            'normale': {
                1: {'indice': 672},
                2: {'indice': 710},
                3: {'indice': 748},
                4: {'indice': 790},
                5: {'indice': 835},
                6: {'indice': 895},
                7: {'indice': 1027},
            },
            'hors_classe': {
                1: {'indice': 1083},
                2: {'indice': 1142},
                3: {'indice': 1214},
                4: {'indice': 1271},
                5: {'indice': 1322},
            },
            'exceptionnelle': {
                1: {'indice': 1391},
                2: {'indice': 1452},
            }
        },
        'CR': {
            'normale': {
                1: {'indice': 479},
                2: {'indice': 515},
                3: {'indice': 565},
                4: {'indice': 605},
                5: {'indice': 648},
                6: {'indice': 698},
                7: {'indice': 744},
                8: {'indice': 774},
                9: {'indice': 808},
                10: {'indice': 835},
            },
            'hors_classe': {
                1: {'indice': 648},
                2: {'indice': 683},
                3: {'indice': 721},
                4: {'indice': 763},
                5: {'indice': 808},
                6: {'indice': 835},
                7: {'indice': 895},
                8: {'indice': 977},
            }
        },
        'DR': {
            'DR2': {
                1: {'indice': 672},
                2: {'indice': 710},
                3: {'indice': 748},
                4: {'indice': 790},
                5: {'indice': 835},
                6: {'indice': 895},
                7: {'indice': 977},
            },
            'DR1': {
                1: {'indice': 835},
                2: {'indice': 977},
                3: {'indice': 1178},
            },
            'exceptionnelle': {
                1: {'indice': 1178},
                2: {'indice': 1334},
            }
        }
    }
    
    # Vérification de la validité de l'échelon
    if corps not in grilles or classe not in grilles[corps] or echelon not in grilles[corps][classe]:
        raise ValueError("Échelon invalide pour la classe spécifiée.")

    # Indice majoré correspondant à l'échelon
    indice_majore = grilles[corps][classe][echelon]['indice']

    # Calcul du traitement brut mensuel
    traitement_brut_mensuel = indice_majore * valeur_point

    # Indemnité Compensatrice CSG
    indemnite_compensatrice_csg = 20.33

    # Montant mensuel de la composante C1 du RIPEC
    ripec_c1_mensuel = C1

    # Composante C2 du RIPEC
    ripec_c2_mensuel = C2

    # Composante C3 du RIPEC
    ripec_c3_mensuel = C3

    # Autres primes (PEDR, ERC)
    autres_primes = autre

    # Primes avant "Transfert primes/points" (TPP)
    primes_brut = indemnite_compensatrice_csg + ripec_c1_mensuel + ripec_c2_mensuel + ripec_c3_mensuel + autres_primes

    # Application de l'indemnité différentielle 2 SMICs si nécessaire
    if dSMIC:
        indemnite_differentielle = max(0, seuil_2_smic - (traitement_brut_mensuel + primes_brut))
    else:
        indemnite_differentielle = 0

    # Primes après TPP (abattement plafonné au montant de primes effectivement perçues)
    tpp_mensuel = TPP_ANNUEL_CATEG_A/12.0
    tpp_applique = min(tpp_mensuel, max(0.0, primes_brut)) # si primes < TPP, on ne peut pas déduire plus

    primes = primes_brut - tpp_applique + indemnite_differentielle
    primes_brut += indemnite_differentielle

    # Traitement brut total avec primes
    traitement_brut_total = traitement_brut_mensuel + primes

    # Assiette CSG/CRDS = 98,25 % du (traitement + primes nettes TPP)
    csg_base = (traitement_brut_total + mutuelle) * 0.9825

    # Calcul des cotisations et contributions
    retenue_pc = traitement_brut_mensuel * 0.1110  # Retenue pour pension civile
    csg_non_deductible = csg_base * 0.024   # 2,40 %
    csg_deductible     = csg_base * 0.068   # 6,80 %
    crds               = csg_base * 0.005   # 0,50 %
    csg = csg_non_deductible + csg_deductible

    rafp = (primes) * 0.05  # Cotisation RAFP sur les primes et indemnités
    transfert_primes_points = tpp_applique  # Transfert primes/points

    # Calcul du salaire net
    salaire_net = (traitement_brut_total -
                   (retenue_pc + csg + crds + rafp))+mutuelle
    if verbose:
        data = [
            ["Traitement brut mensuel", f"{traitement_brut_mensuel:.2f} €", ""],
            ["Retenue pour pension civile", "", f"-{retenue_pc:.2f} €"],
            ["Indemnité CSG", f"{indemnite_compensatrice_csg} €", ""],
            ["Participation Mutuelle", f"{mutuelle} €", ""],
            ["RIPEC C1 mensuel", f"{ripec_c1_mensuel:.2f} €", ""],
        ]
        if ripec_c2_mensuel > 0:
            data.append(["RIPEC C2 mensuel", f"{ripec_c2_mensuel:.2f} €", ""])
        if ripec_c3_mensuel > 0:
            data.append(["RIPEC C3 mensuel", f"{ripec_c3_mensuel:.2f} €", ""])
        if autres_primes > 0:
            ["Primes additionnelles", f"{autres_primes:.2f} €", ""],
        if indemnite_differentielle > 0:
            data.append(["Indemnité différentielle", f"{indemnite_differentielle:.2f} €", ""])
        data.extend([
            ["Total brut", f"{traitement_brut_total + indemnite_differentielle:.2f} €", ""],
            ["Dont primes", f"{primes_brut:.2f} €", ""],
            ["CSG Non Déductible", "", f"-{csg_non_deductible:.2f} €"],
            ["CSG Déductible", "", f"-{csg_deductible:.2f} €"],
            ["CRDS", "", f"-{crds:.2f} €"],
            ["RAFP", "", f"-{rafp:.2f} €"],
            ["Transfert primes/points", "", f"-{transfert_primes_points:.2f} €"],
            ["Salaire net mensuel", f"{salaire_net:.2f} €", ""]
        ])
        df = pd.DataFrame(data, columns=["Description", "Gains", "Retenues"])
        print(df.to_string(index=False))

    return salaire_net, indemnite_differentielle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Calcul du salaire net d'un Maître de Conférences en France.")
    parser.add_argument("--echelon", type=int, nargs="?", help="Échelon du MCF (entre 1 et 9)")
    parser.add_argument("--corps", type=str, choices=["MCF", "PU", "CR", "DR"], default="MCF", help="Corps (MCF, PU, CR, DR)")
    parser.add_argument("--classe", type=str, choices=["normale", "hors_classe", "exceptionnelle", "DR2", "DR1"], default="normale", help="Classe (normale, hors classe, exceptionnelle)")
    parser.add_argument("--C1", type=int, nargs="?", help=f"(Optionnel) Précise le montant de la C1 au moment du calcul. Par défaut, C1 = {RIPEC_C1_ANNUEL/12:.2f}€", default=RIPEC_C1_ANNUEL/12)
    parser.add_argument("--C2", type=int, nargs="?", help="Montant mensuel de la prime C2", default=0)
    parser.add_argument("--C3", type=int, nargs="?", help="Montant mensuel de la prime C3", default=0)
    parser.add_argument("--autre", type=int, nargs="?", help="Autres Primes (PEDR, ERC...)", default=0)

    parser.add_argument("--No2Smic", action="store_false", help="Retire l'indemnité 2SMICs", default=True)
    parser.add_argument("--mutuelle", type=int, nargs="?", help="Participation Mutuelle Employeur", default=15)


    parser.add_argument("--verbose", action="store_true", help="Affiche une fiche de paie détaillée")


    args = parser.parse_args()

    if args.corps == "DR":
        if args.classe == "normale":
            args.classe = "DR2"
        if args.classe == "hors_classe":
            args.classe = "DR1"

    if args.echelon is None:
        parser.print_help()

    else:
        salaire_net, indemnite_diff = calculer_salaire_net_avec_indemnite(args.echelon, args.corps, args.classe, args.verbose, dSMIC=args.No2Smic, C1=args.C1, C2=args.C2, C3=args.C3, mutuelle=args.mutuelle, autre=args.autre)
        print(f"\nSalaire net mensuel ({args.corps} classe {args.classe}, échelon {args.echelon}): {salaire_net:.2f} €")
        print(f"Montant maximal des mensualités pour un prêt mensuel (taux d'endettement à 35%): {0.3499*salaire_net:.2f} €")
        if indemnite_diff:
            print(f"Indemnité différentielle: {indemnite_diff:.2f} €")
