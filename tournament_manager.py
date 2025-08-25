"""
Tournament management for Robert Axelrod's Iterated Prisoner's Dilemma Tournament.
"""

import random
from typing import List, Tuple, Dict, Any
import csv
import os

from strategies import Strategy, get_all_strategies
from config import TournamentConfig


class Game:
    """Represents a single game between two strategies."""
    
    def __init__(self, strategy1: Strategy, strategy2: Strategy, rounds: int = 200):
        self.strategy1 = strategy1
        self.strategy2 = strategy2
        self.rounds = rounds
        self.history1: List[str] = []
        self.history2: List[str] = []
        self.scores1: int = 0
        self.scores2: int = 0
    
    def play_game(self) -> Dict[str, Any]:
        """Play the game and return results."""
        self.history1 = []
        self.history2 = []
        self.scores1 = 0
        self.scores2 = 0
        
        for i in range(self.rounds):
            move1 = self.strategy1.play(self.history2, self.history1, i)
            move2 = self.strategy2.play(self.history1, self.history2, i)
            
            # Record moves
            self.history1.append(move1)
            self.history2.append(move2)
            
            # Calculate payoffs
            payoff1, payoff2 = PAYOFF_MATRIX[(move1, move2)]
            
            # Update scores
            self.scores1 += payoff1
            self.scores2 += payoff2
        
        return {
            'strategy1': self.strategy1.get_name(),
            'strategy2': self.strategy2.get_name(),
            'scores1': self.scores1,
            'scores2': self.scores2,
            'history1': self.history1,
            'history2': self.history2
        }


def run_tournament(config: TournamentConfig) -> Dict[str, Any]:
    """Run the Axelrod tournament with given configuration."""
    
    # Define all strategies
    strategies = get_all_strategies(seed=config.seed)
    
    # Initialize results
    strategy_names = [s.get_name() for s in strategies]
    results_matrix: Dict[Tuple[str, str], List[int]] = {}
    total_scores: Dict[str, int] = {name: 0 for name in strategy_names}
    
    # Run all pairings
    num_strategies = len(strategies)
    
    for i in range(num_strategies):
        for j in range(num_strategies if config.include_self_play else num_strategies - 1):
            if not config.include_self_play and i == j:
                continue
            
            # Run repetitions
            total_score1 = 0
            total_score2 = 0
            
            for rep in range(config.repetitions):
                # Set seed if specified
                if config.seed is not None:
                    random.seed(config.seed + rep)
                
                game = Game(strategies[i], strategies[j], config.rounds)
                result = game.play_game()
                
                total_score1 += result['scores1']
                total_score2 += result['scores2']
            
            # Average scores over repetitions
            avg_score1 = total_score1 / config.repetitions
            avg_score2 = total_score2 / config.repetitions
            
            # Store results
            strategy1_name = strategies[i].get_name()
            strategy2_name = strategies[j].get_name()
            results_matrix[(strategy1_name, strategy2_name)] = [avg_score1, avg_score2]
            
            # Update total scores
            total_scores[strategy1_name] += avg_score1
            total_scores[strategy2_name] += avg_score2
    
    # Calculate average scores (total divided by number of opponents)
    num_opponents = len(strategies) - (0 if config.include_self_play else 1)
    average_scores: Dict[str, float] = {}
    for name in strategy_names:
        average_scores[name] = total_scores[name] / num_opponents
    
    return {
        'results_matrix': results_matrix,
        'total_scores': total_scores,
        'average_scores': average_scores,
        'strategies': strategies
    }


def print_results(results: Dict[str, Any], config: TournamentConfig):
    """Print tournament results."""
    # Print results matrix
    print_results_matrix(results['results_matrix'], results['strategies'], config)
    
    # Print rankings
    print_rankings(results['average_scores'])
    
    # Print some sample analysis text
    sorted_strategies = sorted(results['average_scores'].items(), 
                             key=lambda x: x[1], reverse=True)
    print("\nSample Analysis:")
    print(f"Top strategy: {sorted_strategies[0][0]} with average score {sorted_strategies[0][1]:.2f}")
    print(f"Bottom strategy: {sorted_strategies[-1][0]} with average score {sorted_strategies[-1][1]:.2f}")
    print(f"Strategy count: {len(results['strategies'])}")


def print_results_matrix(results_matrix: Dict[Tuple[str, str], List[int]], 
                        strategies: List[Strategy], config: TournamentConfig):
    """Print the results matrix showing scores for each pairing."""
    strategy_names = [s.get_name() for s in strategies]
    num_strategies = len(strategy_names)
    
    # Print header
    print("\nResults Matrix (Average Scores):")
    print("   ", end="")
    for name in strategy_names:
        print(f"{name:>12}", end="")
    print()
    
    # Print rows
    for i, name1 in enumerate(strategy_names):
        print(f"{name1[:12]:<12}", end="")
        for j, name2 in enumerate(strategy_names):
            if i == j and not config.include_self_play:
                print(f"{'---':>12}", end="")
            else:
                score = results_matrix.get((name1, name2), [0, 0])
                print(f"{score[0]:>12.1f}", end="")
        print()


def print_rankings(average_scores: Dict[str, float]):
    """Print final rankings based on average scores."""
    # Sort strategies by average score (descending)
    sorted_strategies = sorted(average_scores.items(), 
                             key=lambda x: x[1], reverse=True)
    
    print("\nFinal Rankings:")
    print("Rank  Strategy                Average Score")
    print("-" * 40)
    for i, (name, score) in enumerate(sorted_strategies, 1):
        print(f"{i:4d}  {name:<20} {score:>12.2f}")


def export_results_to_csv(results: Dict[str, Any], config: TournamentConfig, directory: str = "."):
    """Export Results Matrix and Final Rankings to CSV files."""
    strategy_names = [s.get_name() for s in results['strategies']]
    
    # Export Results Matrix (Average Scores)
    matrix_filename = os.path.join(directory, "results_matrix.csv")
    with open(matrix_filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        
        # Write header row
        writer.writerow([""] + strategy_names)
        
        # Write data rows
        for name1 in strategy_names:
            row = [name1]
            for name2 in strategy_names:
                if name1 == name2 and not config.include_self_play:
                    row.append("---")
                else:
                    score = results['results_matrix'].get((name1, name2), [0, 0])
                    row.append(f"{score[0]:.1f}")
            writer.writerow(row)
    
    # Export Final Rankings
    rankings_filename = os.path.join(directory, "final_rankings.csv")
    with open(rankings_filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        
        # Write header
        writer.writerow(["Rank", "Strategy", "Average Score"])
        
        # Write data rows (sorted by average score descending)
        sorted_strategies = sorted(results['average_scores'].items(), 
                                 key=lambda x: x[1], reverse=True)
        for i, (name, score) in enumerate(sorted_strategies, 1):
            writer.writerow([i, name, f"{score:.2f}"])
    
    print(f"\nCSV files exported successfully:")
    print(f"  - Results Matrix: {matrix_filename}")
    print(f"  - Final Rankings: {rankings_filename}")


# We need to import the PAYOFF_MATRIX from strategies
# Since we can't directly import it due to circular imports, 
# let's define it here for use in this module
PAYOFF_MATRIX = {
    ('C', 'C'): (3, 3),
    ('C', 'D'): (0, 5),
    ('D', 'C'): (5, 0),
    ('D', 'D'): (1, 1)
}
