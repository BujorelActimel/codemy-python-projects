import random
import os

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

# Romanian words with their meanings shown when game ends
WORDS = {
    'SARMALE': 'cabbage rolls with meat',
    'COZONAC': 'sweet bread with nuts',
    'MAMALIGA': 'polenta',
    'PLACINTA': 'pie/pastry',
    'TUICA': 'plum brandy',
    'BUCURESTI': 'capital city',
    'CLUJ': 'major city in Transilvania',
    'BRASOV': 'mountain city',
    'CONSTANTA': 'beach city',
    'CARPATI': 'mountain range',
    'MOLDOVA': 'region of Romania',
    'ARDEAL': 'Transilvania region',
    'DRACULA': 'famous folklore character',
    'HORA': 'traditional dance',
    'DOINA': 'traditional song'
}

HANGMAN = [
    '''
       .
       |
       |
       |
    =======''',
    '''
    O  .
       |
       |
       |
    =======''',
    '''
    O  .
    |  |
       |
       |
    =======''',
    '''
    O  .
   /|  |
       |
       |
    =======''',
    '''
    O  .
   /|\ |
       |
       |
    =======''',
    '''
    O  .
   /|\ |
   /   |
       |
    =======''',
    '''
    O  .
   /|\ |
   / \ |
       |
    ======='''
]

def display_game(word, guessed, wrong):
    clear()
    print("=== Spanzuratoarea ===")
    print(HANGMAN[len(wrong)])
    
    # Show word progress
    display = ''
    for letter in word:
        if letter in guessed:
            display += letter + ' '
        else:
            display += '_ '
    print("\nWord:", display)
    
    print("\nGuessed letters:", ' '.join(sorted(guessed)))
    print(f"Tries left: {6 - len(wrong)}")

def main():
    score = 0
    while True:
        # Pick a word
        word = random.choice(list(WORDS.keys()))
        guessed = set()
        wrong = set()
        
        while len(wrong) < 6:
            display_game(word, guessed, wrong)
            
            guess = input("\nGuess a letter (or 'quit' to end): ").upper()
            
            if guess == 'QUIT':
                return
            
            # Input validation
            if len(guess) != 1 or not guess.isalpha():
                input("Please enter a single letter! Press Enter...")
                continue
            
            if guess in guessed:
                input("You already tried that letter! Press Enter...")
                continue
            
            # Process guess
            guessed.add(guess)
            if guess not in word:
                wrong.add(guess)
            
            # Check for win
            won = all(letter in guessed for letter in word)
            if won:
                score += 1
                display_game(word, guessed, wrong)
                print(f"\nBravo! The word was: {word}")
                print(f"Meaning: {WORDS[word]}")
                print(f"Words guessed: {score}")
                input("\nPress Enter for next word...")
                break
        
        # Game over
        if len(wrong) >= 6:
            display_game(word, guessed, wrong)
            print(f"\nGame Over! The word was: {word}")
            print(f"Meaning: {WORDS[word]}")
            print(f"Words guessed correctly: {score}")
            
            if score > 5:
                print("Fantastic! You really know Romania!")
            elif score > 2:
                print("Very good! You're learning about Romania!")
            else:
                print("Good try! Keep learning Romanian words!")
            break

if __name__ == "__main__":
    main()