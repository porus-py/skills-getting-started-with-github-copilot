"""
Generator Load Sharing - Asymmetric Load Detection Module

This module detects whether multiple generators/engines are sharing load 
symmetrically or asymmetrically based on a user-defined threshold.
"""

from dataclasses import dataclass
from typing import List, Dict
import statistics


@dataclass
class EngineLoad:
    """Represents the load metrics for a single engine."""
    engine_id: str
    current_load: float  # Load value (can be percentage, watts, kW, etc.)
    timestamp: float     # Timestamp of measurement


class LoadSymmetryChecker:
    """Detects symmetric vs asymmetric load distribution across engines."""
    
    def __init__(self, threshold_percent: float = 10.0):
        """
        Initialize the symmetry checker.
        
        Args:
            threshold_percent: User-defined threshold for symmetry detection (default: 10%)
                             If standard deviation exceeds this threshold, loads are asymmetric
        """
        self.threshold_percent = threshold_percent
    
    def check_symmetry(self, loads: List[EngineLoad]) -> Dict:
        """
        Check if engines are symmetrically or asymmetrically loaded.
        
        Args:
            loads: List of EngineLoad objects for all parallel engines
            
        Returns:
            Dictionary with symmetry status and analysis
        """
        if len(loads) < 2:
            return {
                "is_symmetric": True,
                "status": "SYMMETRIC",
                "reason": "Less than 2 engines to compare"
            }
        
        load_values = [load.current_load for load in loads]
        
        # Calculate average load
        average_load = statistics.mean(load_values)
        
        # Handle case where average is zero
        if average_load == 0:
            return {
                "is_symmetric": True,
                "status": "SYMMETRIC",
                "reason": "All engines have zero load"
            }
        
        # Calculate standard deviation as percentage of average
        if len(load_values) > 1:
            std_dev = statistics.stdev(load_values)
        else:
            std_dev = 0
        
        deviation_percent = (std_dev / average_load) * 100
        
        # Determine symmetry based on threshold
        is_symmetric = deviation_percent <= self.threshold_percent
        status = "SYMMETRIC" if is_symmetric else "ASYMMETRIC"
        
        return {
            "is_symmetric": is_symmetric,
            "status": status,
            "average_load": average_load,
            "standard_deviation": std_dev,
            "deviation_percent": deviation_percent,
            "threshold_percent": self.threshold_percent,
            "engines": [
                {
                    "engine_id": load.engine_id,
                    "load": load.current_load,
                    "deviation_from_avg": load.current_load - average_load
                }
                for load in loads
            ]
        }
    
    def set_threshold(self, threshold_percent: float) -> None:
        """
        Update the symmetry threshold.
        
        Args:
            threshold_percent: New threshold percentage
        """
        if threshold_percent < 0:
            raise ValueError("Threshold cannot be negative")
        self.threshold_percent = threshold_percent
    
    def get_threshold(self) -> float:
        """Get the current threshold percentage."""
        return self.threshold_percent


# Example usage
if __name__ == "__main__":
    # Initialize checker with 10% threshold
    checker = LoadSymmetryChecker(threshold_percent=10.0)
    
    print("=" * 60)
    print("GENERATOR LOAD SHARING - SYMMETRY CHECK")
    print("=" * 60)
    
    # Example 1: Symmetric load distribution
    print("\n--- Example 1: Symmetric Load Distribution ---")
    symmetric_loads = [
        EngineLoad(engine_id="Gen-1", current_load=50.5, timestamp=1234567890.0),
        EngineLoad(engine_id="Gen-2", current_load=51.2, timestamp=1234567890.0),
        EngineLoad(engine_id="Gen-3", current_load=50.8, timestamp=1234567890.0),
    ]
    
    result1 = checker.check_symmetry(symmetric_loads)
    print(f"Status: {result1['status']}")
    print(f"Average Load: {result1['average_load']:.2f}")
    print(f"Standard Deviation: {result1['standard_deviation']:.2f}")
    print(f"Deviation %: {result1['deviation_percent']:.2f}%")
    print(f"Threshold: {result1['threshold_percent']}%")
    print(f"Symmetric: {result1['is_symmetric']}")
    print("\nEngine Details:")
    for engine in result1['engines']:
        print(f"  {engine['engine_id']}: {engine['load']} (deviation: {engine['deviation_from_avg']:+.2f})")
    
    # Example 2: Asymmetric load distribution
    print("\n--- Example 2: Asymmetric Load Distribution ---")
    asymmetric_loads = [
        EngineLoad(engine_id="Gen-1", current_load=80.0, timestamp=1234567890.0),
        EngineLoad(engine_id="Gen-2", current_load=30.0, timestamp=1234567890.0),
    ]
    
    result2 = checker.check_symmetry(asymmetric_loads)
    print(f"Status: {result2['status']}")
    print(f"Average Load: {result2['average_load']:.2f}")
    print(f"Standard Deviation: {result2['standard_deviation']:.2f}")
    print(f"Deviation %: {result2['deviation_percent']:.2f}%")
    print(f"Threshold: {result2['threshold_percent']}%")
    print(f"Symmetric: {result2['is_symmetric']}")
    print("\nEngine Details:")
    for engine in result2['engines']:
        print(f"  {engine['engine_id']}: {engine['load']} (deviation: {engine['deviation_from_avg']:+.2f})")
    
    # Example 3: Custom threshold
    print("\n--- Example 3: Custom Threshold (30%) ---")
    checker.set_threshold(30.0)
    result3 = checker.check_symmetry(asymmetric_loads)
    print(f"Status: {result3['status']}")
    print(f"Deviation %: {result3['deviation_percent']:.2f}%")
    print(f"Threshold: {result3['threshold_percent']}%")
    print(f"Symmetric: {result3['is_symmetric']}")
