"""
Fortress Siege - Game Launcher
Simple launcher with error handling and configuration validation
"""

import sys
import traceback

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import pygame
        print(f"Pygame version: {pygame.version.ver}")
    except ImportError:
        print("Error: Pygame is not installed!")
        print("Please install with: pip install pygame")
        return False
    
    return True

def main():
    """Main launcher function"""
    print("=" * 50)
    print("FORTRESS SIEGE - Strategic Defense Game")
    print("=" * 50)
    print()
    
    if not check_dependencies():
        input("Press Enter to exit...")
        return
    
    try:
        # Validate configuration
        from config import validate_config
        errors = validate_config()
        if errors:
            print("Configuration errors found:")
            for error in errors:
                print(f"  - {error}")
            print()
        
        # Start the game
        print("Starting game...")
        from fortress_siege import FortressSiege
        
        game = FortressSiege()
        game.run()
        
    except ImportError as e:
        print(f"Import Error: {e}")
        print("Make sure all game files are in the same directory")
        traceback.print_exc()
    except Exception as e:
        print(f"Game Error: {e}")
        print("An unexpected error occurred:")
        traceback.print_exc()
    finally:
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()