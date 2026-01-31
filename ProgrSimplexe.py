"""Fatima ELMONTASSIR
   Programme de résolution par la méthode du simplexe (une ou deux phases)"""
import numpy as np
from typing import List, Tuple, Optional
import sys


class Simplexe:
   
    
    def __init__(self):
        """Initialisation des attributs de la classe"""
        self.tableau = None  # Tableau du simplexe
        self.base = []  # Variables en base
        self.non_base = []  # Variables hors base
        self.nb_variables_decision = 0  # Nombre de variables de décision
        self.nb_contraintes = 0  # Nombre de contraintes
        self.nb_variables_ecart = 0  # Nombre de variables d'écart
        self.nb_variables_artificielles = 0  # Nombre de variables artificielles
        self.mode = "max"  # "max" ou "min"
        self.phase = 1  # Phase actuelle (1 ou 2)
        self.iteration = 0  # Compteur d'itérations
        
    def saisir_probleme(self):
        """
        Permet à l'utilisateur de saisir les données du problème
        """
        print("\n" + "="*70)
        print("SAISIE DU PROBLÈME DE PROGRAMMATION LINÉAIRE")
        print("="*70)
        
        # Type d'optimisation
        while True:
            choix = input("\nType d'optimisation (1=Maximisation, 2=Minimisation): ").strip()
            if choix == "1":
                self.mode = "max"
                break
            elif choix == "2":
                self.mode = "min"
                break
            else:
                print("❌ Choix invalide. Entrez 1 ou 2.")
        
        # Nombre de variables de décision
        while True:
            try:
                self.nb_variables_decision = int(input("\nNombre de variables de décision: "))
                if self.nb_variables_decision > 0:
                    break
                else:
                    print("❌ Le nombre doit être positif.")
            except ValueError:
                print("❌ Entrée invalide. Entrez un nombre entier.")
        
        # Coefficients de la fonction objectif
        print(f"\nCoefficients de la fonction objectif (pour {self.nb_variables_decision} variables):")
        while True:
            try:
                coefs_str = input(f"Entrez {self.nb_variables_decision} coefficients séparés par des espaces: ")
                coefs_objectif = list(map(float, coefs_str.split()))
                if len(coefs_objectif) == self.nb_variables_decision:
                    break
                else:
                    print(f"❌ Vous devez entrer exactement {self.nb_variables_decision} coefficients.")
            except ValueError:
                print("❌ Entrée invalide. Utilisez des nombres.")
        
        # Nombre de contraintes
        while True:
            try:
                self.nb_contraintes = int(input("\nNombre de contraintes: "))
                if self.nb_contraintes > 0:
                    break
                else:
                    print("❌ Le nombre doit être positif.")
            except ValueError:
                print("❌ Entrée invalide. Entrez un nombre entier.")
        
        # Saisie des contraintes
        contraintes = []
        print(f"\nSaisie des {self.nb_contraintes} contraintes:")
        print("Types de contraintes: 1=(≤), 2=(≥), 3=(=)")
        
        for i in range(self.nb_contraintes):
            print(f"\n--- Contrainte {i+1} ---")
            
            # Coefficients de la contrainte
            while True:
                try:
                    coefs_str = input(f"Coefficients ({self.nb_variables_decision} valeurs): ")
                    coefs = list(map(float, coefs_str.split()))
                    if len(coefs) == self.nb_variables_decision:
                        break
                    else:
                        print(f"❌ Vous devez entrer {self.nb_variables_decision} coefficients.")
                except ValueError:
                    print("❌ Entrée invalide. Utilisez des nombres.")
            
            # Type de contrainte
            while True:
                type_contrainte = input("Type (1=≤, 2=≥, 3==): ").strip()
                if type_contrainte in ["1", "2", "3"]:
                    type_map = {"1": "<=", "2": ">=", "3": "="}
                    type_c = type_map[type_contrainte]
                    break
                else:
                    print("❌ Choix invalide. Entrez 1, 2 ou 3.")
            
            # Membre droit
            while True:
                try:
                    b = float(input("Membre droit (valeur): "))
                    if b >= 0:
                        break
                    else:
                        print("❌ Le membre droit doit être positif ou nul.")
                except ValueError:
                    print("❌ Entrée invalide. Entrez un nombre.")
            
            contraintes.append({
                'coefficients': coefs,
                'type': type_c,
                'rhs': b
            })
        
        # Construction du problème
        self.construire_tableau_initial(coefs_objectif, contraintes)
    
    def construire_tableau_initial(self, coefs_objectif: List[float], 
                                   contraintes: List[dict]):
        """
        Construit le tableau initial du simplexe en forme standard
        
        Args:
            coefs_objectif: Coefficients de la fonction objectif
            contraintes: Liste des contraintes
        """
        print("\n" + "="*70)
        print("CONSTRUCTION DU TABLEAU INITIAL")
        print("="*70)
        
        # Si minimisation, on multiplie par -1 pour transformer en maximisation
        if self.mode == "min":
            coefs_objectif = [-c for c in coefs_objectif]
            print("\n📌 Minimisation → Transformation en maximisation (coefficients × -1)")
        
        # Analyser les contraintes pour déterminer les variables à ajouter
        self.nb_variables_ecart = 0
        self.nb_variables_artificielles = 0
        
        for contrainte in contraintes:
            if contrainte['type'] == '<=':
                self.nb_variables_ecart += 1
            elif contrainte['type'] == '>=':
                self.nb_variables_ecart += 1
                self.nb_variables_artificielles += 1
            else:  # '='
                self.nb_variables_artificielles += 1
        
        print(f"\n📊 Variables:")
        print(f"   - Décision: {self.nb_variables_decision}")
        print(f"   - Écart: {self.nb_variables_ecart}")
        print(f"   - Artificielles: {self.nb_variables_artificielles}")
        
        # Déterminer si on utilise une ou deux phases
        if self.nb_variables_artificielles > 0:
            print(f"\n⚙️  Méthode: SIMPLEXE À DEUX PHASES (variables artificielles présentes)")
            self.phase = 1
        else:
            print(f"\n⚙️  Méthode: SIMPLEXE À UNE PHASE")
            self.phase = 2
        
        # Dimensions du tableau
        nb_colonnes = (self.nb_variables_decision + 
                      self.nb_variables_ecart + 
                      self.nb_variables_artificielles + 
                      1)  # +1 pour RHS (VB n'est pas une colonne du tableau)
        
        nb_lignes = self.nb_contraintes + 1  # +1 pour la fonction objectif
        
        # Initialiser le tableau
        self.tableau = np.zeros((nb_lignes, nb_colonnes))
        
        # Remplir les contraintes
        idx_ecart = self.nb_variables_decision
        idx_artificielle = self.nb_variables_decision + self.nb_variables_ecart
        
        self.base = []
        idx_contrainte = 0
        
        for i, contrainte in enumerate(contraintes):
            # Coefficients des variables de décision
            for j, coef in enumerate(contrainte['coefficients']):
                self.tableau[i, j] = coef
            
            # Variables d'écart et artificielles
            if contrainte['type'] == '<=':
                self.tableau[i, idx_ecart] = 1
                self.base.append(idx_ecart)
                idx_ecart += 1
            elif contrainte['type'] == '>=':
                self.tableau[i, idx_ecart] = -1
                self.tableau[i, idx_artificielle] = 1
                self.base.append(idx_artificielle)
                idx_ecart += 1
                idx_artificielle += 1
            else:  # '='
                self.tableau[i, idx_artificielle] = 1
                self.base.append(idx_artificielle)
                idx_artificielle += 1
            
            # Membre droit
            self.tableau[i, -1] = contrainte['rhs']
        
        # Ligne de la fonction objectif
        if self.phase == 1:
            # Phase 1: Minimiser la somme des variables artificielles
            # On met -1 pour les variables artificielles (pour maximiser -somme)
            debut_art = self.nb_variables_decision + self.nb_variables_ecart
            for j in range(debut_art, debut_art + self.nb_variables_artificielles):
                self.tableau[-1, j] = -1
            
            # Éliminer les variables artificielles de la base dans Z
            for i in range(self.nb_contraintes):
                if self.base[i] >= debut_art:
                    self.tableau[-1] = self.tableau[-1] - self.tableau[i]
        else:
            # Phase 2 directe: fonction objectif originale
            for j in range(self.nb_variables_decision):
                self.tableau[-1, j] = -coefs_objectif[j]
        
        # Stocker la fonction objectif originale pour la phase 2
        self.coefs_objectif_phase2 = coefs_objectif
        
        # Variables hors base
        self.non_base = [i for i in range(self.nb_variables_decision + 
                                          self.nb_variables_ecart + 
                                          self.nb_variables_artificielles) 
                        if i not in self.base]
    
    def afficher_tableau(self):
        """Affiche le tableau du simplexe de manière formatée"""
        print("\n" + "─"*100)
        if self.phase == 1:
            print(f"TABLEAU DU SIMPLEXE - PHASE 1 - ITÉRATION {self.iteration}")
        else:
            print(f"TABLEAU DU SIMPLEXE - PHASE 2 - ITÉRATION {self.iteration}")
        print("─"*100)
        
        # En-têtes des colonnes
        headers = []
        for i in range(self.nb_variables_decision):
            headers.append(f"x{i+1}")
        for i in range(self.nb_variables_ecart):
            headers.append(f"e{i+1}")
        for i in range(self.nb_variables_artificielles):
            headers.append(f"a{i+1}")
        headers.append("RHS")
        
        # Affichage de l'en-tête
        print(f"{'VB':<6}", end="")
        for h in headers:
            print(f"{h:>10}", end="")
        print()
        print("─"*100)
        
        # Lignes des contraintes
        for i in range(self.nb_contraintes):
            var_base = self.base[i]
            if var_base < self.nb_variables_decision:
                vb_name = f"x{var_base+1}"
            elif var_base < self.nb_variables_decision + self.nb_variables_ecart:
                vb_name = f"e{var_base - self.nb_variables_decision + 1}"
            else:
                vb_name = f"a{var_base - self.nb_variables_decision - self.nb_variables_ecart + 1}"
            
            print(f"{vb_name:<6}", end="")
            nb_cols = self.nb_variables_decision + self.nb_variables_ecart + self.nb_variables_artificielles
            for j in range(nb_cols):
                print(f"{self.tableau[i, j]:10.3f}", end="")
            print(f"{self.tableau[i, -1]:10.3f}")
        
        # Ligne Z (fonction objectif)
        print("─"*100)
        print(f"{'Z':<6}", end="")
        nb_cols = self.nb_variables_decision + self.nb_variables_ecart + self.nb_variables_artificielles
        for j in range(nb_cols):
            print(f"{self.tableau[-1, j]:10.3f}", end="")
        print(f"{self.tableau[-1, -1]:10.3f}")
        print("─"*100)
    
    def choisir_variable_entrante(self) -> Optional[int]:
        """
        Choisit la variable entrante (règle: coefficient négatif le plus petit)
        
        Returns:
            Indice de la variable entrante, ou None si optimal
        """
        # On cherche le coefficient négatif le plus petit dans la ligne Z
        ligne_z = self.tableau[-1, :-1]
        
        min_coef = 0
        col_entrante = None
        
        # En phase 1, on ne considère pas les variables artificielles
        if self.phase == 1:
            debut_art = self.nb_variables_decision + self.nb_variables_ecart
            for j in range(debut_art):
                if ligne_z[j] < min_coef:
                    min_coef = ligne_z[j]
                    col_entrante = j
        else:
            # En phase 2, on considère toutes les variables sauf les artificielles
            for j in self.non_base:
                if j < self.nb_variables_decision + self.nb_variables_ecart:
                    if ligne_z[j] < min_coef:
                        min_coef = ligne_z[j]
                        col_entrante = j
        
        return col_entrante
    
    def choisir_variable_sortante(self, col_entrante: int) -> Optional[int]:
        """
        Choisit la variable sortante (règle du ratio minimum)
        
        Args:
            col_entrante: Indice de la variable entrante
            
        Returns:
            Indice de la ligne (variable sortante), ou None si non borné
        """
        ratios = []
        
        for i in range(self.nb_contraintes):
            if self.tableau[i, col_entrante] > 1e-10:  # Coefficient positif
                ratio = self.tableau[i, -1] / self.tableau[i, col_entrante]
                ratios.append((ratio, i))
            else:
                ratios.append((float('inf'), i))
        
        # Vérifier si le problème est non borné
        if all(r[0] == float('inf') for r in ratios):
            return None
        
        # Trouver le ratio minimum
        min_ratio, ligne_sortante = min(ratios)
        
        return ligne_sortante
    
    def pivoter(self, ligne_pivot: int, col_pivot: int):
        """
        Effectue une opération de pivotage
        
        Args:
            ligne_pivot: Indice de la ligne pivot
            col_pivot: Indice de la colonne pivot
        """
        pivot = self.tableau[ligne_pivot, col_pivot]
        
        # Diviser la ligne pivot par l'élément pivot
        self.tableau[ligne_pivot] = self.tableau[ligne_pivot] / pivot
        
        # Éliminer les autres éléments de la colonne pivot
        for i in range(self.tableau.shape[0]):
            if i != ligne_pivot:
                facteur = self.tableau[i, col_pivot]
                self.tableau[i] = self.tableau[i] - facteur * self.tableau[ligne_pivot]
        
        # Mettre à jour la base
        self.base[ligne_pivot] = col_pivot
        self.non_base = [i for i in range(self.nb_variables_decision + 
                                          self.nb_variables_ecart + 
                                          self.nb_variables_artificielles) 
                        if i not in self.base]
    
    def resoudre(self):
        """Résout le problème par la méthode du simplexe"""
        self.iteration = 0
        self.afficher_tableau()
        
        # Phase 1: Élimination des variables artificielles
        if self.phase == 1:
            print("\n" + "="*70)
            print("🔄 PHASE 1: ÉLIMINATION DES VARIABLES ARTIFICIELLES")
            print("="*70)
            
            while True:
                col_entrante = self.choisir_variable_entrante()
                
                if col_entrante is None:
                    # Vérifier si toutes les variables artificielles sont nulles
                    debut_art = self.nb_variables_decision + self.nb_variables_ecart
                    valeur_z = self.tableau[-1, -1]
                    
                    if abs(valeur_z) < 1e-6:
                        print("\n✅ Phase 1 terminée: Variables artificielles éliminées")
                        print(f"   Valeur de Z = {valeur_z:.6f} ≈ 0")
                        break
                    else:
                        print("\n❌ PROBLÈME INFAISABLE")
                        print(f"   Les variables artificielles ne peuvent pas être éliminées")
                        print(f"   Valeur de Z = {valeur_z:.6f} ≠ 0")
                        return None
                
                ligne_sortante = self.choisir_variable_sortante(col_entrante)
                
                if ligne_sortante is None:
                    print("\n❌ PROBLÈME NON BORNÉ (Phase 1)")
                    return None
                
                # Afficher les choix
                var_entrante_name = self.nom_variable(col_entrante)
                var_sortante_name = self.nom_variable(self.base[ligne_sortante])
                
                print(f"\n➡️  Variable entrante: {var_entrante_name} (colonne {col_entrante})")
                print(f"⬅️  Variable sortante: {var_sortante_name} (ligne {ligne_sortante})")
                
                self.pivoter(ligne_sortante, col_entrante)
                self.iteration += 1
                self.afficher_tableau()
            
            # Transition vers la phase 2
            self.phase = 2
            self.iteration = 0
            
            print("\n" + "="*70)
            print("🔄 PHASE 2: OPTIMISATION DE LA FONCTION OBJECTIF")
            print("="*70)
            
            # Remplacer la ligne Z par la fonction objectif originale
            self.tableau[-1, :] = 0
            for j in range(self.nb_variables_decision):
                self.tableau[-1, j] = -self.coefs_objectif_phase2[j]
            
            # Éliminer les variables de base de la ligne Z
            for i in range(self.nb_contraintes):
                var_base = self.base[i]
                if var_base < self.nb_variables_decision + self.nb_variables_ecart:
                    if abs(self.tableau[-1, var_base]) > 1e-10:
                        facteur = self.tableau[-1, var_base]
                        self.tableau[-1] = self.tableau[-1] - facteur * self.tableau[i]
            
            self.afficher_tableau()
        
        # Phase 2: Optimisation
        while True:
            col_entrante = self.choisir_variable_entrante()
            
            if col_entrante is None:
                print("\n✅ SOLUTION OPTIMALE ATTEINTE")
                return self.extraire_solution()
            
            ligne_sortante = self.choisir_variable_sortante(col_entrante)
            
            if ligne_sortante is None:
                print("\n❌ PROBLÈME NON BORNÉ")
                print("   La fonction objectif peut croître indéfiniment")
                return None
            
            # Afficher les choix
            var_entrante_name = self.nom_variable(col_entrante)
            var_sortante_name = self.nom_variable(self.base[ligne_sortante])
            
            print(f"\n➡️  Variable entrante: {var_entrante_name} (colonne {col_entrante})")
            print(f"⬅️  Variable sortante: {var_sortante_name} (ligne {ligne_sortante})")
            
            self.pivoter(ligne_sortante, col_entrante)
            self.iteration += 1
            self.afficher_tableau()
    
    def nom_variable(self, indice: int) -> str:
        """Retourne le nom d'une variable à partir de son indice"""
        if indice < self.nb_variables_decision:
            return f"x{indice+1}"
        elif indice < self.nb_variables_decision + self.nb_variables_ecart:
            return f"e{indice - self.nb_variables_decision + 1}"
        else:
            return f"a{indice - self.nb_variables_decision - self.nb_variables_ecart + 1}"
    
    def extraire_solution(self) -> dict:
        """
        Extrait la solution optimale du tableau final
        
        Returns:
            Dictionnaire contenant la solution
        """
        solution = {
            'variables': {},
            'valeur_objectif': 0
        }
        
        # Extraire les valeurs des variables de décision
        for j in range(self.nb_variables_decision):
            if j in self.base:
                ligne = self.base.index(j)
                solution['variables'][f'x{j+1}'] = self.tableau[ligne, -1]
            else:
                solution['variables'][f'x{j+1}'] = 0
        
        # Valeur de la fonction objectif
        valeur_z = self.tableau[-1, -1]
        
        # Si c'était une minimisation, on revient à la valeur réelle
        if self.mode == "min":
            valeur_z = -valeur_z
        
        solution['valeur_objectif'] = valeur_z
        
        return solution
    
    def afficher_solution(self, solution: dict):
        """Affiche la solution finale de manière formatée"""
        if solution is None:
            return
        
        print("\n" + "="*70)
        print("🎯 SOLUTION OPTIMALE")
        print("="*70)
        
        print("\n Variables de décision:")
        for var, valeur in solution['variables'].items():
            print(f"   {var} = {valeur:.6f}")
        
        print(f"\n Valeur optimale de la fonction objectif: {solution['valeur_objectif']:.6f}")
        
        type_opt = "Maximisation" if self.mode == "max" else "Minimisation"
        print(f"   ({type_opt})")
        print("="*70)


