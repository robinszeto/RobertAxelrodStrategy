# Robert Axelrod's Iterated Prisoner's Dilemma Tournament

This implementation runs a round-robin tournament of various strategies in the Iterated Prisoner's Dilemma game with configurable parameters.

## Game Rules

The Iterated Prisoner's Dilemma is played with the following payoff structure:
- (C,C) = (3, 3) - Both cooperate
- (D,D) = (1, 1) - Both defect  
- (C,D) = (0, 5) - You cooperate, opponent defects
- (D,C) = (5, 0) - You defect, opponent cooperates

Where C = Cooperate and D = Defect.

## Features

- **14 Strategy Implementations**:
  - AlwaysCooperate
  - AlwaysDefect
  - TitForTat
  - SuspiciousTitForTat
  - TitForTwoTats
  - Grudger
  - Pavlov (Win-Stay, Lose-Shift)
  - Random
  - NaiveProber
  - TitForTatWithForgiveness
  - Generous
  - Majority
  - Adaptive
  - AdaptiveChinaStrategy

- **Configurable Tournament Parameters**:
  - Round count per game (default: 200, configurable)
  - Number of repetitions per pairing (default: 1, configurable)
  - Self-play inclusion (default: enabled)
  - Random seed for reproducibility

- **Comprehensive Output**:
  - Detailed results matrix showing scores for each pairing
  - Final rankings based on average scores
  - Sample analysis text

## Usage

```bash
# Run classic tournament (default set, 200 rounds, 10 repetitions)
python axelrod-tournament.py

# Run extended tournament (500 rounds, 20 repetitions)
python axelrod-tournament.py --config extended

# Run custom tournament
python axelrod-tournament.py --config custom --rounds 100 --repetitions 3

# Run with specific seed for reproducibility
python axelrod-tournament.py --seed 42

# Show help
python axelrod-tournament.py --help

# Print strategy template for creating new strategies
python axelrod-tournament.py --template
```

## Implementation Details

### Core Components

1. **Strategy Base Class**: Abstract base class defining the interface for all strategies
2. **Game Engine**: Manages individual matches between two strategies  
3. **Tournament Engine**: Runs complete round-robin tournaments with configurable parameters
   - In a round-robin tournament with 14 strategies, there are 91 unique strategy pairs
   - Each pair plays against each other in a specified number of repetitions
4. **CLI Interface**: Menu system for different tournament types

### Modular Structure

The application has been refactored into separate modules for better organization:

- **axelrod-tournament.py**: Main entry point and CLI interface
- **strategies.py**: Contains all 14 strategy implementations 
- **config.py**: Handles tournament configuration using dataclasses
- **tournament_manager.py**: Manages tournament logic and results processing

### Strategy Implementations

Each strategy implements the `play()` method that takes:
- `opponent_history`: List of opponent's moves so far
- `own_history`: List of own moves so far  
- `round_index`: Current round number (0-based)

The method returns either 'C' for cooperate or 'D' for defect.

- **AlwaysCooperate**: Always cooperates, regardless of opponent's actions.
- **AlwaysDefect**: Always defects, regardless of opponent's actions.
- **TitForTat**: Starts with cooperate, then copies opponent's last move. 
- **SuspiciousTitForTat**: Starts with defect, then copies opponent's last move.
- **TitForTwoTats**: Defects only after opponent defects twice in a row.
- **Grudger**: Cooperates until opponent defects, then always defects.
- **Pavlov (Win-Stay, Lose-Shift)**: Repeats last move if it was successful, changes otherwise.
- **Random**: Randomly chooses between cooperate and defect.
- **NaiveProber**: Cooperates most of the time, but occasionally defects (with small probability).
- **TitForTatWithForgiveness**: Tit-for-Tat with occasional forgiveness of defection.
- **Generous**: Tit-for-Tat with a generous nature - sometimes cooperates even when opponent defects.
- **Majority**: Chooses the move that the opponent has used most frequently.
- **Adaptive**: Adapts strategy based on opponent's behavior.
- **AdaptiveChinaStrategy**: Implements a sophisticated strategy based on Robert Axelrod's principles with:
  - Opening posture: "Nice, predictable" start with C
  - Conditional reciprocity: Fast retaliation against exploitation
  - Forgiveness to avoid deadlocks
  - Probing and gray-zone pressure at low escalatory cost
  - Memory and reputation weighting (cooperation rate over last 10-20 rounds)
  - Capability-adjusted payoffs
  - Domain layering (soft defections that can be reverted quickly)

