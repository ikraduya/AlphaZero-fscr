import math
import random
import logging
from typing import List, Optional, Final
from copy import deepcopy

from tictactoe import TicTacToe

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

random.seed(42)

ucb1_C: Final[float] = math.sqrt(2)

class TreeNode:
    def __init__(self, game: Optional[TicTacToe] = None, parent: Optional[TicTacToe] = None, move_idx: Optional[int] = None):
        self.children: List[TreeNode] = []
        self.parent: Optional[TreeNode] = parent

        self.n_visit: int = 0
        self.value: float = 0

        self.game = TicTacToe() if not game else game
        self.move_idx = move_idx

        self.move_idx_to_children_map: dict[int, int] = {}

    def is_leaf(self) -> bool:
        return len(self.children) == 0
    
    def __str__(self):
        return f"n_visit: {self.n_visit}, value: {self.value}, game:\n{self.game}\n"

def calculate_ucb1(state: TreeNode) -> float:
    if state.n_visit == 0:
        return math.inf
    else:
        parent_n = state.parent.n_visit if state.parent else 0
        return (state.value / state.n_visit) + ucb1_C * math.sqrt(math.log(parent_n) / state.n_visit)

def find_winning_and_blocking_move(game: TicTacToe, turn: str) -> tuple[Optional[int], Optional[int]]:
    winning_move = None
    blocking_move = None

    other_turn = 'X' if turn == 'O' else 'O'
    
    valid_moves = game.valid_moves()
    for vm in valid_moves:
        game.make_move(vm)
        is_over, value = game.is_over_and_get_score_sided(turn)
        if is_over and value == 1:
            winning_move = vm
        game.undo_move()

        game.turn = other_turn
        game.make_move(vm)
        is_over, value = game.is_over_and_get_score_sided(other_turn)
        if is_over and value == 1:
            blocking_move = vm
        game.undo_move()
        game.turn = turn
    
    return winning_move, blocking_move

def rollout(state: TreeNode, player_side: str) -> float:
    simulated_game = deepcopy(state.game)
    while True:
        is_over, value = simulated_game.is_over_and_get_score_sided(player_side)
        if is_over:
            return value
        
        winning_move, blocking_move = find_winning_and_blocking_move(simulated_game, simulated_game.turn)
        if winning_move:
            simulated_game.make_move(winning_move)
        elif blocking_move:
            simulated_game.make_move(blocking_move)
        else:
            simulated_game.make_move(random.choice(simulated_game.valid_moves()))

def backpropagate(state: TreeNode, value: float) -> TreeNode:
    while True:
        state.value += value
        state.n_visit += 1
        if state.parent:
            state = state.parent
        else:
            return state


def build_mcts_tree(root: TreeNode, bot_side: str, max_iteration: int):
    current: TreeNode = root
    # initial leaf expansion
    valid_moves = current.game.valid_moves()
    for vm in valid_moves:
        game_copy = deepcopy(current.game)
        game_copy.make_move(vm)
        current.children.append(TreeNode(game_copy, parent=current, move_idx=vm))

    iteration = 0
    while iteration < max_iteration:
        if current.is_leaf():
            if current.n_visit == 0:
                logger.debug("Performing leaf rollout")
                value = rollout(current, bot_side)
                current = backpropagate(current, value)
                iteration += 1
                logger.debug("Backpropagation completed")

            else:
                is_over, value = current.game.is_over_and_get_score_sided(bot_side)
                if is_over: # terminal node
                    logger.debug("Cannot do leaf expansion (terminal node)")
                    current = backpropagate(current, value)
                    iteration += 1
                else:
                    logger.debug("Performing leaf expansion")
                    valid_moves = current.game.valid_moves()
                    if len(valid_moves) == 0:
                        logger.warning("No valid moves available for current node")
                        break
                    for vm in valid_moves:
                        game_copy = deepcopy(current.game)
                        game_copy.make_move(vm)
                        current.children.append(TreeNode(game_copy, parent=current, move_idx=vm))
                    current.move_idx_to_children_map = { move_idx:idx for idx, move_idx in enumerate(valid_moves) }
        else:
            logger.debug("Performing selection")
            ucb_values = [calculate_ucb1(c) for c in current.children]
            logger.debug(f"UCB values: {ucb_values}")
            current = max(current.children, key=lambda c: calculate_ucb1(c))
            logger.debug(f"Selected node with move_idx: {current.move_idx}")

def get_best_mcts_move(node: TreeNode, bot_side: str) -> TreeNode:
    """
    Select the best move considering both MCTS statistics and immediate threats.
    Priority: 1) Winning move, 2) Blocking move, 3) MCTS best move
    """
    if not node.children:
        raise RuntimeError("No children available for move selection")
    
    # Check for immediate winning or blocking moves
    winning_move, blocking_move = find_winning_and_blocking_move(node.game, node.game.turn)
    
    # # If there's a winning move, prioritize it
    if winning_move is not None:
        for child in node.children:
            if child.move_idx == winning_move:
                logger.info(f"Bot selects winning move: {winning_move}")
                return child
    
    # # If there's a blocking move, prioritize it
    if blocking_move is not None:
        for child in node.children:
            if child.move_idx == blocking_move:
                logger.info(f"Bot selects blocking move: {blocking_move}")
                return child

    # Otherwise, use MCTS statistics (most visited node)
    best_child = max(node.children, key=lambda c: c.n_visit)
    logger.info(f"Bot selects MCTS best move: {best_child.move_idx}")
    return best_child

max_iteration = 1000
bot_side: str = random.choice(['X', 'O'])
root = TreeNode()
build_mcts_tree(root, bot_side=bot_side, max_iteration=max_iteration)

# start game
if __name__ == "__main__":
    node = root

    # user_char = random.choice(['X', 'O'])
    user_char = 'O' if bot_side == 'X' else 'X'
    print(f"User will move as '{user_char}', {'first' if user_char == node.game.turn else 'second'} player\n")

    while not node.game.is_over_and_get_score()[0]:
        print(f"Current turn: {node.game.turn}")
        print("Current board:")
        print(f"{node.game}\n")

        if user_char == node.game.turn:
            while True:
                move = int(input("Player move idx: "))
                if move in node.game.valid_moves():
                    break
                else:
                    logger.warning("The move is invalid!")

            if move in node.move_idx_to_children_map:
                node = node.children[node.move_idx_to_children_map[move]]
                
                # # promote node to root
                node.parent = None

                # create new children node and build mcts tree
                # game_copy = deepcopy(node.game)
                # # game_copy.make_move(move)
                # new_root = TreeNode(game_copy, move_idx=move)
                # node = new_root
                
                build_mcts_tree(node, bot_side=bot_side, max_iteration=max_iteration)
            else:
                # create new children node and build mcts tree
                game_copy = deepcopy(node.game)
                game_copy.make_move(move)
                new_root = TreeNode(game_copy, move_idx=move)
                node = new_root
                build_mcts_tree(node, bot_side=bot_side, max_iteration=max_iteration)
        else:
            logger.debug(f"Choice statistics: {[(c.n_visit, c.move_idx, c.value) for c in node.children]}")
            node = get_best_mcts_move(node, bot_side)

    print("Final board:")
    print(f"{node.game}")

    print("Game is over")
    if node.game.is_winner('X'):
        print("X win")
    elif node.game.is_winner('O'):
        print("O win")
    else:
        print("The result is draw")
