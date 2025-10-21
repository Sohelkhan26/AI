"""
Game Configuration and Settings for Fortress Siege
"""

# Game Rules Configuration
GAME_CONFIG = {
    'board_size': 7,
    'castle_position': (3, 3),
    'max_turns': 15,
    'initial_guards': 4,
    'initial_siege_pieces': 6,
    
    # Guard movement restrictions
    'guard_movement_area': {
        'min_x': 1, 'max_x': 5,
        'min_y': 1, 'max_y': 5
    },
    
    # AI Settings
    'ai_depth': 3,
    'ai_time_limit': 5.0,  # seconds
    'use_iterative_deepening': True,
    'use_alpha_beta_pruning': True,
    'use_fuzzy_logic': True,
    
    # Ability Settings
    'wall_duration': 3,  # turns
    'max_walls_per_ability': 3,
    'rally_max_moves': 4,
    'assault_max_moves': 3,
    
    # Visual Settings
    'window_size': 800,
    'cell_size': None,  # Calculated based on window_size
    'board_offset': None,  # Calculated based on cell_size
    
    # Colors
    'colors': {
        'background': (255, 255, 255),
        'board_lines': (0, 0, 0),
        'inner_area': (240, 240, 240),
        'castle': (139, 69, 19),
        'guard': (0, 0, 255),
        'siege': (255, 0, 0),
        'wall': (128, 128, 128),
        'selected': (255, 255, 0),
        'valid_move': (0, 255, 0),
        'ui_text': (0, 0, 0),
        'defender_text': (0, 0, 255),
        'attacker_text': (255, 0, 0),
        'ability_text': (128, 0, 128)
    }
}

# Fuzzy Logic Parameters
FUZZY_CONFIG = {
    'siege_pressure': {
        'light': (0, 2, 5),
        'moderate': (3, 6, 10),
        'heavy': (8, 12, 16),
        'overwhelming': (14, 20, 25)
    },
    
    'defensive_strength': {
        'weak': (0, 3, 6),
        'adequate': (4, 7, 10),
        'strong': (8, 11, 14),
        'impenetrable': (12, 16, 20)
    },
    
    'time_urgency': {
        'relaxed': (0, 0.1, 0.3),
        'moderate': (0.2, 0.4, 0.6),
        'urgent': (0.5, 0.7, 0.9),
        'critical': (0.8, 0.95, 1.0)
    }
}

# Evaluation Weights for AI
EVALUATION_WEIGHTS = {
    'piece_advantage': 50,
    'position_value': 1,
    'pressure_modifier': 1,
    'breakthrough_bonus': 30,
    'urgency_modifier': 20,
    'castle_distance': 2,
    'guard_formation': 3,
    'capture_bonus': 100,
    'win_value': 1000
}

# Starting Positions
INITIAL_POSITIONS = {
    'castle': (3, 3),
    'guards': [(2, 3), (4, 3), (3, 2), (3, 4)],
    'siege_pieces': [(0, 0), (0, 6), (6, 0), (6, 6), (0, 3), (6, 3)]
}

# Help Text
HELP_TEXT = {
    'controls': [
        "Controls:",
        "- Left click: Select piece or move",
        "- R: Reset game",
        "- A: Toggle AI on/off",
        "- Space: Skip AI turn",
        "",
        "Rules:",
        "- Attacker (red triangles) must reach castle or eliminate all guards",
        "- Defender (blue circles) must survive 15 turns or eliminate all siege",
        "- Guards move 1 space orthogonally within inner 5x5 area",
        "- Siege pieces move 1 space in any direction",
        "- Each player has 3 special abilities (use once per game)",
        "",
        "Special Abilities:",
        "Defender: Fortress Wall, Rally, Regenerate",
        "Attacker: Battering Ram, Coordinated Assault, Reinforcements"
    ]
}

def get_calculated_values():
    """Calculate dependent configuration values"""
    cell_size = GAME_CONFIG['window_size'] // (GAME_CONFIG['board_size'] + 2)
    board_offset = cell_size
    
    return {
        'cell_size': cell_size,
        'board_offset': board_offset
    }

def validate_config():
    """Validate game configuration for consistency"""
    errors = []
    
    # Check board size
    if GAME_CONFIG['board_size'] < 5:
        errors.append("Board size must be at least 5x5")
    
    # Check castle position
    cx, cy = GAME_CONFIG['castle_position']
    board_size = GAME_CONFIG['board_size']
    if not (0 <= cx < board_size and 0 <= cy < board_size):
        errors.append("Castle position is outside board bounds")
    
    # Check guard area
    guard_area = GAME_CONFIG['guard_movement_area']
    if (guard_area['max_x'] >= board_size or guard_area['max_y'] >= board_size or
        guard_area['min_x'] < 0 or guard_area['min_y'] < 0):
        errors.append("Guard movement area is outside board bounds")
    
    # Check initial positions
    guards = INITIAL_POSITIONS['guards']
    if len(guards) != GAME_CONFIG['initial_guards']:
        errors.append("Number of initial guard positions doesn't match config")
    
    siege = INITIAL_POSITIONS['siege_pieces']
    if len(siege) != GAME_CONFIG['initial_siege_pieces']:
        errors.append("Number of initial siege positions doesn't match config")
    
    return errors

# Validate configuration on import
config_errors = validate_config()
if config_errors:
    print("Configuration errors found:")
    for error in config_errors:
        print(f"  - {error}")