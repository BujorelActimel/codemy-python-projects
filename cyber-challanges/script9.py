numere = [12, 5, 9, 10, 3, 7, 15, 20]

produs = 1

for numar in numere:
    binar = ""
    copie = numar
    while numar > 0:
        if numar % 2 == 1:
            binar += "1"
        else:
            binar += "0"

        numar //= 2

    if binar[::-1] == binar:
        produs *= copie

print(produs % 1000)
