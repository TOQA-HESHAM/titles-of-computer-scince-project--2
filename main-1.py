import tkinter as tk
from tkinter import messagebox, PhotoImage
import pygame
import random
import threading

bg_color = "#ffcccb"  
player1_name = ""
player2_name = "Computer"
player1_score = 0
player2_score = 0
player_symbol = "X"
computer_symbol = "O"
vs_computer = True
current_turn = "X"
timer_seconds = 10
timer_label = None
timer_running = False

board = [[" " for _ in range(3)] for _ in range(3)]
buttons = {}
turn_indicator = None

def play_sound(filename):
    try:
        pygame.mixer.init()
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
    except:
        pass

def check_winner(b, player):
    for row in b:
        if all(cell == player for cell in row):
            return True, [(board.index(row), i) for i in range(3)]
    for col in range(3):
        if all(b[row][col] == player for row in range(3)):
            return True, [(i, col) for i in range(3)]
    if all(b[i][i] == player for i in range(3)):
        return True, [(i, i) for i in range(3)]
    if all(b[i][2 - i] == player for i in range(3)):
        return True, [(i, 2 - i) for i in range(3)]
    return False, []

def is_draw(b):
    return all(cell in ["X", "O"] for row in b for cell in row)

def disable_all_buttons():
    for i in range(3):
        for j in range(3):
            buttons[i, j]["state"] = "disabled"

def highlight_winning_buttons(positions):
    for r, c in positions:
        buttons[r, c]["bg"] = "lightgreen"

def update_turn_label():
    turn = player1_name if current_turn == player_symbol else player2_name
    turn_indicator.config(text=f"🎯 Turn: {turn}", fg="blue" if current_turn == player_symbol else "green")

def computer_move():
    for r in range(3):
        for c in range(3):
            if board[r][c] == " ":
                board[r][c] = computer_symbol
                win, _ = check_winner(board, computer_symbol)
                if win:
                    make_move(r, c)
                    return
                board[r][c] = " "
    for r in range(3):
        for c in range(3):
            if board[r][c] == " ":
                board[r][c] = player_symbol
                win, _ = check_winner(board, player_symbol)
                if win:
                    make_move(r, c)
                    return
                board[r][c] = " "
    if board[1][1] == " ":
        make_move(1, 1)
        return
    for r, c in [(0, 0), (0, 2), (2, 0), (2, 2)]:
        if board[r][c] == " ":
            make_move(r, c)
            return
    for r in range(3):
        for c in range(3):
            if board[r][c] == " ":
                make_move(r, c)
                return

def start_timer():
    global timer_running
    timer_running = True
    countdown(timer_seconds)

def countdown(t):
    global timer_running
    if not timer_running:
        return
    timer_label.config(text=f"⏱ Time left: {t}s")
    if t > 0:
        timer_label.after(1000, countdown, t - 1)
    else:
        timer_label.config(text="⏱ Time's up!")
        messagebox.showinfo("Time", "⏰ You took too long!\nTurn passed.")
        switch_turn()

def stop_timer():
    global timer_running
    timer_running = False

def switch_turn():
    global current_turn
    current_turn = "O" if current_turn == "X" else "X"
    update_turn_label()
    if vs_computer and current_turn == computer_symbol:
        computer_move()
    else:
        start_timer()

def make_move(r, c):
    global current_turn, player1_score, player2_score
    if board[r][c] != " ":
        return
    stop_timer()
    board[r][c] = current_turn
    buttons[r, c]["text"] = current_turn
    buttons[r, c]["state"] = "disabled"
    play_sound("click.mp3")

    won, positions = check_winner(board, current_turn)
    if won:
        winner_name = player1_name if current_turn == player_symbol else player2_name
        if current_turn == player_symbol:
            player1_score += 1
        else:
            player2_score += 1
        highlight_winning_buttons(positions)
        play_sound("win.mp3")
        messagebox.showinfo(
            "🎉 Game Over",
            f"🎉 {winner_name} wins!\n\n"
            f"🏅 Score:\n{player1_name}: {player1_score}\n{player2_name}: {player2_score}"
        )
        disable_all_buttons()
        return
    elif is_draw(board):
        play_sound("draw.mp3")
        messagebox.showinfo(
            "😐 Game Over",
            f"😐 It's a draw!\n\n"
            f"🏅 Score:\n{player1_name}: {player1_score}\n{player2_name}: {player2_score}"
        )
        disable_all_buttons()
        return

    switch_turn()

