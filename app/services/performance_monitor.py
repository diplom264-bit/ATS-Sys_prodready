"""
Performance Monitor - Minimal enhancement to existing system
"""
import time
import json
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime

class PerformanceMonitor:
    """Lightweight performance monitoring for existing system"""
    
    def __init__(self):
        self.metrics_file = Path("performance_metrics.json")
        self.session_start = time.time()
        
    def log_analysis(self, operation: str, duration: float, success: bool = True):
        """Log analysis performance"""
        metrics = self._load_metrics()
        
        if operation not in metrics:
            metrics[operation] = {
                'count': 0,
                'total_time': 0,
                'avg_time': 0,
                'success_rate': 0,
                'failures': 0
            }
        
        metrics[operation]['count'] += 1
        metrics[operation]['total_time'] += duration
        metrics[operation]['avg_time'] = metrics[operation]['total_time'] / metrics[operation]['count']
        
        if not success:
            metrics[operation]['failures'] += 1
        
        metrics[operation]['success_rate'] = (
            (metrics[operation]['count'] - metrics[operation]['failures']) / 
            metrics[operation]['count']
        )
        
        self._save_metrics(metrics)
    
    def get_stats(self) -> Dict:
        """Get current performance statistics"""
        metrics = self._load_metrics()
        return {
            'session_uptime': time.time() - self.session_start,
            'operations': metrics,
            'timestamp': datetime.now().isoformat()
        }
    
    def _load_metrics(self) -> Dict:
        """Load metrics from file"""
        if self.metrics_file.exists():
            try:
                with open(self.metrics_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {}
    
    def _save_metrics(self, metrics: Dict):
        """Save metrics to file"""
        try:
            with open(self.metrics_file, 'w') as f:
                json.dump(metrics, f, indent=2)
        except:
            pass  # Silent fail for non-critical feature

# Global instance
_monitor = PerformanceMonitor()

def log_performance(operation: str, duration: float, success: bool = True):
    """Global function to log performance"""
    _monitor.log_analysis(operation, duration, success)

def get_performance_stats() -> Dict:
    """Global function to get stats"""
    return _monitor.get_stats()