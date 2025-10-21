"""
Advanced AI for Fortress Siege
Implements Minimax with Alpha-Beta Pruning and Fuzzy Logic
"""

import math
import copy
from typing import List, Tuple, Dict, Optional
from enum import Enum
import random

class FuzzyValue(Enum):
    # Siege Pressure Assessment
    LIGHT_PRESSURE = "light"
    MODERATE_PRESSURE = "moderate"
    HEAVY_PRESSURE = "heavy"
    OVERWHELMING_PRESSURE = "overwhelming"
    
    # Defensive Strength
    WEAK_DEFENSE = "weak"
    ADEQUATE_DEFENSE = "adequate"
    STRONG_DEFENSE = "strong"
    IMPENETRABLE_DEFENSE = "impenetrable"
    
    # Breakthrough Probability
    UNLIKELY_BREAKTHROUGH = "unlikely"
    POSSIBLE_BREAKTHROUGH = "possible"
    PROBABLE_BREAKTHROUGH = "probable"
    IMMINENT_BREAKTHROUGH = "imminent"
    
    # Time Urgency
    RELAXED_TIME = "relaxed"
    MODERATE_TIME = "moderate"
    URGENT_TIME = "urgent"
    CRITICAL_TIME = "critical"

class FuzzyLogic:
    """Fuzzy Logic system for game state evaluation"""
    
    @staticmethod
    def membership_function(value: float, a: float, b: float, c: float, d: float) -> float:
        """Trapezoidal membership function"""
        if value <= a or value >= d:
            return 0.0
        elif a < value <= b:
            return (value - a) / (b - a)
        elif b < value <= c:
            return 1.0
        else:  # c < value < d
            return (d - value) / (d - c)
    
    @staticmethod
    def triangular_membership(value: float, a: float, b: float, c: float) -> float:
        """Triangular membership function"""
        if value <= a or value >= c:
            return 0.0
        elif a < value <= b:
            return (value - a) / (b - a)
        else:  # b < value < c
            return (c - value) / (c - b)
    
    def evaluate_siege_pressure(self, game_state, castle_pos: Tuple[int, int]) -> Dict[FuzzyValue, float]:
        """Evaluate siege pressure around the castle"""
        siege_pieces = [p for p in game_state.pieces if p.type.value == "siege"]
        if not siege_pieces:
            return {FuzzyValue.LIGHT_PRESSURE: 1.0}
        
        # Calculate average distance to castle
        distances = []
        for piece in siege_pieces:
            dist = abs(piece.pos[0] - castle_pos[0]) + abs(piece.pos[1] - castle_pos[1])
            distances.append(dist)
        
        avg_distance = sum(distances) / len(distances)
        min_distance = min(distances)
        
        # Pressure based on proximity and count
        pressure_score = (len(siege_pieces) * 2) / (avg_distance + 1) + 5 / (min_distance + 1)
        
        return {
            FuzzyValue.LIGHT_PRESSURE: self.triangular_membership(pressure_score, 0, 2, 5),
            FuzzyValue.MODERATE_PRESSURE: self.triangular_membership(pressure_score, 3, 6, 10),
            FuzzyValue.HEAVY_PRESSURE: self.triangular_membership(pressure_score, 8, 12, 16),
            FuzzyValue.OVERWHELMING_PRESSURE: self.triangular_membership(pressure_score, 14, 20, 25)
        }
    
    def evaluate_defensive_strength(self, game_state, castle_pos: Tuple[int, int]) -> Dict[FuzzyValue, float]:
        """Evaluate defensive formation strength"""
        guards = [p for p in game_state.pieces if p.type.value == "guard"]
        if not guards:
            return {FuzzyValue.WEAK_DEFENSE: 1.0}
        
        # Calculate defensive coverage
        guard_distances = []
        for guard in guards:
            dist = abs(guard.pos[0] - castle_pos[0]) + abs(guard.pos[1] - castle_pos[1])
            guard_distances.append(dist)
        
        avg_guard_distance = sum(guard_distances) / len(guard_distances)
        formation_score = len(guards) * 3 - avg_guard_distance
        
        return {
            FuzzyValue.WEAK_DEFENSE: self.triangular_membership(formation_score, 0, 3, 6),
            FuzzyValue.ADEQUATE_DEFENSE: self.triangular_membership(formation_score, 4, 7, 10),
            FuzzyValue.STRONG_DEFENSE: self.triangular_membership(formation_score, 8, 11, 14),
            FuzzyValue.IMPENETRABLE_DEFENSE: self.triangular_membership(formation_score, 12, 16, 20)
        }
    
    def evaluate_breakthrough_probability(self, siege_pressure: Dict, defensive_strength: Dict) -> Dict[FuzzyValue, float]:
        """Evaluate probability of successful breakthrough"""
        # Get dominant pressure and defense values
        max_pressure = max(siege_pressure.items(), key=lambda x: x[1])
        max_defense = max(defensive_strength.items(), key=lambda x: x[1])
        
        # Simple fuzzy rules
        if max_pressure[0] == FuzzyValue.OVERWHELMING_PRESSURE and max_defense[0] in [FuzzyValue.WEAK_DEFENSE, FuzzyValue.ADEQUATE_DEFENSE]:
            breakthrough_score = 0.9
        elif max_pressure[0] == FuzzyValue.HEAVY_PRESSURE and max_defense[0] == FuzzyValue.WEAK_DEFENSE:
            breakthrough_score = 0.7
        elif max_pressure[0] == FuzzyValue.MODERATE_PRESSURE and max_defense[0] == FuzzyValue.WEAK_DEFENSE:
            breakthrough_score = 0.5
        elif max_pressure[0] == FuzzyValue.LIGHT_PRESSURE or max_defense[0] == FuzzyValue.IMPENETRABLE_DEFENSE:
            breakthrough_score = 0.1
        else:
            breakthrough_score = 0.3
        
        return {
            FuzzyValue.UNLIKELY_BREAKTHROUGH: self.triangular_membership(breakthrough_score, 0, 0.1, 0.3),
            FuzzyValue.POSSIBLE_BREAKTHROUGH: self.triangular_membership(breakthrough_score, 0.2, 0.4, 0.6),
            FuzzyValue.PROBABLE_BREAKTHROUGH: self.triangular_membership(breakthrough_score, 0.5, 0.7, 0.9),
            FuzzyValue.IMMINENT_BREAKTHROUGH: self.triangular_membership(breakthrough_score, 0.8, 0.95, 1.0)
        }
    
    def evaluate_time_urgency(self, current_turn: int, max_turns: int) -> Dict[FuzzyValue, float]:
        """Evaluate time pressure"""
        progress = current_turn / max_turns
        
        return {
            FuzzyValue.RELAXED_TIME: self.triangular_membership(progress, 0, 0.1, 0.3),
            FuzzyValue.MODERATE_TIME: self.triangular_membership(progress, 0.2, 0.4, 0.6),
            FuzzyValue.URGENT_TIME: self.triangular_membership(progress, 0.5, 0.7, 0.9),
            FuzzyValue.CRITICAL_TIME: self.triangular_membership(progress, 0.8, 0.95, 1.0)
        }