def reset_game():
    global board, current_turn
    board = [[" " for _ in range(3)] for _ in range(3)]
    current_turn = "X"
    for i in range(3):
        for j in range(3):
            buttons[i, j]["text"] = " "
            buttons[i, j]["state"] = "normal"
            buttons[i, j]["bg"] = "white"
    update_turn_label()
    if vs_computer and computer_symbol == "X":
        computer_move()
    else:
        start_timer()

def create_game_window():
    global turn_indicator, timer_label
    game = tk.Tk()
    game.title("Tic-Tac-Toe Pro")
    game.configure(bg=bg_color)

    try:
        img = PhotoImage(file="logo.png")
        tk.Label(game, image=img, bg=bg_color).pack()
        game.logo_image = img
    except:
        pass

    tk.Label(game, text=f"{player1_name} vs {player2_name}", font=("Arial", 18, "bold"), bg=bg_color, fg="purple").pack(pady=5)

    turn_indicator = tk.Label(game, text="", font=("Arial", 14, "bold"), bg=bg_color)
    turn_indicator.pack()
    update_turn_label()

    timer_label = tk.Label(game, text="", font=("Arial", 12), bg=bg_color)
    timer_label.pack()

    frame = tk.Frame(game, bg=bg_color)
    frame.pack(pady=10)
    for i in range(3):
        for j in range(3):
            btn = tk.Button(frame, text=" ", font=("Arial", 24), width=5, height=2, bg="white",
                            command=lambda r=i, c=j: make_move(r, c))
            btn.grid(row=i, column=j)
            buttons[i, j] = btn

    tk.Button(game, text="Restart", font=("Arial", 12), bg="lightgreen", command=reset_game).pack(pady=10)

    if vs_computer and computer_symbol == "X":
        computer_move()
    else:
        start_timer()

    game.mainloop()

def start():
    global player1_name, player2_name, player_symbol, computer_symbol, vs_computer
    player1_name = name1.get() or "Player 1"
    player2_name = "Computer" if mode.get() == "computer" else (name2.get() or "Player 2")
    player_symbol = symbol.get()
    computer_symbol = "O" if player_symbol == "X" else "X"
    vs_computer = mode.get() == "computer"
    setup.destroy()
    create_game_window()

setup = tk.Tk()
setup.title("Tic-Tac-Toe Setup")
setup.configure(bg=bg_color)

tk.Label(setup, text="Tic-Tac-Toe", font=("Arial", 20, "bold"), bg=bg_color, fg="blue").pack(pady=10)

tk.Label(setup, text="Enter Player 1 Name:", font=("Arial", 12), bg=bg_color).pack()
name1 = tk.Entry(setup)
name1.pack(pady=3)

tk.Label(setup, text="Enter Player 2 Name (leave blank for computer):", font=("Arial", 12), bg=bg_color).pack()
name2 = tk.Entry(setup)
name2.pack(pady=3)

symbol = tk.StringVar(value="X")
tk.Label(setup, text="Choose your symbol:", font=("Arial", 12, "bold"), bg=bg_color).pack(pady=(10,0))
tk.Radiobutton(setup, text="X", variable=symbol, value="X", bg=bg_color).pack()
tk.Radiobutton(setup, text="O", variable=symbol, value="O", bg=bg_color).pack()

mode = tk.StringVar(value="computer")
tk.Label(setup, text="Choose Mode:", font=("Arial", 12, "bold"), bg=bg_color).pack(pady=(10,0))
tk.Radiobutton(setup, text="Vs Computer", variable=mode, value="computer", bg=bg_color, command=lambda: name2.config(state="disabled")).pack()
tk.Radiobutton(setup, text="2 Players", variable=mode, value="player", bg=bg_color, command=lambda: name2.config(state="normal")).pack()

tk.Button(setup, text="Start Game", font=("Arial", 14), bg="#ffa07a", command=start).pack(pady=15)

setup.mainloop()