### Reproducibility

All tournaments support reproducible results through the `--seed` parameter. When a seed is provided, the random number generator will produce the same sequence of random moves across multiple runs.

## Example Output

```
Results Matrix (Average Scores):
   AlwaysCooperateAlwaysDefect   TitForTatSuspiciousTitForTatTitForTwoTats     Grudger      Pavlov      Random NaiveProberTitForTatWithForgiveness    Generous    Majority    Adaptive
AlwaysCooper       600.0         0.0       600.0       597.0       600.0       600.0       600.0       339.0       540.0       600.0       600.0       600.0       600.0
AlwaysDefect      1000.0       200.0       204.0       200.0       208.0       204.0       600.0       604.0       204.0       300.0       300.0       204.0       204.0
...

Final Rankings:
Rank  Strategy                Average Score
----------------------------------------
   1  Majority                  1095.15
   2  TitForTwoTats             1090.46
   3  Generous                  1089.92
   ...
```

## Interpreting the Results Matrix

The Results Matrix shows the average scores for each strategy when playing against every other strategy in the tournament. 

### Structure:
- **Rows** represent the strategy that is playing (first player)
- **Columns** represent the opponent strategy (second player)  
- **Each cell (i,j)** contains the average score that Strategy i receives when playing against Strategy j

### How to Read:
1. **Diagonal values**: When a strategy plays against itself (e.g., TitForTat vs TitForTat), both players get the same score
2. **Off-diagonal values**: Scores when one strategy plays against another
3. **High scores** indicate that the row strategy performs well against the column strategy
4. **Low scores** indicate vulnerability or weakness against that opponent

### Example:
Looking at the matrix:
```
,AlwaysCooperate,AlwaysDefect,TitForTat,...
AlwaysCooperate,600.0,0.0,600.0,...
AlwaysDefect,1000.0,200.0,204.0,...
```

- When **AlwaysCooperate** plays against **AlwaysDefect**: AlwaysCooperate gets 0.0 points, AlwaysDefect gets 1000.0 points
- When **AlwaysDefect** plays against **TitForTat**: AlwaysDefect gets 200.0 points, TitForTat gets 1000.0 points
- When **TitForTat** plays against **TitForTat**: Both get 600.0 points (since both cooperate)

This matrix provides a complete picture of strategic interactions and helps identify which strategies are most robust across different opponent types.

## Relationship Between Results Matrix and Final Rankings

The **Final Rankings** are derived directly from the **Results Matrix**:

1. **Calculation Process**:
   - For each strategy, sum up all the scores it receives from playing against every other strategy
   - Divide by the number of opponents to get the average score
   - This average score becomes the basis for ranking

2. **Example**:
   - If a strategy plays 13 games (against 13 opponents) and gets total scores of 8000 points
   - The average score would be 8000 ÷ 13 ≈ 615.38 points
   - This average determines the strategy's position in the final rankings

3. **What This Shows**:
   - The Final Rankings represent overall performance across all opponents
   - Strategies that perform consistently well against many different types of opponents will rank higher
   - A strategy might do very well against some opponents but poorly against others, which would be reflected in both the matrix and final ranking
   - The Results Matrix provides the granular data, while Final Rankings provide a high-level summary of overall performance

## Requirements

This implementation uses only the Python standard library and has no external dependencies.

## Random Seed Usage

By default, the tournament runs with random behavior. To achieve reproducible results, users can specify a seed using the `--seed` command-line argument. When a seed is provided, the random number generator will produce the same sequence of random moves across multiple runs, ensuring consistent tournament outcomes.

## License

MIT
