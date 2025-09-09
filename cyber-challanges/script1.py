mesaj1 = "XKYAXK YK YGZBKXK"

alfabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

for caracter in mesaj1:
    if caracter.isalpha():
        poz = alfabet.index(caracter)
        poz -= 10
        print(alfabet[poz], end="")
    else:
        print(caracter, end="")

print()


# FAIL DEOCAMDATA