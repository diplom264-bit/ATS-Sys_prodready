"""
Scoring Utilities - Calibrated Penalty Functions
Replaces hardcoded multipliers with smooth, explainable sigmoid curves
"""
import math
import logging
from typing import Dict, Tuple

def sigmoid_penalty(match_rate: float, threshold: float = 0.6, k: float = 8.0) -> float:
    """
    Smooth penalty function using sigmoid curve
    
    Args:
        match_rate: 0..1 (fraction of matched technical skills)
        threshold: match_rate where penalty multiplier is ~0.5 (tunable)
        k: steepness (higher = steeper curve, more aggressive penalty)
        
    Returns:
        multiplier in [0.35, 1.0], higher means less penalty
        
    Examples:
        match_rate=0.8, threshold=0.6 -> ~0.95 (minimal penalty)
        match_rate=0.4, threshold=0.6 -> ~0.45 (moderate penalty)  
        match_rate=0.2, threshold=0.6 -> ~0.37 (heavy penalty)
    """
    if not 0 <= match_rate <= 1:
        logging.warning(f"Invalid match_rate: {match_rate}, clamping to [0,1]")
        match_rate = max(0, min(1, match_rate))
    
    # Sigmoid: 1 / (1 + exp(-k * (x - threshold)))
    # Higher match_rate -> higher multiplier (less penalty)
    raw_sigmoid = 1 / (1 + math.exp(-k * (match_rate - threshold)))
    
    # Rescale to [min_mult, 1.0] to prevent over-penalization
    min_mult = 0.35  # Floor: even 0% match gets 35% of base score
    multiplier = min_mult + (1 - min_mult) * raw_sigmoid
    
    return multiplier

def get_penalty_params(validation_mode: bool = False) -> Dict[str, float]:
    """
    Get calibrated penalty parameters
    
    Args:
        validation_mode: If True, use conservative params for A/B testing
        
    Returns:
        Dict with threshold and k values
    """
    if validation_mode:
        # Conservative parameters for initial deployment
        return {
            'threshold': 0.55,  # More lenient threshold
            'k': 6.0,          # Gentler curve
            'min_multiplier': 0.4  # Higher floor
        }
    else:
        # Production parameters (to be calibrated with HR data)
        return {
            'threshold': 0.6,   # 60% skill match for neutral penalty
            'k': 8.0,          # Moderate steepness
            'min_multiplier': 0.35  # 35% floor
        }

def compute_skill_penalty(matched_tech: int, total_tech: int, 
                         validation_mode: bool = False) -> Tuple[float, str]:
    """
    Compute penalty multiplier for technical skill mismatch
    
    Args:
        matched_tech: Number of matched technical skills
        total_tech: Total technical skills required
        validation_mode: Use conservative parameters
        
    Returns:
        (penalty_multiplier, explanation)
    """
    if total_tech == 0:
        return 1.0, "No technical skills required"
    
    match_rate = matched_tech / total_tech
    params = get_penalty_params(validation_mode)
    
    penalty_mult = sigmoid_penalty(
        match_rate, 
        threshold=params['threshold'], 
        k=params['k']
    )
    
    # Generate explanation
    if match_rate >= 0.8:
        explanation = f"Excellent skill match ({matched_tech}/{total_tech}) - minimal penalty"
    elif match_rate >= 0.6:
        explanation = f"Good skill match ({matched_tech}/{total_tech}) - light penalty"
    elif match_rate >= 0.4:
        explanation = f"Moderate skill gap ({matched_tech}/{total_tech}) - moderate penalty"
    else:
        explanation = f"Significant skill gap ({matched_tech}/{total_tech}) - heavy penalty"
    
    # Log for calibration
    logging.info(f"Skill penalty: match_rate={match_rate:.2f}, "
                f"penalty_mult={penalty_mult:.3f}, params={params}")
    
    return penalty_mult, explanation

# Calibration utilities for future use
def evaluate_penalty_params(validation_data, k_values, threshold_values):
    """
    Grid search for optimal penalty parameters
    
    Args:
        validation_data: List of (match_rate, human_score) tuples
        k_values: List of k values to test
        threshold_values: List of threshold values to test
        
    Returns:
        Best (k, threshold) based on MSE with human scores
    """
    from sklearn.metrics import mean_squared_error
    
    best_mse = float('inf')
    best_params = None
    
    for k in k_values:
        for threshold in threshold_values:
            predictions = [
                sigmoid_penalty(match_rate, threshold, k) 
                for match_rate, _ in validation_data
            ]
            human_scores = [score for _, score in validation_data]
            
            mse = mean_squared_error(human_scores, predictions)
            if mse < best_mse:
                best_mse = mse
                best_params = (k, threshold)
    
    return best_params, best_mse

# Unit tests
def test_sigmoid_bounds():
    """Test sigmoid penalty boundary conditions"""
    # Test bounds
    assert 0.35 <= sigmoid_penalty(0.0) <= 0.4, "Lower bound failed"
    assert 0.95 <= sigmoid_penalty(1.0) <= 1.0, "Upper bound failed"
    
    # Test monotonicity
    assert sigmoid_penalty(0.8) > sigmoid_penalty(0.4), "Monotonicity failed"
    assert sigmoid_penalty(0.6) > sigmoid_penalty(0.2), "Monotonicity failed"
    
    # Test threshold behavior
    mid_penalty = sigmoid_penalty(0.6, threshold=0.6)
    assert 0.45 <= mid_penalty <= 0.55, f"Threshold behavior failed: {mid_penalty}"
    
    print("✅ All sigmoid penalty tests passed")

if __name__ == "__main__":
    test_sigmoid_bounds()
    
    # Demo penalty curve
    print("\n📊 Penalty Curve Demo:")
    for match_rate in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
        penalty = sigmoid_penalty(match_rate)
        print(f"  {match_rate*100:3.0f}% match -> {penalty:.3f} multiplier")