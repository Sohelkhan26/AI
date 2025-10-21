"""
Fortress Siege - Asymmetric Two-Player Strategy Game
Created with Pygame, featuring Minimax with Alpha-Beta Pruning and Fuzzy Logic
"""

import pygame
import sys
from enum import Enum
from typing import List, Tuple, Optional, Dict
import random
import math

# Import AI modules (import after pygame init to avoid circular imports)
try:
    from ai_algorithms import MinimaxAI, AdversarialSearch, FuzzyLogic
    from abilities import AbilityManager, AbilityType
    AI_AVAILABLE = True
except ImportError as e:
    print(f"Warning: AI modules not available: {e}")
    AI_AVAILABLE = False
    # Create dummy classes to prevent errors
    class AbilityType:
        COORDINATED_ASSAULT = "coordinated_assault"
        BATTERING_RAM = "battering_ram"
        REINFORCEMENTS = "reinforcements"

# Initialize Pygame
pygame.init()

# Constants
BOARD_SIZE = 7
CASTLE_POS = (3, 3)
WINDOW_SIZE = 800
CELL_SIZE = WINDOW_SIZE // (BOARD_SIZE + 2)
BOARD_OFFSET = CELL_SIZE

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
DARK_GRAY = (64, 64, 64)

class PieceType(Enum):
    CASTLE = "castle"
    GUARD = "guard"
    SIEGE = "siege"
    WALL = "wall"

class Player(Enum):
    DEFENDER = "defender"
    ATTACKER = "attacker"

class GameState(Enum):
    PLAYING = "playing"
    ATTACKER_WIN = "attacker_win"
    DEFENDER_WIN = "defender_win"
    ABILITY_SELECTION = "ability_selection"

class Piece:
    def __init__(self, piece_type: PieceType, player: Player, pos: Tuple[int, int]):
        self.type = piece_type
        self.player = player
        self.pos = pos
        
    def __str__(self):
        return f"{self.player.value}_{self.type.value}_{self.pos}"

class SpecialAbility:
    def __init__(self, name: str, description: str, used: bool = False):
        self.name = name
        self.description = description
        self.used = used

