import streamlit as st
import math
import random
BOARD_SIZE = 8
def create_initial_board():
    board = [[0]*BOARD_SIZE for _ in range(BOARD_SIZE)]
    for r in range(3):
        for c in range(BOARD_SIZE):
            if (r + c) % 2 == 1:
                board[r][c] = -1
    for r in range(5, BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if (r + c) % 2 == 1:
                board[r][c] = 1
    return board
MOVE_DIRECTIONS = {
    1: [(-1,-1), (-1,1)],
    -1: [(1,-1), (1,1)],
    2: [(-1,-1), (-1,1), (1,-1), (1,1)],
    -2: [(-1,-1), (-1,1), (1,-1), (1,1)]
}
def is_inside_board(r, c):
    return 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE
def execute_move(board, move):
    new_board = [row[:] for row in board]
    (r1, c1), (r2, c2) = move
    piece = new_board[r1][c1]
    new_board[r1][c1] = 0
    new_board[r2][c2] = piece
    if abs(r2 - r1) == 2:
        new_board[(r1+r2)//2][(c1+c2)//2] = 0
    if piece == 1 and r2 == 0:
        new_board[r2][c2] = 2
    if piece == -1 and r2 == BOARD_SIZE-1:
        new_board[r2][c2] = -2
    return new_board
def find_captures_from(board, r, c):
    piece = board[r][c]
    sequences = []
    def dfs(b, cr, cc, path):
        found_jump = False
        for dr, dc in MOVE_DIRECTIONS[piece]:
            nr, nc = cr + dr, cc + dc
            jr, jc = cr + 2*dr, cc + 2*dc

            if is_inside_board(jr, jc) and b[nr][nc]*piece < 0 and b[jr][jc] == 0:
                found_jump = True
                next_board = execute_move(b, ((cr, cc), (jr, jc)))
                dfs(next_board, jr, jc, path + [((cr, cc), (jr, jc))])

        if not found_jump and path:
            sequences.append(path)

    dfs(board, r, c, [])
    return sequences
def get_all_legal_moves(board, player):
    captures, normal = [], []

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            piece = board[r][c]
            if piece == 0 or piece * player <= 0:
                continue

            jumps = find_captures_from(board, r, c)
            if jumps:
                captures.extend(jumps)
            else:
                for dr, dc in MOVE_DIRECTIONS[piece]:
                    nr, nc = r + dr, c + dc
                    if is_inside_board(nr, nc) and board[nr][nc] == 0:
                        normal.append([((r, c), (nr, nc))])

    return captures if captures else normal
def evaluate_board(board):
    score = 0
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            piece = board[r][c]
            if piece == 1:
                score += 1 + (7-r)*0.1
            elif piece == 2:
                score += 3
            elif piece == -1:
                score -= 1 + r*0.1
            elif piece == -2:
                score -= 3
    return score
def minimax(board, depth, alpha, beta, maximizing):
    if depth == 0:
        return evaluate_board(board)
    player = 1 if maximizing else -1
    moves = get_all_legal_moves(board, player)
    if not moves:
        return evaluate_board(board)
    if maximizing:
        best = -math.inf
        for seq in moves:
            temp = board
            for mv in seq:
                temp = execute_move(temp, mv)
            best = max(best, minimax(temp, depth-1, alpha, beta, False))
            alpha = max(alpha, best)
            if alpha >= beta:
                break
        return best
    else:
        best = math.inf
        for seq in moves:
            temp = board
            for mv in seq:
                temp = execute_move(temp, mv)
            best = min(best, minimax(temp, depth-1, alpha, beta, True))
            beta = min(beta, best)
            if alpha >= beta:
                break
        return best
st.set_page_config(page_title="Checkers AI", layout="centered")
st.title("♟️ Checkers — Minimax AI")
if "board" not in st.session_state:
    st.session_state.board = create_initial_board()
    st.session_state.selected_square = None
board = st.session_state.board
selected = st.session_state.selected_square
def piece_symbol(x):
    return (
        "🔴" if x == 1 else
        "👑" if x == 2 else
        "⚫" if x == -1 else
        "♚" if x == -2 else
        "⬜"
    )
st.subheader("Your Turn (Red)")
for r in range(BOARD_SIZE):
    cols = st.columns(BOARD_SIZE)
    for c in range(BOARD_SIZE):
        label = piece_symbol(board[r][c])
        if selected == (r, c):
            label = "🟡"
        if cols[c].button(label, key=f"{r}-{c}"):
            if selected is None:
                if board[r][c] > 0:
                    st.session_state.selected_square = (r, c)
            else:
                start = selected
                end = (r, c)
                legal_moves = get_all_legal_moves(board, 1)
                move_done = False
                for seq in legal_moves:
                    if seq[0] == (start, end):
                        for mv in seq:
                            board = execute_move(board, mv)
                        move_done = True
                        break
                st.session_state.selected_square = None
                if move_done:
                    ai_moves = get_all_legal_moves(board, -1)
                    if ai_moves:
                        best_score = math.inf
                        best_seqs = []
                        for seq in ai_moves:
                            temp = board
                            for mv in seq:
                                temp = execute_move(temp, mv)
                            val = minimax(temp, 4, -math.inf, math.inf, True)
                            if val < best_score:
                                best_score = val
                                best_seqs = [seq]
                            elif val == best_score:
                                best_seqs.append(seq)
                        chosen = random.choice(best_seqs)
                        for mv in chosen:
                            board = execute_move(board, mv)
                    st.session_state.board = board
                    st.rerun()
if st.button("Restart Game"):
    st.session_state.board = create_initial_board()
    st.session_state.selected_square = None
    st.rerun()