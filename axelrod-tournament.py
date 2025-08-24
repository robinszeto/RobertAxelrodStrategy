#!/usr/bin/env python3
"""
Robert Axelrod's Iterated Prisoner's Dilemma Tournament

This implementation runs a round-robin tournament of various strategies
in the Iterated Prisoner's Dilemma game with configurable parameters.

Payoff Structure:
- (C,C) = (3, 3)
- (D,D) = (1, 1) 
- (C,D) = (0, 5)
- (D,C) = (5, 0)

Usage:
    python axelrod-tournament.py

Example run instructions:
    python axelrod-tournament.py
    python axelrod-tournament.py --help
"""

import random
from abc import ABC, abstractmethod
from typing import List, Tuple, Dict, Any
import argparse
import csv


# Payoff matrix: (own_move, opponent_move) -> (own_payoff, opponent_payoff)
PAYOFF_MATRIX = {
    ('C', 'C'): (3, 3),
    ('C', 'D'): (0, 5),
    ('D', 'C'): (5, 0),
    ('D', 'D'): (1, 1)
}


class Strategy(ABC):
    """Abstract base class for all strategies in the IPD tournament."""
    
    def __init__(self, name: str = None):
        self.name = name or self.__class__.__name__
    
    @abstractmethod
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        """Determine the next move based on history and current round.
        
        Args:
            opponent_history: List of opponent's moves so far
            own_history: List of own moves so far  
            round_index: Current round number (0-based)
            
        Returns:
            'C' for cooperate or 'D' for defect
        """
        pass
    
    def get_name(self) -> str:
        """Get the name of this strategy."""
        return self.name


class AlwaysCooperate(Strategy):
    """Always cooperates."""
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        return 'C'


class AlwaysDefect(Strategy):
    """Always defects."""
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        return 'D'


class TitForTat(Strategy):
    """Starts with cooperate, then copies opponent's last move."""
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        if round_index == 0:
            return 'C'
        return opponent_history[-1]


class SuspiciousTitForTat(Strategy):
    """Starts with defect, then copies opponent's last move."""
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        if round_index == 0:
            return 'D'
        return opponent_history[-1]


class TitForTwoTats(Strategy):
    """Defects only after opponent defects twice in a row."""
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        if round_index < 2:
            return 'C'
        if opponent_history[-1] == 'D' and opponent_history[-2] == 'D':
            return 'D'
        return 'C'


class Grudger(Strategy):
    """Cooperates until opponent defects, then always defects."""
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        if 'D' in opponent_history:
            return 'D'
        return 'C'


class Pavlov(Strategy):
    """Win-Stay, Lose-Shift: repeats last move if it was successful, changes otherwise."""
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        if round_index == 0:
            return 'C'
        
        # Get the last round's moves
        own_last = own_history[-1]
        opponent_last = opponent_history[-1]
        
        # Calculate payoff for last round
        payoff_own, payoff_opponent = PAYOFF_MATRIX[(own_last, opponent_last)]
        
        # If we got a good payoff (3 or 5), stay with our last move
        if payoff_own >= 3:
            return own_last
        else:
            # Otherwise, switch our move
            return 'D' if own_last == 'C' else 'C'


class Random(Strategy):
    """Randomly chooses between cooperate and defect."""
    
    def __init__(self, name: str = None, seed: int = None):
        super().__init__(name)
        self.rng = random.Random(seed)
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        return self.rng.choice(['C', 'D'])


class NaiveProber(Strategy):
    """Cooperates most of the time, but occasionally defects (with small probability)."""
    
    def __init__(self, name: str = None, prob_defect: float = 0.1):
        super().__init__(name)
        self.prob_defect = prob_defect
        self.rng = random.Random()
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        if round_index == 0:
            return 'C'
        if self.rng.random() < self.prob_defect:
            return 'D'
        return opponent_history[-1]