class FortressSiege:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
        pygame.display.set_caption("Fortress Siege")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.current_player = Player.ATTACKER
        self.turn_count = 0
        self.max_turns = 15
        self.game_state = GameState.PLAYING
        
        # Pieces
        self.pieces = []
        self.selected_piece = None
        self.valid_moves = []
        
        # Special abilities
        self.defender_abilities = {
            "fortress_wall": SpecialAbility("Fortress Wall", "Place temporary walls"),
            "rally": SpecialAbility("Rally", "Move all guards simultaneously"),
            "regenerate": SpecialAbility("Regenerate", "Restore a destroyed guard")
        }
        
        self.attacker_abilities = {
            "battering_ram": SpecialAbility("Battering Ram", "Break through walls"),
            "coordinated_assault": SpecialAbility("Coordinated Assault", "Multiple siege moves"),
            "reinforcements": SpecialAbility("Reinforcements", "Add new siege piece")
        }
        
        # Special ability states
        self.rally_active = False
        self.rally_moves_remaining = 0
        self.coordinated_assault_active = False
        self.assault_moves_remaining = 0
        self.ability_mode = None
        
        # AI components
        self.ai_enabled = True and AI_AVAILABLE
        self.ai_depth = 3
        if AI_AVAILABLE:
            self.minimax_ai = MinimaxAI(self.ai_depth)
            self.adversarial_search = AdversarialSearch()
            self.fuzzy_logic = FuzzyLogic()
            self.ability_manager = AbilityManager(self)
        else:
            self.minimax_ai = None
            self.adversarial_search = None
            self.fuzzy_logic = None
            self.ability_manager = None
        
        self.setup_game()
        
    def setup_game(self):
        """Initialize the game board with pieces"""
        # Place castle
        castle = Piece(PieceType.CASTLE, Player.DEFENDER, CASTLE_POS)
        self.board[CASTLE_POS[1]][CASTLE_POS[0]] = castle
        self.pieces.append(castle)
        
        # Place guards adjacent to castle
        guard_positions = [(2, 3), (4, 3), (3, 2), (3, 4)]
        for pos in guard_positions:
            guard = Piece(PieceType.GUARD, Player.DEFENDER, pos)
            self.board[pos[1]][pos[0]] = guard
            self.pieces.append(guard)
        
        # Place siege pieces on edges
        edge_positions = [
            (0, 0), (0, 6), (6, 0), (6, 6),  # corners
            (0, 3), (6, 3)  # middle edges
        ]
        for pos in edge_positions:
            siege = Piece(PieceType.SIEGE, Player.ATTACKER, pos)
            self.board[pos[1]][pos[0]] = siege
            self.pieces.append(siege)
    
    def is_valid_position(self, pos: Tuple[int, int]) -> bool:
        """Check if position is within board bounds"""
        x, y = pos
        return 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE
    
    def get_valid_moves(self, piece: Piece) -> List[Tuple[int, int]]:
        """Get all valid moves for a piece"""
        moves = []
        x, y = piece.pos
        
        if piece.type == PieceType.GUARD:
            # Guards move 1 space orthogonally within inner 5x5 area
            # But cannot move onto the castle position
            directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            for dx, dy in directions:
                new_x, new_y = x + dx, y + dy
                # Check boundaries: must stay within 5x5 area (coordinates 1-5)
                if (1 <= new_x <= 5 and 1 <= new_y <= 5 and 
                    self.is_valid_position((new_x, new_y)) and
                    (new_x, new_y) != CASTLE_POS):  # Guards cannot move onto castle
                    target = self.board[new_y][new_x]
                    if target is None or (target.player != piece.player and target.type != PieceType.WALL):
                        moves.append((new_x, new_y))
        
        elif piece.type == PieceType.SIEGE:
            # Siege pieces move 1 space in any direction
            directions = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]
            for dx, dy in directions:
                new_x, new_y = x + dx, y + dy
                if self.is_valid_position((new_x, new_y)):
                    target = self.board[new_y][new_x]
                    # Siege can move to empty spaces, capture guards, or reach castle
                    if target is None or (target.player != piece.player and target.type != PieceType.WALL):
                        moves.append((new_x, new_y))
        
        return moves
    
    def make_move(self, piece: Piece, new_pos: Tuple[int, int]) -> bool:
        """Make a move and handle captures"""
        if new_pos not in self.get_valid_moves(piece):
            return False
        
        old_x, old_y = piece.pos
        new_x, new_y = new_pos
        
        # Handle capture
        target = self.board[new_y][new_x]
        if target and target.player != piece.player:
            if target.type == PieceType.CASTLE:
                # Attacker reaches castle - move piece to castle position and win
                print(f"GAME OVER: {piece.player.value} wins by capturing castle!")
                self.board[old_y][old_x] = None
                self.board[new_y][new_x] = piece
                piece.pos = new_pos
                self.game_state = GameState.ATTACKER_WIN
                return True
            else:
                # Remove captured piece
                self.pieces.remove(target)
        
        # Move piece
        self.board[old_y][old_x] = None
        self.board[new_y][new_x] = piece
        piece.pos = new_pos
        
        return True
    
    def check_win_conditions(self):
        """Check for game ending conditions"""
        # Count remaining pieces
        guards = [p for p in self.pieces if p.type == PieceType.GUARD]
        siege_pieces = [p for p in self.pieces if p.type == PieceType.SIEGE]
        
        # Check if attacker reached castle (handled in make_move)
        
        # Check if all guards eliminated
        if len(guards) == 0:
            self.game_state = GameState.ATTACKER_WIN
            return
        
        # Check if all siege pieces eliminated
        if len(siege_pieces) == 0:
            self.game_state = GameState.DEFENDER_WIN
            return
        
        # Check turn limit
        if self.turn_count >= self.max_turns:
            self.game_state = GameState.DEFENDER_WIN
            return
    
    def next_turn(self):
        """Advance to next turn"""
        # Handle special ability states
        if self.rally_active:
            self.rally_moves_remaining -= 1
            if self.rally_moves_remaining <= 0:
                self.rally_active = False
                self.current_player = Player.ATTACKER
                return
        elif self.coordinated_assault_active:
            self.assault_moves_remaining -= 1
            if self.assault_moves_remaining <= 0:
                self.coordinated_assault_active = False
                self.current_player = Player.DEFENDER
                self.turn_count += 1
                if self.ability_manager:
                    self.ability_manager.update_walls()
                return
        else:
            # Normal turn progression
            if self.current_player == Player.ATTACKER:
                self.current_player = Player.DEFENDER
            else:
                self.current_player = Player.ATTACKER
                self.turn_count += 1
                # Update wall durations at end of full turn
                if self.ability_manager:
                    self.ability_manager.update_walls()
        
        self.check_win_conditions()
    
    def get_board_position(self, mouse_pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """Convert mouse position to board coordinates"""
        mouse_x, mouse_y = mouse_pos
        board_x = (mouse_x - BOARD_OFFSET) // CELL_SIZE
        board_y = (mouse_y - BOARD_OFFSET) // CELL_SIZE
        
        if 0 <= board_x < BOARD_SIZE and 0 <= board_y < BOARD_SIZE:
            return (board_x, board_y)
        return None
    
    def handle_click(self, pos: Tuple[int, int]):
        """Handle mouse clicks on the board"""
        # Prevent human player from using abilities when it's AI turn
        if self.ai_enabled and self.current_player == Player.ATTACKER:
            return
            
        # Check ability button clicks first
        if self.ability_mode and self.ability_manager:
            self.handle_ability_placement(pos)
            return
        
        if self.ability_manager:
            ability_clicked = self.ability_manager.handle_ability_click(pos)
            if ability_clicked:
                self.ability_mode = ability_clicked
                return
        
        board_pos = self.get_board_position(pos)
        if not board_pos:
            return
        
        x, y = board_pos
        clicked_piece = self.board[y][x]
        
        if self.selected_piece:
            # Try to move selected piece
            if board_pos in self.valid_moves:
                if self.make_move(self.selected_piece, board_pos):
                    self.selected_piece = None
                    self.valid_moves = []
                    # Only advance turn if not in special ability mode
                    if not (self.rally_active or self.coordinated_assault_active):
                        self.next_turn()
                    return
            else:
                # Deselect current piece
                self.selected_piece = None
                self.valid_moves = []
        
        # Select new piece (only if it belongs to current player)
        if (clicked_piece and 
            clicked_piece.player == self.current_player and 
            clicked_piece.type in [PieceType.GUARD, PieceType.SIEGE]):
            self.selected_piece = clicked_piece
            self.valid_moves = self.get_valid_moves(clicked_piece)
    
    def handle_ability_placement(self, pos: Tuple[int, int]):
        """Handle placement of abilities"""
        if not self.ability_manager:
            return
            
        board_pos = self.get_board_position(pos)
        if not board_pos:
            self.ability_mode = None
            return
        
        success = False
        
        if self.ability_mode == "fortress_wall":
            # For now, place single wall (can be enhanced for multiple)
            success = self.ability_manager.use_fortress_wall([board_pos])
        elif self.ability_mode == "regenerate":
            success = self.ability_manager.use_regenerate(board_pos)
        elif self.ability_mode == "reinforcements":
            success = self.ability_manager.use_reinforcements(board_pos)
        elif self.ability_mode == "rally":
            success = self.ability_manager.use_rally()
        elif self.ability_mode == "coordinated_assault":
            success = self.ability_manager.use_coordinated_assault()
        
        if success:
            self.ability_mode = None
            if self.ability_mode not in ["rally", "coordinated_assault"]:
                self.next_turn()
    
    def draw_board(self):
        """Draw the game board"""
        # Clear screen
        self.screen.fill(WHITE)
        
        # Draw board grid
        for i in range(BOARD_SIZE + 1):
            # Vertical lines
            x = BOARD_OFFSET + i * CELL_SIZE
            pygame.draw.line(self.screen, BLACK, (x, BOARD_OFFSET), 
                           (x, BOARD_OFFSET + BOARD_SIZE * CELL_SIZE), 2)
            
            # Horizontal lines
            y = BOARD_OFFSET + i * CELL_SIZE
            pygame.draw.line(self.screen, BLACK, (BOARD_OFFSET, y), 
                           (BOARD_OFFSET + BOARD_SIZE * CELL_SIZE, y), 2)
        
        # Highlight inner 5x5 area for guards
        inner_rect = pygame.Rect(
            BOARD_OFFSET + CELL_SIZE, BOARD_OFFSET + CELL_SIZE,
            5 * CELL_SIZE, 5 * CELL_SIZE
        )
        pygame.draw.rect(self.screen, (240, 240, 240), inner_rect)
        
        # Draw valid moves
        for move_x, move_y in self.valid_moves:
            x = BOARD_OFFSET + move_x * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_OFFSET + move_y * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(self.screen, GREEN, (x, y), CELL_SIZE // 4)
        
        # Draw pieces
        for piece in self.pieces:
            self.draw_piece(piece)
        
        # Highlight selected piece
        if self.selected_piece:
            x, y = self.selected_piece.pos
            rect = pygame.Rect(
                BOARD_OFFSET + x * CELL_SIZE + 2,
                BOARD_OFFSET + y * CELL_SIZE + 2,
                CELL_SIZE - 4, CELL_SIZE - 4
            )
            pygame.draw.rect(self.screen, YELLOW, rect, 3)
    
    def draw_piece(self, piece: Piece):
        """Draw a game piece"""
        x, y = piece.pos
        center_x = BOARD_OFFSET + x * CELL_SIZE + CELL_SIZE // 2
        center_y = BOARD_OFFSET + y * CELL_SIZE + CELL_SIZE // 2
        radius = CELL_SIZE // 3
        
        if piece.type == PieceType.CASTLE:
            # Draw castle as brown square
            rect = pygame.Rect(
                center_x - radius, center_y - radius,
                radius * 2, radius * 2
            )
            pygame.draw.rect(self.screen, BROWN, rect)
            pygame.draw.rect(self.screen, BLACK, rect, 2)
        
        elif piece.type == PieceType.GUARD:
            # Draw guard as blue circle
            pygame.draw.circle(self.screen, BLUE, (center_x, center_y), radius)
            pygame.draw.circle(self.screen, BLACK, (center_x, center_y), radius, 2)
        
        elif piece.type == PieceType.SIEGE:
            # Draw siege as red triangle
            points = [
                (center_x, center_y - radius),
                (center_x - radius, center_y + radius),
                (center_x + radius, center_y + radius)
            ]
            pygame.draw.polygon(self.screen, RED, points)
            pygame.draw.polygon(self.screen, BLACK, points, 2)
        
        elif piece.type == PieceType.WALL:
            # Draw wall as gray rectangle
            rect = pygame.Rect(
                center_x - radius//2, center_y - radius//2,
                radius, radius
            )
            pygame.draw.rect(self.screen, GRAY, rect)
            pygame.draw.rect(self.screen, BLACK, rect, 2)
    
    def draw_ui(self):
        """Draw user interface elements"""
        font = pygame.font.Font(None, 36)
        
        # Current player
        player_text = f"Current Player: {self.current_player.value.title()}"
        text_surface = font.render(player_text, True, BLACK)
        self.screen.blit(text_surface, (10, 10))
        
        # Turn counter
        turn_text = f"Turn: {self.turn_count}/{self.max_turns}"
        text_surface = font.render(turn_text, True, BLACK)
        self.screen.blit(text_surface, (10, 50))
        
        # Special ability states
        if self.rally_active:
            rally_text = f"Rally Active: {self.rally_moves_remaining} moves left"
            text_surface = font.render(rally_text, True, BLUE)
            self.screen.blit(text_surface, (300, 10))
        elif self.coordinated_assault_active:
            assault_text = f"Coordinated Assault: {self.assault_moves_remaining} moves left"
            text_surface = font.render(assault_text, True, RED)
            self.screen.blit(text_surface, (300, 10))
        
        # Ability mode indicator
        if self.ability_mode:
            mode_text = f"Ability Mode: {self.ability_mode.replace('_', ' ').title()}"
            text_surface = font.render(mode_text, True, PURPLE)
            self.screen.blit(text_surface, (300, 40))
        
        # Draw ability buttons
        if self.ability_manager and self.current_player == Player.DEFENDER:
            self.ability_manager.draw_ability_ui(self.screen, font)
        
        # AI status and toggle button
        ai_status_text = f"AI: {'ON' if self.ai_enabled else 'OFF'}"
        ai_color = GREEN if self.ai_enabled else RED
        text_surface = font.render(ai_status_text, True, ai_color)
        self.screen.blit(text_surface, (WINDOW_SIZE - 150, 10))
        
        # Game instructions
        if self.current_player == Player.DEFENDER and not (self.rally_active or self.coordinated_assault_active):
            instruction_text = "Your turn - Move blue guards or use abilities"
            text_surface = pygame.font.Font(None, 24).render(instruction_text, True, BLUE)
            self.screen.blit(text_surface, (10, 90))
        elif self.current_player == Player.ATTACKER and not self.ai_enabled:
            instruction_text = "Your turn - Move red siege pieces"
            text_surface = pygame.font.Font(None, 24).render(instruction_text, True, RED)
            self.screen.blit(text_surface, (10, 90))
        elif self.ai_enabled and self.current_player == Player.ATTACKER and self.game_state == GameState.PLAYING:
            instruction_text = "AI is making its move..."
            text_surface = pygame.font.Font(None, 24).render(instruction_text, True, RED)
            self.screen.blit(text_surface, (10, 90))
        
        # Game state
        if self.game_state != GameState.PLAYING:
            if self.game_state == GameState.ATTACKER_WIN:
                win_text = "Attacker Wins!"
                color = RED
            else:
                win_text = "Defender Wins!"
                color = BLUE
            
            text_surface = font.render(win_text, True, color)
            text_rect = text_surface.get_rect(center=(WINDOW_SIZE // 2, WINDOW_SIZE - 50))
            self.screen.blit(text_surface, text_rect)
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1 and self.game_state == GameState.PLAYING:  # Left click
                        self.handle_click(event.pos)
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:  # Reset game
                        self.__init__()
                    elif event.key == pygame.K_a:  # Toggle AI
                        self.ai_enabled = not self.ai_enabled
                    elif event.key == pygame.K_SPACE:  # Skip AI turn (for testing)
                        if self.current_player == Player.ATTACKER:
                            self.next_turn()
            
            # AI turn (if enabled and it's attacker's turn)
            if (self.ai_enabled and 
                self.current_player == Player.ATTACKER and 
                self.game_state == GameState.PLAYING):
                # Draw the "AI Thinking" message first
                self.draw_board()
                self.draw_ui()
                pygame.display.flip()
                # Small delay so user can see AI thinking
                pygame.time.wait(500)  # 0.5 second delay
                self.ai_make_move()
            
            # Draw everything
            self.draw_board()
            self.draw_ui()
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()
    
    def ai_make_move(self):
        """AI move using advanced algorithms"""
        if not self.ai_enabled or not AI_AVAILABLE:
            return
        
        try:
            # Check for immediate castle capture opportunities first
            siege_pieces = [p for p in self.pieces if p.type == PieceType.SIEGE]
            for siege in siege_pieces:
                moves = self.get_valid_moves(siege)
                for move in moves:
                    if move == CASTLE_POS:
                        print(f"AI captures castle: {siege.pos} -> {move}")
                        if self.make_move(siege, move):
                            return  # Don't call next_turn, make_move handles it
            
            # Consider using abilities
            if not self.ai_consider_abilities():
                # Use adversarial search for move selection
                if self.adversarial_search:
                    best_move, value = self.adversarial_search.get_best_move_enhanced(self, self.current_player)
                    
                    if best_move:
                        piece = best_move['piece']
                        new_pos = best_move['to_pos']
                        
                        # Find the piece in current game state
                        actual_piece = None
                        for p in self.pieces:
                            if (p.pos == piece.pos and p.type == piece.type and p.player == piece.player):
                                actual_piece = p
                                break
                        
                        if actual_piece and self.make_move(actual_piece, new_pos):
                            if not (self.coordinated_assault_active and self.assault_moves_remaining > 0):
                                self.next_turn()
                            return
                
                # Fallback: make a strategic random move (not completely random)
                self.ai_make_strategic_move()
                
        except Exception as e:
            print(f"AI Error: {e}")
            self.ai_make_random_move()
    
    def ai_consider_abilities(self):
        """AI logic for using special abilities"""
        if not self.ability_manager or not AI_AVAILABLE:
            return False
        
        siege_pieces = [p for p in self.pieces if p.type == PieceType.SIEGE]
        guards = [p for p in self.pieces if p.type == PieceType.GUARD]
        
        # Only use abilities strategically
        
        # Use Coordinated Assault if we have many pieces and can overwhelm
        if (self.ability_manager.can_use_ability(Player.ATTACKER, AbilityType.COORDINATED_ASSAULT) and
            len(siege_pieces) >= 4 and len(guards) >= 3):
            print("AI using Coordinated Assault - overwhelming attack!")
            if self.ability_manager.use_coordinated_assault():
                return True
        
        # Use Battering Ram strategically - target castle or break strong defenses
        if self.ability_manager.can_use_ability(Player.ATTACKER, AbilityType.BATTERING_RAM):
            for siege in siege_pieces:
                # Check if battering ram can reach castle directly
                for direction in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                    target_pos = siege.pos
                    for distance in range(1, 4):  # Check 1-3 spaces
                        target_pos = (target_pos[0] + direction[0], target_pos[1] + direction[1])
                        if target_pos == CASTLE_POS:
                            print(f"AI using Battering Ram to capture castle: {siege.pos} -> {target_pos}")
                            if self.ability_manager.use_battering_ram(siege, target_pos):
                                return True
                        if not self.is_valid_position(target_pos):
                            break
        
        # Use Reinforcements when we have few pieces left
        if (self.ability_manager.can_use_ability(Player.ATTACKER, AbilityType.REINFORCEMENTS) and
            len(siege_pieces) <= 3):
            # Find best edge position for reinforcement
            edge_positions = [(x, 0) for x in range(7)] + [(x, 6) for x in range(7)] + \
                           [(0, y) for y in range(1, 6)] + [(6, y) for y in range(1, 6)]
            
            best_pos = None
            best_dist = float('inf')
            for pos in edge_positions:
                if self.board[pos[1]][pos[0]] is None:
                    dist = abs(pos[0] - CASTLE_POS[0]) + abs(pos[1] - CASTLE_POS[1])
                    if dist < best_dist:
                        best_dist = dist
                        best_pos = pos
            
            if best_pos:
                print(f"AI using Reinforcements for backup: {best_pos}")
                if self.ability_manager.use_reinforcements(best_pos):
                    return True
        
        return False
    
    def ai_make_random_move(self):
        """Fallback random AI move"""
        siege_pieces = [p for p in self.pieces if p.type == PieceType.SIEGE]
        if siege_pieces:
            piece = random.choice(siege_pieces)
            moves = self.get_valid_moves(piece)
            if moves:
                move = random.choice(moves)
                if self.make_move(piece, move):
                    self.next_turn()

if __name__ == "__main__":
    game = FortressSiege()
    game.run()