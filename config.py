"""
Configuration management for Robert Axelrod's Iterated Prisoner's Dilemma Tournament.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class TournamentConfig:
    """Configuration for tournament parameters."""
    
    rounds: int = 200
    repetitions: int = 1
    include_self_play: bool = True
    seed: Optional[int] = None
    
    @classmethod
    def classic(cls) -> 'TournamentConfig':
        """Create a classic tournament configuration."""
        return cls(
            rounds=200,
            repetitions=10,
            include_self_play=True,
            seed=None
        )
    
    @classmethod
    def extended(cls) -> 'TournamentConfig':
        """Create an extended tournament configuration."""
        return cls(
            rounds=500,
            repetitions=20,
            include_self_play=True,
            seed=None
        )
