import random
from typing import Tuple, Optional

class TicTacToe:
    def __init__(self):
        self.board = [' '] * 9
        self.turn = 'X' # or O
        self.move_history = []

    def __str__(self):
        ret = f"""-------
|{self.board[0]}|{self.board[1]}|{self.board[2]}|
-------
|{self.board[3]}|{self.board[4]}|{self.board[5]}|
-------
|{self.board[6]}|{self.board[7]}|{self.board[8]}|
-------"""
        return ret

    def __repr__(self):
        return repr(self.board)
    
    def _next_turn(self):
        self.turn = 'X' if self.turn == 'O' else 'O'

    def make_move(self, idx: int):
        if idx >= 9 or idx < 0:
            raise RuntimeError("idx must be between 0 and 8")
        self.board[idx] = self.turn
        self.move_history.append(idx)
        self._next_turn()

    def undo_move(self):
        if len(self.move_history) == 0:
            raise RuntimeError("no previous move found")
        last_move_idx = self.move_history.pop()
        self.board[last_move_idx] = ' '
        self._next_turn()

    def valid_moves(self):
        moves = [idx for idx, state in enumerate(self.board) if state == ' ']
        return moves

    def is_winner(self, turn: str) -> bool:
        is_win = (all(self.board[x] == turn for x in range(3))
        or all(self.board[x] == turn for x in range(3, 6))
        or all(self.board[x] == turn for x in range(6, 9))
        or all(self.board[x] == turn for x in range(0, 7, 3))
        or all(self.board[x] == turn for x in range(1, 8, 3))
        or all(self.board[x] == turn for x in range(2, 9, 3))
        or all(self.board[x] == turn for x in range(0, 9, 4))
        or all(self.board[x] == turn for x in range(2, 7, 2)))
        return is_win

    def is_over_and_get_score(self) -> Tuple[bool, Optional[int]]:
        # the score is flipped
        if self.is_winner(self.turn):
            return True, -1
        elif self.is_winner('X' if self.turn == 'O' else 'O'):
            return True, 1
        elif all(x != ' ' for x in self.board):
            return True, 0
        else:
            return False, 0
        
    def is_over_and_get_score_sided(self, player_side: str):
        if self.is_winner(player_side):
            return True, 1
        elif self.is_winner('X' if player_side == 'O' else 'O'):
            return True, -1
        elif all(x != ' ' for x in self.board):
            return True, 0
        else:
            return False, 0

    def game_value(self) -> int:
        is_over, score = self.is_over_and_get_score()
        if is_over:
            return -score

        state_values = []
        for move in self.valid_moves():
            self.make_move(move)
            current_value = -self.game_value()
            state_values.append(current_value)
            self.undo_move()
            if current_value == 1:  # early stopping
                break

        return max(state_values)

    def best_move(self) -> int:
        action_dict = {}
        for move in self.valid_moves():
            self.make_move(move)
            action_dict[move] = self.game_value()
            self.undo_move()
            if action_dict[move] == -1:  # early stopping
                break

        return min(action_dict, key=action_dict.get)

if __name__ == "__main__":
    game = TicTacToe()

    # user_char = random.choice(['X', 'O'])
    user_char = 'X'
    print(f"User will move as '{user_char}', {'first' if user_char == game.turn else 'second'} player")
    print()

    while not game.is_over_and_get_score()[0]:
        print(f"Current turn: {game.turn}")
        print("Current board:")
        print(game)
        print()

        if user_char == game.turn:
            move = input("Player move idx: ")
            game.make_move(int(move))
        else:
            best_move = game.best_move()
            game.make_move(best_move)

    print("Final board:")
    print(game)

    print("Game is over")
    if game.is_winner('X'):
        print("X win")
    elif game.is_winner('O'):
        print("O win")
    else:
        print("The result is draw")
