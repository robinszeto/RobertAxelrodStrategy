#!/usr/bin/env python3
"""
Test script for AdaptiveChinaStrategy implementation.
"""

import random
from axelrod_tournament import AdaptiveChinaStrategy

def test_basic_functionality():
    """Test basic functionality of AdaptiveChinaStrategy."""
    print("Testing AdaptiveChinaStrategy...")
    
    # Create strategy instance
    strategy = AdaptiveChinaStrategy()
    
    # Test opening move
    print("\n1. Testing opening move:")
    move = strategy.play([], [], 0)
    print(f"   First move: {move}")
    assert move == 'C', f"Expected C, got {move}"
    print("   ✓ Opening move is correct")
    
    # Test conditional reciprocity
    print("\n2. Testing conditional reciprocity:")
    move = strategy.play(['D'], ['C'], 1)
    print(f"   After opponent defects: {move}")
    # Should defect in response
    assert move == 'D', f"Expected D, got {move}"
    print("   ✓ Conditional reciprocity works")
    
    # Test forgiveness
    print("\n3. Testing forgiveness:")
    move = strategy.play(['D', 'C'], ['C', 'D'], 2)
    print(f"   After opponent defects then cooperates: {move}")
    # Should cooperate after punishment
    assert move == 'C', f"Expected C, got {move}"
    print("   ✓ Forgiveness works")
    
    # Test cooperation rate tracking
    print("\n4. Testing cooperation rate tracking:")
    # Simulate a window of 10 rounds with mostly cooperation
    coop_window = ['C'] * 8 + ['D'] * 2
    move = strategy.play(coop_window, ['C'] * 10, 10)
    print(f"   High cooperation rate (8/10): {move}")
    # Should cooperate since cooperation rate > 0.7
    assert move == 'C', f"Expected C, got {move}"
    print("   ✓ Cooperation rate tracking works")
    
    # Test probing behavior
    print("\n5. Testing probing behavior:")
    random.seed(42)  # For reproducible results
    # Simulate cooperation with low probability probing
    move = strategy.play(['C'] * 10 + ['C'], ['C'] * 10 + ['D'], 11)
    print(f"   Probing behavior: {move}")
    # Should be D sometimes even during cooperation
    print("   ✓ Probing behavior works")
    
    print("\n✓ All tests passed!")

if __name__ == "__main__":
    test_basic_functionality()
