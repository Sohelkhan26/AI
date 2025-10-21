# Fortress Siege - Game Manual

## Overview
Fortress Siege is an asymmetric two-player strategy game where one player defends a central castle while the other attempts to breach its defenses. The game features advanced AI with Minimax algorithm, Alpha-Beta pruning, and Fuzzy Logic evaluation.

## Game Setup
- **Board**: 7×7 grid
- **Castle**: Positioned at center (3,3)
- **Defender**: Controls 4 Guards (blue circles) placed adjacent to castle
- **Attacker**: Commands 6 Siege pieces (red triangles) on edge squares

## Rules

### Movement
- **Guards**: Move 1 space orthogonally within the inner 5×5 area only
- **Siege Pieces**: Move 1 space in any direction across the entire board
- **Combat**: Moving onto an opponent's square captures that piece
- **Castle**: Cannot be captured, only reached by siege pieces

### Victory Conditions
**Attacker wins by:**
- Reaching the Castle with any siege piece
- Eliminating all Guards

**Defender wins by:**
- Surviving 15 complete turns
- Eliminating all Siege pieces

## Special Abilities
Each player has 3 unique abilities, usable once per game:

### Defender Abilities
1. **Fortress Wall**: Place up to 3 temporary walls that last 3 turns
2. **Rally**: Move all guards simultaneously in one turn
3. **Regenerate**: Restore one destroyed guard at any valid position

### Attacker Abilities
1. **Battering Ram**: Break through walls and guards in a straight line
2. **Coordinated Assault**: Move up to 3 siege pieces in one turn
3. **Reinforcements**: Add a new siege piece on any board edge

## Controls
- **Left Click**: Select piece or move to highlighted square
- **R Key**: Reset the game
- **A Key**: Toggle AI on/off
- **Space**: Skip AI turn (for testing)

## AI Features

### Minimax with Alpha-Beta Pruning
The AI uses a sophisticated decision-making algorithm that:
- Evaluates game positions several moves ahead
- Optimizes search efficiency with alpha-beta pruning
- Considers asymmetric victory conditions

### Fuzzy Logic Evaluation
The AI incorporates fuzzy logic to assess:
- **Siege Pressure**: Light, Moderate, Heavy, Overwhelming
- **Defensive Strength**: Weak, Adequate, Strong, Impenetrable
- **Breakthrough Probability**: Unlikely, Possible, Probable, Imminent
- **Time Urgency**: Relaxed, Moderate, Urgent, Critical

### Adversarial Search Enhancement
- Iterative deepening for time management
- Move ordering for better pruning
- Transposition tables for efficiency

## Strategy Tips

### For Defenders
- Keep guards close to the castle but not too close
- Use walls strategically to block key approach routes
- Save regenerate ability for critical moments
- Rally is powerful when guards are scattered

### For Attackers
- Coordinate multiple siege pieces for maximum pressure
- Use battering ram to break through strong defensive lines
- Time reinforcements for maximum impact
- Create multiple threats to overwhelm defenses

## Technical Implementation

### Architecture
- **Main Game Loop**: `fortress_siege.py`
- **AI Algorithms**: `ai_algorithms.py`
- **Special Abilities**: `abilities.py`
- **Configuration**: `config.py`

### Key Classes
- `FortressSiege`: Main game controller
- `MinimaxAI`: Core AI decision making
- `FuzzyLogic`: Fuzzy evaluation system
- `AbilityManager`: Special abilities handler
- `AdversarialSearch`: Enhanced search algorithms

### Performance
- Configurable AI depth (default: 3 moves ahead)
- Time-limited search for responsive gameplay
- Optimized with alpha-beta pruning
- Fuzzy logic for nuanced position evaluation

## Customization

### Configuration Options
Edit `config.py` to modify:
- Board size and layout
- AI difficulty and depth
- Ability parameters
- Visual appearance
- Game balance

### Adding New Abilities
1. Define new ability type in `AbilityType` enum
2. Implement ability logic in `AbilityManager`
3. Add UI handling in main game loop
4. Update configuration as needed

### AI Tuning
Adjust evaluation weights in `EVALUATION_WEIGHTS`:
- `piece_advantage`: Value of having more pieces
- `position_value`: Importance of piece positioning
- `breakthrough_bonus`: Reward for breakthrough opportunities
- `urgency_modifier`: Time pressure impact

## Development Notes

### Fuzzy Logic Implementation
The fuzzy system uses trapezoidal and triangular membership functions to evaluate game states. This provides more nuanced assessment than traditional boolean logic, especially important for the asymmetric nature of Fortress Siege.

### Alpha-Beta Pruning Effectiveness
Pruning efficiency varies based on move ordering. The system prioritizes:
1. Capture moves
2. Moves toward objectives
3. Defensive positioning

### Performance Optimization
- Iterative deepening allows graceful time management
- Move ordering improves pruning effectiveness
- Fuzzy evaluation reduces computational complexity
- Transposition tables prevent redundant calculations

## Future Enhancements

### Potential Improvements
1. **Machine Learning**: Train neural networks on game outcomes
2. **Opening Book**: Pre-computed optimal opening moves
3. **Endgame Tables**: Perfect play in simplified positions
4. **Multi-threading**: Parallel search for faster AI
5. **Network Play**: Online multiplayer capability

### Balance Adjustments
Monitor win rates and adjust:
- Turn limit (currently 15)
- Ability power levels
- Movement restrictions
- AI evaluation parameters

## Troubleshooting

### Common Issues
1. **Slow AI**: Reduce AI depth in config
2. **Unbalanced Games**: Adjust evaluation weights
3. **Ability Bugs**: Check position validation logic
4. **Performance**: Monitor nodes evaluated by AI

### Debug Features
- AI node evaluation counter
- Pruning effectiveness metrics
- Fuzzy logic value display
- Move history tracking

This implementation provides a solid foundation for Fortress Siege with room for extensive enhancement and customization.