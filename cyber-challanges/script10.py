numere = [1234, 8765, 2468, 1357, 9999]

suma = 0

for numar in numere:
    resturi = ""
    copie = numar
    while numar != 0:
        if numar % 10 % 2 == 0:
            resturi += "0"
        else:
            resturi += "1"

        numar //= 10

    alternant = True

    for i in range(len(resturi)-1):
        if resturi[i] == resturi[i+1]:
            alternant = False

    if alternant == True:
        suma += copie


print(suma)