class TitForTatWithForgiveness(Strategy):
    """Tit-for-Tat with occasional forgiveness of defection."""
    
    def __init__(self, name: str = None, forgiveness_prob: float = 0.1):
        super().__init__(name)
        self.forgiveness_prob = forgiveness_prob
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        if round_index == 0:
            return 'C'
        
        # If opponent defected, sometimes forgive
        if opponent_history[-1] == 'D' and random.random() < self.forgiveness_prob:
            return 'C'
        
        return opponent_history[-1]


class Generous(Strategy):
    """Tit-for-Tat with a generous nature - sometimes cooperates even when opponent defects."""
    
    def __init__(self, name: str = None, prob_cooperate: float = 0.1):
        super().__init__(name)
        self.prob_cooperate = prob_cooperate
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        if round_index == 0:
            return 'C'
        
        # If opponent cooperated, copy
        if opponent_history[-1] == 'C':
            return 'C'
        else:
            # If opponent defected, sometimes cooperate anyway
            if random.random() < self.prob_cooperate:
                return 'C'
            return 'D'


class Majority(Strategy):
    """Chooses the move that the opponent has used most frequently."""
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        if not opponent_history:
            return 'C'
        
        # Count defections vs cooperations
        defections = opponent_history.count('D')
        cooperations = opponent_history.count('C')
        
        if defections > cooperations:
            return 'D'
        elif cooperations > defections:
            return 'C'
        else:
            # If equal, default to cooperate
            return 'C'


class AdaptiveChinaStrategy(Strategy):
    """Adaptive China Strategy based on Robert Axelrod's principles.
    
    Features:
    - Opening posture: "Nice, predictable" start with C
    - Conditional reciprocity: Fast retaliation against exploitation
    - Forgiveness to avoid deadlocks
    - Probing and gray-zone pressure at low escalatory cost
    - Memory and reputation weighting (cooperation rate over last 10-20 rounds)
    - Capability-adjusted payoffs
    - Domain layering (soft defections)
    """
    
    def __init__(self, name: str = None, window_size: int = 20, 
                 punishment_limit: int = 3, probing_prob: float = 0.05):
        super().__init__(name)
        self.window_size = window_size
        self.punishment_limit = punishment_limit
        self.probing_prob = probing_prob
        self.punishment_count = 0
        self.cooperation_window = []
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        # Opening posture: Nice, predictable start
        if round_index == 0:
            self.punishment_count = 0
            self.cooperation_window = []
            return 'C'
        
        # Update cooperation window (keep only last window_size rounds)
        self.cooperation_window.append(opponent_history[-1])
        if len(self.cooperation_window) > self.window_size:
            self.cooperation_window.pop(0)
        
        # Calculate cooperation rate over the window
        if len(self.cooperation_window) > 0:
            cooperation_rate = self.cooperation_window.count('C') / len(self.cooperation_window)
        else:
            cooperation_rate = 1.0  # Default to cooperative if no history
        
        # Probing behavior: Low probability of defection even amid cooperation
        if random.random() < self.probing_prob and opponent_history[-1] == 'C':
            return 'D'
        
        # Conditional reciprocity: Fast retaliation against exploitation
        if opponent_history[-1] == 'D':
            self.punishment_count += 1
            # Punish for a limited time, then forgive
            if self.punishment_count <= self.punishment_limit:
                return 'D'
            else:
                # After punishment limit, check if opponent has returned to cooperation
                if len(opponent_history) > 0 and opponent_history[-1] == 'C':
                    self.punishment_count = 0
                    return 'C'
                else:
                    # If opponent still defecting, continue defecting
                    return 'D'
        else:
            # Opponent cooperated - reset punishment counter
            self.punishment_count = 0
            
            # If cooperation rate is high, bias toward cooperation
            if cooperation_rate > 0.7:
                return 'C'
            # If cooperation rate is low, bias toward defection
            elif cooperation_rate < 0.3:
                return 'D'
            else:
                # Moderate cooperation rate - default to Tit-for-Tat
                return opponent_history[-1]


