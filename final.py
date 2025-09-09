# YROO V-Z RMGLIB

# Y 
# diferenta = 24

def solve_final(text):
    resultat = ""

    for litera in text:
        if litera == "-":
            resultat += "-"
        else:
            diferenta = (ord('A') + 26) - ord(litera)
            resultat += chr(ord('A') + diferenta - 1)

    print(resultat)

solve_final("YROO V-Z RMGLIB")