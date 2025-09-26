# French Academic Salary Calculator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Python script to compute the **net monthly salary** of French academic
researchers (MCF, PU, CR, DR) based on official pay scales, with
detailed breakdown.

Useful for **researchers and academics in France**
who want to understand and simulate their payslip.

---

## Usage

```bash
# Clone repository
git clone https://github.com/mbombar/french-academic-salary.git
cd french-academic-salary

# Run (example: MCF, normal class, echelon 3, with RIPEC C1 = 350€)
./salary_estimator.py --echelon 3 --corps MCF --classe normale --C1 400 --No2Smic --verbose
                Description     Gains  Retenues
    Traitement brut mensuel 2899.52 €          
Retenue pour pension civile           -321.85 €
              Indemnité CSG   20.33 €          
     Participation Mutuelle      15 €          
           RIPEC C1 mensuel  400.00 €          
                 Total brut 3287.43 €          
                Dont primes  420.33 €          
         CSG Non Déductible            -77.87 €
             CSG Déductible           -220.64 €
                       CRDS            -16.22 €
                       RAFP            -19.40 €
    Transfert primes/points            -32.42 €
        Salaire net mensuel 2646.46 €          

Salaire net mensuel (MCF classe normale, échelon 3): 2646.46 €
Montant maximal des mensualités pour un prêt mensuel (taux d'endettement à 35%): 926.00 €
