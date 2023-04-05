import csv
import sys

filename = sys.argv[1]

# Création des données à écrire
data =[["#it",'Ours', 'Poisson', 'Arbre']]

# Écriture des données dans le fichier CSV
def csvappend(filename, data):
    with open(filename, 'a', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerows(data)

def csvwrite(filename, data):
    with open(filename, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerows(data)
# csvappend(filename,data)