class GameStateEvaluator:
    """Evaluates game states for the Minimax algorithm"""
    
    def __init__(self):
        self.fuzzy = FuzzyLogic()
    
    def evaluate(self, game_state, player) -> float:
        """Evaluate the current game state from the perspective of the given player"""
        from fortress_siege import GameState, Player, PieceType, CASTLE_POS
        
        # Check terminal states
        guards = [p for p in game_state.pieces if p.type == PieceType.GUARD]
        siege_pieces = [p for p in game_state.pieces if p.type == PieceType.SIEGE]
        
        # Terminal state evaluations
        if len(guards) == 0:
            return 1000 if player == Player.ATTACKER else -1000
        
        if len(siege_pieces) == 0:
            return -1000 if player == Player.ATTACKER else 1000
        
        if game_state.turn_count >= game_state.max_turns:
            return -1000 if player == Player.ATTACKER else 1000
        
        # Check if attacker reached castle
        castle_piece = game_state.board[CASTLE_POS[1]][CASTLE_POS[0]]
        if not castle_piece or castle_piece.type != PieceType.CASTLE:
            return 1000 if player == Player.ATTACKER else -1000
        
        # Fuzzy evaluation
        siege_pressure = self.fuzzy.evaluate_siege_pressure(game_state, CASTLE_POS)
        defensive_strength = self.fuzzy.evaluate_defensive_strength(game_state, CASTLE_POS)
        breakthrough_prob = self.fuzzy.evaluate_breakthrough_probability(siege_pressure, defensive_strength)
        time_urgency = self.fuzzy.evaluate_time_urgency(game_state.turn_count, game_state.max_turns)
        
        # Calculate base scores
        piece_advantage = len(siege_pieces) - len(guards)
        
        # Positional evaluation
        position_score = 0
        
        # Check for immediate castle capture opportunities (HIGHEST PRIORITY)
        castle_capture_bonus = 0
        for siege in siege_pieces:
            dist_to_castle = abs(siege.pos[0] - CASTLE_POS[0]) + abs(siege.pos[1] - CASTLE_POS[1])
            if dist_to_castle == 1:  # Can reach castle in one move
                castle_capture_bonus += 500  # Very high bonus for castle capture opportunity
            elif dist_to_castle == 2:  # Close to castle
                castle_capture_bonus += 100
            
            # Regular positioning score
            position_score += (7 - dist_to_castle) * 5  # Increased weight for castle proximity
        
        # Guard positioning (closer to castle is better for defender)
        for guard in guards:
            dist_to_castle = abs(guard.pos[0] - CASTLE_POS[0]) + abs(guard.pos[1] - CASTLE_POS[1])
            position_score -= (7 - dist_to_castle) * 3
        
        # Fuzzy modifiers
        pressure_weight = max(siege_pressure.values())
        defense_weight = max(defensive_strength.values())
        breakthrough_weight = max(breakthrough_prob.values())
        urgency_weight = max(time_urgency.values())
        
        # Combine all factors
        total_score = (
            piece_advantage * 50 +
            position_score * pressure_weight +
            castle_capture_bonus +  # Add castle capture bonus
            breakthrough_weight * 30 +
            urgency_weight * 20
        )
        
        return total_score if player == Player.ATTACKER else -total_score

