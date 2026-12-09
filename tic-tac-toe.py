import random

board_1 = ['1', '2', '3', '4', '5', '6', '7', '8', '9']

WIN_COMBOS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns
    (0, 4, 8), (2, 4, 6)              # Diagonals
]

def print_board(b):
    print(f"{b[0]} | {b[1]} | {b[2]}")
    print("--+---+--")
    print(f"{b[3]} | {b[4]} | {b[5]}")
    print("--+---+--")
    print(f"{b[6]} | {b[7]} | {b[8]}")

def check_win(b, mark):
    """Returns True if the given mark has 3-in-a-row."""
    return any(b[x] == b[y] == b[z] == mark for x, y, z in WIN_COMBOS)

def count_threats(b, mark, available_spots):
    """Counts how many immediate winning moves 'mark' has on their next turn."""
    threats = 0
    for spot in available_spots:
        idx = int(spot) - 1
        b[idx] = mark
        if check_win(b, mark):
            threats += 1
        b[idx] = spot  # Undo move
    return threats

def can_force_win(b, current_turn, comp_mark, human_mark, depth):
    """Recursive lookahead: verifies if computer can force a guaranteed win within depth plies."""
    if check_win(b, comp_mark):
        return True
    if check_win(b, human_mark):
        return False
    if depth == 0:
        return False

    avail = [s for s in b if s not in ('X', 'O')]
    if not avail:
        return False

    if current_turn == comp_mark:
        # Computer's turn: does at least ONE move guarantee a win?
        for spot in avail:
            idx = int(spot) - 1
            b[idx] = comp_mark
            if can_force_win(b, human_mark, comp_mark, human_mark, depth - 1):
                b[idx] = spot
                return True
            b[idx] = spot
        return False
    else:
        # Human's turn: does the computer win against ALL possible human defenses?
        for spot in avail:
            idx = int(spot) - 1
            b[idx] = human_mark
            if not can_force_win(b, comp_mark, comp_mark, human_mark, depth - 1):
                b[idx] = spot
                return False
            b[idx] = spot
        return True

# --- GAME SETUP ---
while True:
    human_mark = input("Choose X or O to start playing the game tic-tac-toe:\n").upper()
    if human_mark in ('X', 'O'):
        break
    print("Please type only X or O")

computer_mark = 'O' if human_mark == 'X' else 'X'
print_board(board_1)

# --- GAME LOOP ---
i = 0
while i < 9:
    common = [s for s in board_1 if s not in ('X', 'O')]
    corners = ['1', '3', '7', '9']
    available_corners = [c for c in corners if c in common]
    edges = ['2', '4', '6', '8']
    available_edges = [e for e in edges if e in common]

    player_mark = 'X' if i % 2 == 0 else 'O'

    if player_mark == human_mark:
        n = input(f"Choose a number from {common} to place your {player_mark} onto that square:\n")
        if not n.isdigit() or int(n) < 1 or int(n) > 9:
            print("Please enter a valid number (1-9).")
            continue
        if n not in common:
            print(f"That square {n} is already taken. Please choose another square.")
            continue
    else:
        move_found = False

        # 1. CAN THE COMPUTER WIN ON THIS TURN?
        for spot in common:
            idx = int(spot) - 1
            board_1[idx] = computer_mark
            if check_win(board_1, computer_mark):
                n = spot
                move_found = True
                board_1[idx] = spot
                break
            board_1[idx] = spot

        # 2. DOES THE COMPUTER NEED TO BLOCK THE HUMAN?
        if not move_found:
            for spot in common:
                idx = int(spot) - 1
                board_1[idx] = human_mark
                if check_win(board_1, human_mark):
                    n = spot
                    move_found = True
                    board_1[idx] = spot
                    break
                board_1[idx] = spot

        # 3. CAN THE COMPUTER GENERATE A FORK (2+ WINNING PATHS)?
        if not move_found and i >= 4:
            for spot in common:
                idx = int(spot) - 1
                board_1[idx] = computer_mark
                rem_common = [s for s in common if s != spot]
                if count_threats(board_1, computer_mark, rem_common) >= 2:
                    n = spot
                    move_found = True
                    board_1[idx] = spot
                    break
                board_1[idx] = spot

        # 4. CAN THE COMPUTER STOP A HUMAN FORK (TURN 3 DEFENSE)?
        if not move_found and i == 3 and human_mark == 'X':
            for spot in common:
                idx = int(spot) - 1
                board_1[idx] = computer_mark
                rem_common = [s for s in common if s != spot]

                # Check if this move forces the human to block
                for spot_2 in rem_common:
                    idx_2 = int(spot_2) - 1
                    board_1[idx_2] = computer_mark
                    if check_win(board_1, computer_mark):
                        # Human is forced to block at spot_2
                        board_1[idx_2] = human_mark
                        rem_after_block = [s for s in rem_common if s != spot_2]
                        
                        # Defused if human's block doesn't create 2 winning lines
                        if count_threats(board_1, human_mark, rem_after_block) < 2:
                            n = spot
                            move_found = True
                            board_1[idx_2] = spot_2
                            break
                        board_1[idx_2] = spot_2
                    else:
                        board_1[idx_2] = spot_2

                board_1[idx] = spot
                if move_found:
                    break

        # 5. CAN THE COMPUTER FORCE A WIN IN 3 MOVES (OPENING DEPTH SEARCH)?
        if not move_found and i <= 3:
            for spot in common:
                idx = int(spot) - 1
                board_1[idx] = computer_mark
                if can_force_win(board_1, human_mark, computer_mark, human_mark, depth=4):
                    n = spot
                    move_found = True
                    board_1[idx] = spot
                    break
                board_1[idx] = spot

        # 6. STRATEGIC FALLBACK (CORNER OPENING FOR X, CENTER FOR O)
        if not move_found:
            if '5' in common and (i > 2 or computer_mark == 'O'):
                n = '5'
            elif available_corners:
                n = random.choice(available_corners)
            else:
                n = random.choice(available_edges) if available_edges else random.choice(common)

    # Place mark and advance
    board_1[int(n) - 1] = player_mark
    print_board(board_1)
    i += 1

    # Winner check
    if check_win(board_1, 'X'):
        print("You have won the match with X, Congratulations!" if human_mark == 'X' else "The computer has won with X!")
        break
    elif check_win(board_1, 'O'):
        print("You have won the match with O, Congratulations!" if human_mark == 'O' else "The computer has won with O!")
        break

# Draw check
common = [s for s in board_1 if s not in ('X', 'O')]
if not common and not check_win(board_1, 'X') and not check_win(board_1, 'O'):
    print("Ran out of boxes so its a Draw")