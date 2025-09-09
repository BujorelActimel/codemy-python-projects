numere = [28, 31, 33, 496, 42, 8128]

suma = 0

for numar in numere:
    suma_divizori = 0
    for div in range(1, numar//2+1):
        if numar % div == 0:
            suma_divizori += div
    
    if suma_divizori == numar:
        suma += numar

print(suma)