def exemple_demonstration():
    """
    Exemple de démonstration avec un problème prédéfini
    """
    print("\n" + "="*70)
    print("EXEMPLE DE DÉMONSTRATION")
    print("="*70)
    print("\nProblème exemple:")
    print("Maximiser: Z = 3x₁ + 2x₂")
    print("Sous contraintes:")
    print("   2x₁ + x₂ ≤ 18")
    print("   2x₁ + 3x₂ ≤ 42")
    print("   3x₁ + x₂ ≤ 24")
    print("   x₁, x₂ ≥ 0")
    
    # Création manuelle du problème
    simplexe = Simplexe()
    simplexe.mode = "max"
    simplexe.nb_variables_decision = 2
    simplexe.nb_contraintes = 3
    
    coefs_objectif = [3, 2]
    contraintes = [
        {'coefficients': [2, 1], 'type': '<=', 'rhs': 18},
        {'coefficients': [2, 3], 'type': '<=', 'rhs': 42},
        {'coefficients': [3, 1], 'type': '<=', 'rhs': 24}
    ]
    
    simplexe.construire_tableau_initial(coefs_objectif, contraintes)
    solution = simplexe.resoudre()
    simplexe.afficher_solution(solution)


def main():
    """Fonction principale du programme"""
    print("\n" + "="*70)
    print("     PROGRAMME DE RÉSOLUTION PAR LA MÉTHODE DU SIMPLEXE")
    print("="*70)
    print("\nCe programme résout des problèmes de programmation linéaire")
    print("en utilisant la méthode du simplexe (une ou deux phases).")
    
    while True:
        print("\n" + "─"*70)
        print("MENU PRINCIPAL")
        print("─"*70)
        print("1. Saisir un nouveau problème")
        print("2. Voir un exemple de démonstration")
        print("3. Quitter")
        
        choix = input("\nVotre choix: ").strip()
        
        if choix == "1":
            simplexe = Simplexe()
            simplexe.saisir_probleme()
            solution = simplexe.resoudre()
            simplexe.afficher_solution(solution)
            
        elif choix == "2":
            exemple_demonstration()
            
        elif choix == "3":
            print("\n👋 Merci d'avoir utilisé le programme!")
            print("="*70)
            sys.exit(0)
            
        else:
            print("❌ Choix invalide. Veuillez entrer 1, 2 ou 3.")


if __name__ == "__main__":
    main()