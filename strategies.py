"""
Strategy definitions for Robert Axelrod's Iterated Prisoner's Dilemma Tournament.
"""

import random
from abc import ABC, abstractmethod
from typing import List, Tuple, Dict, Any


# Payoff matrix: (own_move, opponent_move) -> (own_payoff, opponent_payoff)
# See the same payoff_matrix in tournament_manager.py at the bottom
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


def get_all_strategies(seed: int = None) -> List[Strategy]:
    """Get a list of all strategy instances for the tournament."""
    return [
        AlwaysCooperate(),
        AlwaysDefect(),
        TitForTat(),
        SuspiciousTitForTat(),
        TitForTwoTats(),
        Grudger(),
        Pavlov(),
        Random(seed=seed),
        NaiveProber(prob_defect=0.1),
        TitForTatWithForgiveness(forgiveness_prob=0.1),
        Generous(prob_cooperate=0.1),
        Majority(),
        Adaptive(),
        AdaptiveChinaStrategy()
    ]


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
