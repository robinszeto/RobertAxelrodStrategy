import random
from typing import List, Tuple, Dict, Any, Type
import argparse

# Import from our new modules
from strategies import Strategy, get_all_strategies, print_strategy_template
from config import TournamentConfig
from tournament_manager import run_tournament, print_results, export_results_to_csv

def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="Robert Axelrod's Iterated Prisoner's Dilemma Tournament")
    parser.add_argument('--config', choices=['classic', 'extended', 'custom'], 
                       default='classic', help='Tournament configuration')
    parser.add_argument('--rounds', type=int, default=200, help='Number of rounds per game')
    parser.add_argument('--repetitions', type=int, default=1, help='Number of repetitions per pairing')
    parser.add_argument('--no-self-play', action='store_true', 
                       help='Exclude self-play from tournament')
    parser.add_argument('--seed', type=int, default=None, help='Random seed for reproducibility')
    parser.add_argument('--template', action='store_true', 
                       help='Print strategy template for new strategies')
    
    args = parser.parse_args()
    
    if args.template:
        print_strategy_template()
        return

    # Configure tournament based on arguments
    if args.config == 'classic':
        config = TournamentConfig.classic()
    elif args.config == 'extended':
        config = TournamentConfig.extended()
    else:  # custom
        config = TournamentConfig(
            rounds=args.rounds,
            repetitions=args.repetitions,
            include_self_play=not args.no_self_play,
            seed=args.seed
        )
    
    # Run tournament
    results = run_tournament(config)
    
    # Print results
    print_results(results, config)
    
    # Export results to CSV files
    export_results_to_csv(results, config)
    
    print("\nTournament completed!")


if __name__ == "__main__":
    main()
