# Aplicatie simpla de buget in Pygame Zero

import json
import pgzrun
import os

os.environ['SDL_VIDEO_WINDOW_POS'] = 'center'

# Setari pentru fereastra aplicatiei
WIDTH = 800
HEIGHT = 600
TITLE = "Buget Personal Simplu"

# Culori
BACKGROUND = (245, 245, 245)
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
PRIMARY = (65, 105, 225)    # RoyalBlue
SUCCESS = (50, 205, 50)     # LimeGreen
DANGER = (220, 20, 60)      # Crimson
GRAY = (128, 128, 128)

# Date buget
budget = {
    "balance": 0,
    "transactions": []
}

# Stare aplicatie
current_screen = "main"     # main, add
input_amount = ""
input_description = ""
is_amount_active = False
is_description_active = False
is_income = True
message = None
message_timer = 0

# Elemente UI
add_income_button = Rect((WIDTH//2 - 180, HEIGHT - 80), (160, 50))
add_expense_button = Rect((WIDTH//2 + 20, HEIGHT - 80), (160, 50))
back_button = Rect((20, 20), (100, 40))
save_button = Rect((WIDTH//2 - 75, 340), (150, 50))
amount_input = Rect((WIDTH//2 - 150, 160), (300, 40))
description_input = Rect((WIDTH//2 - 150, 240), (300, 40))

def load_budget():
    global budget
    try:
        if os.path.exists("budget_data.json"):
            with open("budget_data.json", "r") as file:
                budget = json.load(file)
    except Exception as e:
        print(f"Eroare la incarcarea datelor: {e}")

def save_budget():
    try:
        with open("budget_data.json", "w") as file:
            json.dump(budget, file)
        show_message("Date salvate!")
    except Exception as e:
        show_message("Eroare la salvare!")

def add_transaction(amount, description, is_income=True):
    # Adauga o noua tranzactie
    transaction = {
        "amount": amount,
        "description": description,
        "is_income": is_income
    }
    
    budget["transactions"].append(transaction)
    
    # Actualizeaza soldul
    if is_income:
        budget["balance"] += amount
    else:
        budget["balance"] -= amount
    
    save_budget()

def get_total_income():
    return sum(t["amount"] for t in budget["transactions"] if t["is_income"])

def get_total_expenses():
    return sum(t["amount"] for t in budget["transactions"] if not t["is_income"])

def show_message(text):
    global message, message_timer
    message = text
    message_timer = 2  # secunde

def draw():
    screen.fill(BACKGROUND)
    
    if current_screen == "main":
        draw_main_screen()
    elif current_screen == "add":
        draw_add_screen()
    
    # Afisare mesaj
    if message and message_timer > 0:
        msg_rect = Rect((WIDTH//2 - 150, 100), (300, 50))
        screen.draw.filled_rect(msg_rect, PRIMARY)
        screen.draw.text(message, center=msg_rect.center, fontsize=20, color=WHITE)

def draw_main_screen():
    # Titlu
    screen.draw.text("Buget Personal", midtop=(WIDTH//2, 30), fontsize=36, color=BLACK)
    
    # Card sold
    balance_card = Rect((WIDTH//2 - 150, 100), (300, 100))
    screen.draw.filled_rect(balance_card, WHITE)
    screen.draw.rect(balance_card, PRIMARY)
    
    balance_text = "Sold Curent:"
    balance_amount = f"{budget['balance']} Lei"
    
    screen.draw.text(balance_text, midtop=(balance_card.centerx, balance_card.top + 20), fontsize=24, color=BLACK)
    screen.draw.text(balance_amount, center=balance_card.center, fontsize=32, 
                   color=SUCCESS if budget['balance'] >= 0 else DANGER)
    
    # Sumarul veniturilor si cheltuielilor
    income_total = get_total_income()
    expense_total = get_total_expenses()
    
    income_card = Rect((WIDTH//4 - 100, 230), (200, 80))
    screen.draw.filled_rect(income_card, WHITE)
    screen.draw.rect(income_card, SUCCESS)
    screen.draw.text("Total Venituri:", midtop=(income_card.centerx, income_card.top + 10), fontsize=20, color=BLACK)
    screen.draw.text(f"{income_total} Lei", center=income_card.center, fontsize=24, color=SUCCESS)
    
    expense_card = Rect((WIDTH*3//4 - 100, 230), (200, 80))
    screen.draw.filled_rect(expense_card, WHITE)
    screen.draw.rect(expense_card, DANGER)
    screen.draw.text("Total Cheltuieli:", midtop=(expense_card.centerx, expense_card.top + 10), fontsize=20, color=BLACK)
    screen.draw.text(f"{expense_total} Lei", center=expense_card.center, fontsize=24, color=DANGER)
    
    # Ultimele tranzactii
    transactions_title = "Ultimele Tranzactii:"
    screen.draw.text(transactions_title, midtop=(WIDTH//2, 340), fontsize=24, color=BLACK)
    
    # Afiseaza ultimele 5 tranzactii
    recent_transactions = budget["transactions"][-5:] if budget["transactions"] else []
    
    if recent_transactions:
        y_pos = 380
        for transaction in reversed(recent_transactions):
            tx_rect = Rect((WIDTH//2 - 200, y_pos), (400, 40))
            screen.draw.filled_rect(tx_rect, WHITE)
            
            color = SUCCESS if transaction["is_income"] else DANGER
            prefix = "+" if transaction["is_income"] else "-"
            
            screen.draw.text(transaction["description"], midleft=(tx_rect.left + 10, tx_rect.centery), fontsize=18, color=BLACK)
            screen.draw.text(f"{prefix}{transaction['amount']} Lei", midright=(tx_rect.right - 10, tx_rect.centery), fontsize=18, color=color)
            
            y_pos += 45
    else:
        empty_text = "Nu exista tranzactii. Adauga venituri sau cheltuieli."
        screen.draw.text(empty_text, center=(WIDTH//2, 410), fontsize=18, color=GRAY)
    
    # Butoane pentru adaugare
    screen.draw.filled_rect(add_income_button, SUCCESS)
    screen.draw.text("+ Adauga Venit", center=add_income_button.center, fontsize=18, color=WHITE)
    
    screen.draw.filled_rect(add_expense_button, DANGER)
    screen.draw.text("+ Adauga Cheltuiala", center=add_expense_button.center, fontsize=18, color=WHITE)

def draw_add_screen():
    # Titlu
    title = "Adauga Venit" if is_income else "Adauga Cheltuiala"
    title_color = SUCCESS if is_income else DANGER
    
    screen.draw.text(title, midtop=(WIDTH//2, 30), fontsize=32, color=title_color)
    
    # Buton inapoi
    screen.draw.filled_rect(back_button, PRIMARY)
    screen.draw.text("Inapoi", center=back_button.center, fontsize=18, color=WHITE)
    
    # Formular
    # Camp suma
    screen.draw.text("Suma (Lei):", midtop=(WIDTH//2, 130), fontsize=20, color=BLACK)
    screen.draw.filled_rect(amount_input, WHITE)
    screen.draw.rect(amount_input, PRIMARY if is_amount_active else BLACK)
    screen.draw.text(input_amount, midleft=(amount_input.left + 10, amount_input.centery), fontsize=20, color=BLACK)
    
    # Camp descriere
    screen.draw.text("Descriere:", midtop=(WIDTH//2, 210), fontsize=20, color=BLACK)
    screen.draw.filled_rect(description_input, WHITE)
    screen.draw.rect(description_input, PRIMARY if is_description_active else BLACK)
    screen.draw.text(input_description, midleft=(description_input.left + 10, description_input.centery), fontsize=20, color=BLACK)
    
    # Buton salvare
    button_color = SUCCESS if is_income else DANGER
    screen.draw.filled_rect(save_button, button_color)
    screen.draw.text("Salveaza", center=save_button.center, fontsize=20, color=WHITE)

def on_mouse_down(pos):
    global current_screen, is_income, is_amount_active, is_description_active, input_amount, input_description
    
    if current_screen == "main":
        # Verifica click pe butoanele de adaugare
        if add_income_button.collidepoint(pos):
            current_screen = "add"
            is_income = True
            is_amount_active = False
            is_description_active = False
            input_amount = ""
            input_description = ""
        elif add_expense_button.collidepoint(pos):
            current_screen = "add"
            is_income = False
            is_amount_active = False
            is_description_active = False
            input_amount = ""
            input_description = ""
    
    elif current_screen == "add":
        # Verifica click pe butonul inapoi
        if back_button.collidepoint(pos):
            current_screen = "main"
        
        # Verifica click pe campurile de input
        elif amount_input.collidepoint(pos):
            is_amount_active = True
            is_description_active = False
        
        elif description_input.collidepoint(pos):
            is_amount_active = False
            is_description_active = True
        
        # Verifica click pe butonul salvare
        elif save_button.collidepoint(pos):
            try:
                # Validare suma
                if not input_amount:
                    show_message("Introduceti o suma!")
                    return
                
                amount = float(input_amount)
                if amount <= 0:
                    show_message("Suma trebuie sa fie pozitiva!")
                    return
                
                # Adauga tranzactia
                add_transaction(amount, input_description if input_description else "Fara descriere", is_income)
                
                # Resetare si revenire la ecranul principal
                input_amount = ""
                input_description = ""
                current_screen = "main"
                
            except ValueError:
                show_message("Suma invalida!")

def on_key_down(key, mod, unicode):
    global input_amount, input_description
    
    if current_screen == "add":
        if is_amount_active:
            if key == keys.BACKSPACE:
                input_amount = input_amount[:-1]
            elif unicode.isdigit() or unicode == '.':
                # Permite doar cifre si un singur punct
                if unicode == '.' and '.' in input_amount:
                    return
                if len(input_amount) < 10:  # Limitare lungime
                    input_amount += unicode
        
        elif is_description_active:
            if key == keys.BACKSPACE:
                input_description = input_description[:-1]
            elif key != keys.RETURN:  # Permite orice caracter in afara de ENTER
                if len(input_description) < 30:  # Limitare lungime
                    input_description += unicode

def update(dt):
    global message_timer
    
    if message_timer > 0:
        message_timer -= dt

load_budget()

pgzrun.go()