class Adaptive(Strategy):
    """Adapts strategy based on opponent's behavior."""
    
    def play(self, opponent_history: List[str], own_history: List[str], 
             round_index: int) -> str:
        if round_index == 0:
            return 'C'
        
        # If opponent has mostly cooperated, cooperate
        if len(opponent_history) > 0:
            cooperation_rate = opponent_history.count('C') / len(opponent_history)
            if cooperation_rate > 0.7:
                return 'C'
            elif cooperation_rate < 0.3:
                return 'D'
        
        # Default to Tit-for-Tat
        return opponent_history[-1]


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


class TournamentConfig:
    """Configuration for tournament parameters."""
    
    def __init__(self, rounds: int = 200, repetitions: int = 1, 
                 include_self_play: bool = True, seed: int = None):
        self.rounds = rounds
        self.repetitions = repetitions
        self.include_self_play = include_self_play
        self.seed = seed


class Tournament:
    """Manages a complete tournament of strategies."""
    
    def __init__(self, strategies: List[Strategy], config: TournamentConfig):
        self.strategies = strategies
        self.config = config
        self.results_matrix: Dict[Tuple[str, str], List[int]] = {}
        self.total_scores: Dict[str, int] = {}
        self.average_scores: Dict[str, float] = {}
    
    def run_tournament(self) -> Dict[str, Any]:
        """Run the tournament and return results."""
        # Initialize results
        strategy_names = [s.get_name() for s in self.strategies]
        self.results_matrix = {}
        self.total_scores = {name: 0 for name in strategy_names}
        
        # Run all pairings
        num_strategies = len(self.strategies)
        
        for i in range(num_strategies):
            for j in range(num_strategies if self.config.include_self_play else num_strategies - 1):
                if not self.config.include_self_play and i == j:
                    continue
                
                # Run repetitions
                total_score1 = 0
                total_score2 = 0
                
                for rep in range(self.config.repetitions):
                    # Set seed if specified
                    if self.config.seed is not None:
                        random.seed(self.config.seed + rep)
                    
                    game = Game(self.strategies[i], self.strategies[j], self.config.rounds)
                    result = game.play_game()
                    
                    total_score1 += result['scores1']
                    total_score2 += result['scores2']
                
                # Average scores over repetitions
                avg_score1 = total_score1 / self.config.repetitions
                avg_score2 = total_score2 / self.config.repetitions
                
                # Store results
                strategy1_name = self.strategies[i].get_name()
                strategy2_name = self.strategies[j].get_name()
                self.results_matrix[(strategy1_name, strategy2_name)] = [avg_score1, avg_score2]
                
                # Update total scores
                self.total_scores[strategy1_name] += avg_score1
                self.total_scores[strategy2_name] += avg_score2
        
        # Calculate average scores (total divided by number of opponents)
        num_opponents = len(self.strategies) - (0 if self.config.include_self_play else 1)
        for name in strategy_names:
            self.average_scores[name] = self.total_scores[name] / num_opponents
        
        return {
            'results_matrix': self.results_matrix,
            'total_scores': self.total_scores,
            'average_scores': self.average_scores
        }
    
    def print_results_matrix(self):
        """Print the results matrix showing scores for each pairing."""
        strategy_names = [s.get_name() for s in self.strategies]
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
                if i == j and not self.config.include_self_play:
                    print(f"{'---':>12}", end="")
                else:
                    score = self.results_matrix.get((name1, name2), [0, 0])
                    print(f"{score[0]:>12.1f}", end="")
            print()
    
    def print_rankings(self):
        """Print final rankings based on average scores."""
        # Sort strategies by average score (descending)
        sorted_strategies = sorted(self.average_scores.items(), 
                                 key=lambda x: x[1], reverse=True)
        
        print("\nFinal Rankings:")
        print("Rank  Strategy                Average Score")
        print("-" * 40)
        for i, (name, score) in enumerate(sorted_strategies, 1):
            print(f"{i:4d}  {name:<20} {score:>12.2f}")
    
    def export_results_to_csv(self, directory: str = "."):
        """Export Results Matrix and Final Rankings to CSV files."""
        import os
        
        strategy_names = [s.get_name() for s in self.strategies]
        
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
                    if name1 == name2 and not self.config.include_self_play:
                        row.append("---")
                    else:
                        score = self.results_matrix.get((name1, name2), [0, 0])
                        row.append(f"{score[0]:.1f}")
                writer.writerow(row)
        
        # Export Final Rankings
        rankings_filename = os.path.join(directory, "final_rankings.csv")
        with open(rankings_filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            writer.writerow(["Rank", "Strategy", "Average Score"])
            
            # Write data rows (sorted by average score descending)
            sorted_strategies = sorted(self.average_scores.items(), 
                                     key=lambda x: x[1], reverse=True)
            for i, (name, score) in enumerate(sorted_strategies, 1):
                writer.writerow([i, name, f"{score:.2f}"])
        
        print(f"\nCSV files exported successfully:")
        print(f"  - Results Matrix: {matrix_filename}")
        print(f"  - Final Rankings: {rankings_filename}")


def print_strategy_template():
    """Print a template for creating new strategies."""
    print("\nStrategy Template:")
    print("=" * 50)
    print("class MyNewStrategy(Strategy):")
    print("    def play(self, opponent_history, own_history, round_index):")
    print("        # Your strategy logic here")
    print("        # opponent_history: list of opponent's moves so far")
    print("        # own_history: list of your moves so far")
    print("        # round_index: current round (0-based)")
    print("        # Return 'C' for cooperate or 'D' for defect")
    print("        pass")
    print("=" * 50)


def run_axelrod_tournament(config: TournamentConfig, verbose: bool = True) -> Dict[str, Any]:
    """Run the Axelrod tournament with given configuration."""
    
    # Define all strategies
    strategies = [
        AlwaysCooperate(),
        AlwaysDefect(),
        TitForTat(),
        SuspiciousTitForTat(),
        TitForTwoTats(),
        Grudger(),
        Pavlov(),
        Random(seed=config.seed),
        NaiveProber(prob_defect=0.1),
        TitForTatWithForgiveness(forgiveness_prob=0.1),
        Generous(prob_cooperate=0.1),
        Majority(),
        Adaptive(),
        AdaptiveChinaStrategy()
    ]
    
    # Create and run tournament
    tournament = Tournament(strategies, config)
    results = tournament.run_tournament()
    
    if verbose:
        # Print results
        tournament.print_results_matrix()
        tournament.print_rankings()
        
        # Print some sample analysis text
        print("\nSample Analysis:")
        sorted_strategies = sorted(results['average_scores'].items(), 
                                 key=lambda x: x[1], reverse=True)
        print(f"Top strategy: {sorted_strategies[0][0]} with average score {sorted_strategies[0][1]:.2f}")
        print(f"Bottom strategy: {sorted_strategies[-1][0]} with average score {sorted_strategies[-1][1]:.2f}")
        print(f"Strategy count: {len(strategies)}")
    
    # Return the tournament object for CSV export
    return results, tournament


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
        config = TournamentConfig(
            rounds=200,
            repetitions=10,
            include_self_play=True,
            seed=args.seed
        )
    elif args.config == 'extended':
        config = TournamentConfig(
            rounds=500,
            repetitions=20,
            include_self_play=True,
            seed=args.seed
        )
    else:  # custom
        config = TournamentConfig(
            rounds=args.rounds,
            repetitions=args.repetitions,
            include_self_play=not args.no_self_play,
            seed=args.seed
        )
    
    # Define all strategies (needed for CSV export)
    strategies = [
        AlwaysCooperate(),
        AlwaysDefect(),
        TitForTat(),
        SuspiciousTitForTat(),
        TitForTwoTats(),
        Grudger(),
        Pavlov(),
        Random(seed=config.seed),
        NaiveProber(prob_defect=0.1),
        TitForTatWithForgiveness(forgiveness_prob=0.1),
        Generous(prob_cooperate=0.1),
        Majority(),
        Adaptive(),
        AdaptiveChinaStrategy()
    ]
    
    # Run tournament
    results, tournament = run_axelrod_tournament(config)
    
    # Export results to CSV files
    tournament.export_results_to_csv()
    
    print("\nTournament completed!")


if __name__ == "__main__":
    main()
