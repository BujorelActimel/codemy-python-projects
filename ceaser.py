# SULPXO QLYHO GHVFLIUDW
from utils import shift_character


def ceaser_decoder(text, cheie):
    result = ""

    for litera in text:
        if litera == ' ':
            result += ' '
        else:
            result += shift_character(litera, cheie)
    
    print(result)


# for i in range(26):
ceaser_decoder("SULPXO QLYHO GHVFLIUDW", 3)