class MinimaxAI:
    """Minimax algorithm with Alpha-Beta Pruning"""
    
    def __init__(self, depth: int = 3):
        self.depth = depth
        self.evaluator = GameStateEvaluator()
        self.nodes_evaluated = 0
        self.pruning_count = 0
    
    def get_best_move(self, game_state, player):
        """Get the best move using Minimax with Alpha-Beta Pruning"""
        self.nodes_evaluated = 0
        self.pruning_count = 0
        
        best_move = None
        best_value = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        
        possible_moves = self.get_all_possible_moves(game_state, player)
        
        for move in possible_moves:
            # Create a copy of the game state and apply the move
            new_state = self.apply_move(game_state, move)
            
            # Evaluate this move
            value = self.minimax(new_state, self.depth - 1, alpha, beta, False, player)
            
            if value > best_value:
                best_value = value
                best_move = move
            
            alpha = max(alpha, best_value)
        
        return best_move, best_value
    
    def minimax(self, game_state, depth: int, alpha: float, beta: float, 
                maximizing_player: bool, original_player) -> float:
        """Minimax algorithm with Alpha-Beta Pruning"""
        self.nodes_evaluated += 1
        
        # Terminal conditions
        if depth == 0 or self.is_terminal_state(game_state):
            return self.evaluator.evaluate(game_state, original_player)
        
        if maximizing_player:
            max_eval = float('-inf')
            possible_moves = self.get_all_possible_moves(game_state, original_player)
            
            for move in possible_moves:
                new_state = self.apply_move(game_state, move)
                eval_score = self.minimax(new_state, depth - 1, alpha, beta, False, original_player)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                
                if beta <= alpha:
                    self.pruning_count += 1
                    break  # Alpha-Beta Pruning
            
            return max_eval
        else:
            min_eval = float('inf')
            opponent = self.get_opponent(original_player)
            possible_moves = self.get_all_possible_moves(game_state, opponent)
            
            for move in possible_moves:
                new_state = self.apply_move(game_state, move)
                eval_score = self.minimax(new_state, depth - 1, alpha, beta, True, original_player)
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                
                if beta <= alpha:
                    self.pruning_count += 1
                    break  # Alpha-Beta Pruning
            
            return min_eval
    
    def get_all_possible_moves(self, game_state, player) -> List[Dict]:
        """Get all possible moves for a player with strategic ordering"""
        from fortress_siege import PieceType, Player, CASTLE_POS
        
        moves = []
        piece_types = [PieceType.SIEGE] if player == Player.ATTACKER else [PieceType.GUARD]
        
        for piece in game_state.pieces:
            if piece.type in piece_types and piece.player == player:
                valid_moves = game_state.get_valid_moves(piece)
                for new_pos in valid_moves:
                    move_data = {
                        'piece': piece,
                        'from_pos': piece.pos,
                        'to_pos': new_pos,
                        'priority': 0
                    }
                    
                    # Calculate move priority for better move ordering
                    priority = 0
                    
                    # Massive priority for castle capture
                    if new_pos == CASTLE_POS:
                        priority += 100000
                    
                    # High priority for capturing enemy pieces
                    target_piece = game_state.board[new_pos[1]][new_pos[0]]
                    if target_piece and target_piece.player != player:
                        priority += 10000
                    
                    # For attackers, prioritize moving toward castle
                    if player == Player.ATTACKER:
                        old_dist = abs(piece.pos[0] - CASTLE_POS[0]) + abs(piece.pos[1] - CASTLE_POS[1])
                        new_dist = abs(new_pos[0] - CASTLE_POS[0]) + abs(new_pos[1] - CASTLE_POS[1])
                        priority += (old_dist - new_dist) * 100
                        
                        # Bonus for getting closer to castle center area
                        if 2 <= new_pos[0] <= 4 and 2 <= new_pos[1] <= 4:
                            priority += 500
                    
                    # For defenders, prioritize protecting castle
                    else:
                        castle_defense_dist = abs(new_pos[0] - CASTLE_POS[0]) + abs(new_pos[1] - CASTLE_POS[1])
                        if castle_defense_dist <= 2:
                            priority += 1000
                    
                    # Slight penalty for edge positions unless they serve a purpose
                    if new_pos[0] in [0, 6] or new_pos[1] in [0, 6]:
                        priority -= 100
                    
                    move_data['priority'] = priority
                    moves.append(move_data)
        
        # Sort moves by priority (highest first) for better alpha-beta pruning
        moves.sort(key=lambda x: x['priority'], reverse=True)
        
        return moves
    
    def apply_move(self, game_state, move: Dict):
        """Apply a move to a copy of the game state"""
        # Create deep copy of game state
        new_state = copy.deepcopy(game_state)
        
        # Find the corresponding piece in the new state
        piece_to_move = None
        for piece in new_state.pieces:
            if (piece.pos == move['from_pos'] and 
                piece.type == move['piece'].type and 
                piece.player == move['piece'].player):
                piece_to_move = piece
                break
        
        if piece_to_move:
            # Apply the move
            old_x, old_y = piece_to_move.pos
            new_x, new_y = move['to_pos']
            
            # Handle capture
            target = new_state.board[new_y][new_x]
            if target and target.player != piece_to_move.player:
                if target in new_state.pieces:
                    new_state.pieces.remove(target)
            
            # Move piece
            new_state.board[old_y][old_x] = None
            new_state.board[new_y][new_x] = piece_to_move
            piece_to_move.pos = move['to_pos']
        
        return new_state
    
    def is_terminal_state(self, game_state) -> bool:
        """Check if the game state is terminal"""
        from fortress_siege import PieceType, CASTLE_POS
        
        guards = [p for p in game_state.pieces if p.type == PieceType.GUARD]
        siege_pieces = [p for p in game_state.pieces if p.type == PieceType.SIEGE]
        
        # Check win conditions
        if len(guards) == 0 or len(siege_pieces) == 0:
            return True
        
        if game_state.turn_count >= game_state.max_turns:
            return True
        
        # Check if castle is occupied by attacker
        castle_cell = game_state.board[CASTLE_POS[1]][CASTLE_POS[0]]
        if not castle_cell or castle_cell.type != PieceType.CASTLE:
            return True
        
        return False
    
    def get_opponent(self, player):
        """Get the opponent player"""
        from fortress_siege import Player
        return Player.DEFENDER if player == Player.ATTACKER else Player.ATTACKER

