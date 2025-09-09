def shift_character(character: chr, steps: int):
    if character == ' ':
        return ' '
    elif character.islower():
        return chr((ord(character) - ord('a') - steps) % 25 + ord('a'))
    else:
        return chr((ord(character) - ord('A') - steps) % 25 + ord('A'))