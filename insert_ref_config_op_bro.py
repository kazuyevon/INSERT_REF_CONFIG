import requests
import sys
import json
import csv
# Import de la fonction de connexion depuis le module local login_ing
from login_ing import get_login

# Récupération des en-têtes d'authentification (tokens, etc.)
headers = get_login()
# Si la récupération des en-têtes échoue (None), on arrête le programme
if headers is None:
    input("Problème de login")
    sys.exit()
# Lecture du fichier CSV et stockage de la première colonne dans product_configuration_ids
with open('conf_a_branche.csv', mode='r') as csvfile:  # Remplacez par le chemin de votre fichier CSV
    csv_reader = csv.reader(csvfile, delimiter=";")
    product_configuration_ids = [row[0] for row in csv_reader] 
    product_configuration_ids.pop(0)

# Exécution principale : itération sur chaque ID de configuration produit
for product_configuration_id in product_configuration_ids:
    # Construction de l'URL pour récupérer la configuration du produit via l'API
    # On demande spécifiquement les relations PrintersProductConfigurations et leurs imprimantes associées
    url_product_configuration = f"https://api.imprimerie-europeenne.com/v1/backend/product-configurations/{product_configuration_id}?contain=PrintersProductConfigurations,PrintersProductConfigurations.Printers[id,name]"
    
    # Appel API GET pour récupérer les données
    response_product_configuration = requests.get(url_product_configuration,headers=headers)
    
    # Gestion des erreurs de réponse API
    if response_product_configuration.status_code != 200:
        print("Impossible de récupérer la liste de produit.")
        input("Appuyez sur Entrée pour fermer la console...")
        sys.exit()
    # Si la réponse contient des données
    elif len(response_product_configuration.json()['data']) > 0:
        # Extraction des données de configuration
        product_configurations = response_product_configuration.json()['data']
        
        new_printers_product_configurations = []
        references_to_update = False
        # Parcours des configurations d'imprimantes associées au produit
        for i, printers_product_configuration in enumerate(product_configurations['printers_product_configurations']):
            id = printers_product_configuration['id']
            printer_id = printers_product_configuration['printer_id']
            reference = printers_product_configuration['reference']
            
            # Ciblage d'une imprimante spécifique (ID 11) Atelier 14 sur Imprimerie Européenne
            if printer_id == 11:
                # Extraction du format (ex: A4) à partir de la référence (ex: suppression de PBR et prise des 2 premiers caractères)
                size = reference.split(" ")[0].replace("PBR", "")[:2]
                # Vérifie qu'il n'y a pas d'autres configs de couverture déjà
                # Identifie les configurations à brancher correctement au système
                if reference.startswith("PQB") and f"ZBR{size}25UU" in reference:
                    references_to_update = True
                    # Si la référence contient des séparateurs "|", on la découpe pour modification
                    if "|" in reference:
                        reference_split = reference.split("|")
                        # Logique de remplacement conditionnel basée sur des sous-chaînes spécifiques (ex: "13 4G", "17 4M", etc.)
                        # On définit 'new_child' qui remplacera une partie de la référence
                        if "13 4G" in reference:
                            new_child = f"ZBR{size}44UU13 4G"
                        elif "13 4M" in reference:
                            new_child = f"ZBR{size}44UU13 4M"
                        
                        elif "17 4G" in reference:
                            new_child = f"ZBR{size}44UU17 4G"
                        elif "17 4M" in reference:
                            new_child = f"ZBR{size}44UU17 4M"

                        elif "20 4G" in reference:
                            new_child = f"ZBR{size}44UU20 4G"
                        elif "20 4M" in reference:
                            new_child = f"ZBR{size}44UU20 4M"

                        elif "25 4G" in reference:
                            new_child = f"ZBR{size}44UU25 4G"
                        elif "25 4M" in reference:
                            new_child = f"ZBR{size}44UU25 4M"

                        elif "30 4G" in reference:
                            new_child = f"ZBR{size}44UU30 4G"
                        elif "30 4M" in reference:
                            new_child = f"ZBR{size}44UU30 4M"
                        
                        elif "O3 04" in reference:
                            new_child = f"ZBR{size}44UUO3 04"
                        
                        elif "R3 04" in reference:
                            new_child = f"ZBR{size}44UUR3 04"
                        
                        elif "O2 04" in reference:
                            new_child = f"ZBR{size}44UUO2 04"
                        
                        elif "R7 04" in reference:
                            new_child = f"ZBR{size}44UUR7 04"
                        
                        # Positionnement de la nouvelle référence (couverture)
                        # Si présence de ZBRXXXXAA00/01 (papier couché mat/brillant), on modifie l'index 2, sinon l'index 1
                        if "ZBRXXXXAA00" in reference or "ZBRXXXXAA01" in reference:
                            # mettre la couverture après le papier couché mat ou brillant
                            reference_split[2] = new_child
                        else:
                            reference_split[1] = new_child
                        
                        # Reconstruction de la référence complète
                        reference = "|".join(reference_split)
                        product_configurations['printers_product_configurations'][i]['reference'] = reference
                
                
        # Si des références ont été marquées pour mise à jour
        if references_to_update:
            headers.update({'Content-Type': 'application/json'})
            # Préparation des données JSON à envoyer
            json_data = {
                "printers_product_configurations" : product_configurations['printers_product_configurations']
                }
            json_str = json.dumps(json_data)
            
            # URL pour la mise à jour (PUT) de la configuration
            url_update_references = f"https://api.imprimerie-europeenne.com/v1/backend/product-configurations/{product_configuration_id}"
            response_update_references = requests.put(url_update_references,headers=headers, data=json_str)
            if response_update_references.status_code != 200:
                print(f"Impossible de modifier la reference : {reference}")
                input("Appuyez sur Entrée pour fermer la console...")
                sys.exit()
            else:
                print(f"Modification ok {product_configuration_id},  la reference : {reference}")

        