"""
Special Abilities System for Fortress Siege
Implements unique abilities for both Defender and Attacker
"""

from typing import List, Tuple, Optional, Dict
from enum import Enum
import pygame

class AbilityType(Enum):
    # Defender abilities
    FORTRESS_WALL = "fortress_wall"
    RALLY = "rally"
    REGENERATE = "regenerate"
    
    # Attacker abilities
    BATTERING_RAM = "battering_ram"
    COORDINATED_ASSAULT = "coordinated_assault"
    REINFORCEMENTS = "reinforcements"

class AbilityManager:
    """Manages special abilities for both players"""
    
    def __init__(self, game_instance):
        self.game = game_instance
        self.active_walls = []  # Temporary walls from Fortress Wall ability
        self.wall_duration = 3  # Walls last 3 turns
        
    def can_use_ability(self, player, ability_type: AbilityType) -> bool:
        """Check if player can use the specified ability"""
        if player.value == "defender":
            abilities = self.game.defender_abilities
        else:
            abilities = self.game.attacker_abilities
        
        ability_name = ability_type.value
        return ability_name in abilities and not abilities[ability_name].used
    
    def use_fortress_wall(self, positions: List[Tuple[int, int]]) -> bool:
        """Defender ability: Place temporary walls"""
        from fortress_siege import PieceType, Player, Piece
        
        if not self.can_use_ability(Player.DEFENDER, AbilityType.FORTRESS_WALL):
            return False
        
        # Validate positions (must be empty and within inner area)
        valid_positions = []
        for pos in positions:
            x, y = pos
            if (1 <= x <= 5 and 1 <= y <= 5 and 
                self.game.board[y][x] is None):
                valid_positions.append(pos)
        
        if len(valid_positions) < 2:  # Need at least 2 walls
            return False
        
        # Place walls (limit to 3 walls max)
        walls_placed = 0
        for pos in valid_positions[:3]:
            wall = Piece(PieceType.WALL, Player.DEFENDER, pos)
            self.game.board[pos[1]][pos[0]] = wall
            self.game.pieces.append(wall)
            self.active_walls.append({
                'piece': wall,
                'turns_remaining': self.wall_duration
            })
            walls_placed += 1
        
        # Mark ability as used
        self.game.defender_abilities["fortress_wall"].used = True
        return True
    
    def use_rally(self) -> bool:
        """Defender ability: Move all guards simultaneously"""
        from fortress_siege import PieceType, Player
        
        if not self.can_use_ability(Player.DEFENDER, AbilityType.RALLY):
            return False
        
        guards = [p for p in self.game.pieces if p.type == PieceType.GUARD]
        if len(guards) < 2:
            return False
        
        # Allow player to move all guards in this turn
        # This is handled in the main game loop
        self.game.defender_abilities["rally"].used = True
        self.game.rally_active = True
        self.game.rally_moves_remaining = len(guards)
        
        return True
    
    def use_regenerate(self, position: Tuple[int, int]) -> bool:
        """Defender ability: Restore a destroyed guard"""
        from fortress_siege import PieceType, Player, Piece
        
        if not self.can_use_ability(Player.DEFENDER, AbilityType.REGENERATE):
            return False
        
        x, y = position
        # Must be within inner area and empty
        if (1 <= x <= 5 and 1 <= y <= 5 and 
            self.game.board[y][x] is None):
            
            # Create new guard
            guard = Piece(PieceType.GUARD, Player.DEFENDER, position)
            self.game.board[y][x] = guard
            self.game.pieces.append(guard)
            
            # Mark ability as used
            self.game.defender_abilities["regenerate"].used = True
            return True
        
        return False
    
    def use_battering_ram(self, siege_piece, target_pos: Tuple[int, int]) -> bool:
        """Attacker ability: Break through walls and guards"""
        from fortress_siege import PieceType, Player
        
        if not self.can_use_ability(Player.ATTACKER, AbilityType.BATTERING_RAM):
            return False
        
        if siege_piece.type != PieceType.SIEGE:
            return False
        
        # Can move through/destroy walls and guards in a straight line
        start_x, start_y = siege_piece.pos
        target_x, target_y = target_pos
        
        # Must be in straight line (orthogonal)
        if start_x != target_x and start_y != target_y:
            return False
        
        # Get path
        path = self.get_straight_path(siege_piece.pos, target_pos)
        if not path:
            return False
        
        # Remove obstacles in path
        for pos in path[1:]:  # Skip starting position
            x, y = pos
            if self.game.board[y][x]:
                obstacle = self.game.board[y][x]
                if obstacle.type in [PieceType.WALL, PieceType.GUARD]:
                    self.game.pieces.remove(obstacle)
                    self.game.board[y][x] = None
                elif obstacle.type == PieceType.CASTLE:
                    # Reached castle - attacker wins!
                    self.game.game_state = self.game.GameState.ATTACKER_WIN
                    break
        
        # Move siege piece to target
        self.game.board[start_y][start_x] = None
        self.game.board[target_y][target_x] = siege_piece
        siege_piece.pos = target_pos
        
        # Mark ability as used
        self.game.attacker_abilities["battering_ram"].used = True
        return True
    
    def use_coordinated_assault(self) -> bool:
        """Attacker ability: Multiple siege pieces can move in one turn"""
        from fortress_siege import Player
        
        if not self.can_use_ability(Player.ATTACKER, AbilityType.COORDINATED_ASSAULT):
            return False
        
        # Allow up to 3 siege pieces to move
        self.game.attacker_abilities["coordinated_assault"].used = True
        self.game.coordinated_assault_active = True
        self.game.assault_moves_remaining = 3
        
        return True
    
    def use_reinforcements(self, position: Tuple[int, int]) -> bool:
        """Attacker ability: Add new siege piece on board edge"""
        from fortress_siege import PieceType, Player, Piece, BOARD_SIZE
        
        if not self.can_use_ability(Player.ATTACKER, AbilityType.REINFORCEMENTS):
            return False
        
        x, y = position
        # Must be on board edge and empty
        if ((x == 0 or x == BOARD_SIZE - 1 or y == 0 or y == BOARD_SIZE - 1) and
            self.game.board[y][x] is None):
            
            # Create new siege piece
            siege = Piece(PieceType.SIEGE, Player.ATTACKER, position)
            self.game.board[y][x] = siege
            self.game.pieces.append(siege)
            
            # Mark ability as used
            self.game.attacker_abilities["reinforcements"].used = True
            return True
        
        return False
    
    def get_straight_path(self, start: Tuple[int, int], end: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Get all positions in a straight line between start and end"""
        start_x, start_y = start
        end_x, end_y = end
        path = []
        
        # Calculate direction
        if start_x == end_x:  # Vertical movement
            step = 1 if end_y > start_y else -1
            for y in range(start_y, end_y + step, step):
                path.append((start_x, y))
        elif start_y == end_y:  # Horizontal movement
            step = 1 if end_x > start_x else -1
            for x in range(start_x, end_x + step, step):
                path.append((x, start_y))
        
        return path
    
    def update_walls(self):
        """Update temporary walls duration"""
        walls_to_remove = []
        
        for wall_info in self.active_walls:
            wall_info['turns_remaining'] -= 1
            if wall_info['turns_remaining'] <= 0:
                # Remove wall
                wall_piece = wall_info['piece']
                if wall_piece in self.game.pieces:
                    self.game.pieces.remove(wall_piece)
                    x, y = wall_piece.pos
                    if self.game.board[y][x] == wall_piece:
                        self.game.board[y][x] = None
                walls_to_remove.append(wall_info)
        
        # Remove expired walls from tracking
        for wall_info in walls_to_remove:
            self.active_walls.remove(wall_info)
    
    def draw_ability_ui(self, screen, font):
        """Draw ability selection UI"""
        from fortress_siege import Player
        
        # Draw ability buttons for current player
        y_offset = 100
        
        if self.game.current_player == Player.DEFENDER:
            abilities = self.game.defender_abilities
            title = "Defender Abilities:"
        else:
            abilities = self.game.attacker_abilities
            title = "Attacker Abilities:"
        
        # Title
        title_surface = font.render(title, True, (0, 0, 0))
        screen.blit(title_surface, (10, y_offset))
        y_offset += 30
        
        # Ability buttons
        for i, (name, ability) in enumerate(abilities.items()):
            color = (128, 128, 128) if ability.used else (200, 200, 200)
            text_color = (64, 64, 64) if ability.used else (0, 0, 0)
            
            # Draw button background
            button_rect = pygame.Rect(10, y_offset + i * 25, 200, 20)
            pygame.draw.rect(screen, color, button_rect)
            pygame.draw.rect(screen, (0, 0, 0), button_rect, 1)
            
            # Draw ability name
            text = f"{name.replace('_', ' ').title()}"
            if ability.used:
                text += " (Used)"
            
            text_surface = pygame.font.Font(None, 20).render(text, True, text_color)
            screen.blit(text_surface, (button_rect.x + 5, button_rect.y + 2))
    
    def handle_ability_click(self, mouse_pos) -> Optional[str]:
        """Handle clicks on ability buttons"""
        from fortress_siege import Player
        
        x, y = mouse_pos
        if x < 10 or x > 210:
            return None
        
        y_offset = 130  # Start of ability buttons
        ability_index = (y - y_offset) // 25
        
        if self.game.current_player == Player.DEFENDER:
            abilities = list(self.game.defender_abilities.keys())
        else:
            abilities = list(self.game.attacker_abilities.keys())
        
        if 0 <= ability_index < len(abilities):
            ability_name = abilities[ability_index]
            
            # Check if ability can be used
            if self.game.current_player == Player.DEFENDER:
                if not self.game.defender_abilities[ability_name].used:
                    return ability_name
            else:
                if not self.game.attacker_abilities[ability_name].used:
                    return ability_name
        
        return None