class AdversarialSearch:
    """Enhanced adversarial search with iterative deepening and move ordering"""
    
    def __init__(self, max_depth: int = 5):
        self.max_depth = max_depth
        self.minimax_ai = MinimaxAI()
        self.transposition_table = {}
    
    def iterative_deepening_search(self, game_state, player, time_limit: float = 5.0):
        """Iterative deepening with time management"""
        import time
        
        start_time = time.time()
        best_move = None
        best_value = float('-inf')
        
        for depth in range(1, self.max_depth + 1):
            if time.time() - start_time > time_limit:
                break
            
            self.minimax_ai.depth = depth
            move, value = self.minimax_ai.get_best_move(game_state, player)
            
            if move:
                best_move = move
                best_value = value
        
        return best_move, best_value
    
    def order_moves(self, moves: List[Dict], game_state) -> List[Dict]:
        """Order moves for better alpha-beta pruning"""
        # Prioritize captures and moves closer to objectives
        def move_priority(move):
            from fortress_siege import CASTLE_POS, PieceType
            
            score = 0
            to_x, to_y = move['to_pos']
            
            # Check if move results in capture or castle reach
            target = game_state.board[to_y][to_x]
            if target and target.player != move['piece'].player:
                if target.type == PieceType.CASTLE:
                    score += 10000  # HIGHEST PRIORITY: Castle capture wins the game!
                else:
                    score += 100  # Regular capture
            
            # For siege pieces, prioritize moves closer to castle
            if move['piece'].type == PieceType.SIEGE:
                dist_to_castle = abs(to_x - CASTLE_POS[0]) + abs(to_y - CASTLE_POS[1])
                if dist_to_castle == 1 and (to_x, to_y) == CASTLE_POS:
                    score += 5000  # About to capture castle
                elif dist_to_castle == 1:
                    score += 500   # Adjacent to castle
                score += (7 - dist_to_castle) * 10
            
            # For guards, prioritize defensive positioning
            elif move['piece'].type == PieceType.GUARD:
                dist_to_castle = abs(to_x - CASTLE_POS[0]) + abs(to_y - CASTLE_POS[1])
                score += dist_to_castle * 5  # Guards should stay close but not too close
            
            return score
        
        return sorted(moves, key=move_priority, reverse=True)
    
    def get_best_move_enhanced(self, game_state, player):
        """Get best move with enhanced search techniques"""
        return self.iterative_deepening_search(game_state, player)