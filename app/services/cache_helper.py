"""
Cache Helper - Minimal caching enhancement for existing system
"""
import json
import hashlib
from pathlib import Path
from typing import Optional, Any
import time

class SimpleCache:
    """Simple file-based cache for existing system"""
    
    def __init__(self, cache_dir: str = "cache", ttl_hours: int = 24):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.ttl_seconds = ttl_hours * 3600
    
    def get(self, key: str) -> Optional[Any]:
        """Get cached value"""
        cache_file = self.cache_dir / f"{self._hash_key(key)}.json"
        
        if not cache_file.exists():
            return None
        
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Check TTL
            if time.time() - data['timestamp'] > self.ttl_seconds:
                cache_file.unlink()  # Remove expired
                return None
            
            return data['value']
        except:
            return None
    
    def set(self, key: str, value: Any):
        """Set cached value"""
        cache_file = self.cache_dir / f"{self._hash_key(key)}.json"
        
        try:
            data = {
                'value': value,
                'timestamp': time.time()
            }
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
        except:
            pass  # Silent fail for non-critical feature
    
    def _hash_key(self, key: str) -> str:
        """Generate hash for cache key"""
        return hashlib.md5(key.encode()).hexdigest()
    
    def clear_expired(self):
        """Clear expired cache entries"""
        try:
            for cache_file in self.cache_dir.glob("*.json"):
                try:
                    with open(cache_file, 'r') as f:
                        data = json.load(f)
                    
                    if time.time() - data['timestamp'] > self.ttl_seconds:
                        cache_file.unlink()
                except:
                    continue
        except:
            pass

# Global cache instance
_cache = SimpleCache()

def get_cached(key: str) -> Optional[Any]:
    """Global function to get cached value"""
    return _cache.get(key)

def set_cached(key: str, value: Any):
    """Global function to set cached value"""
    _cache.set(key, value)

def clear_expired_cache():
    """Global function to clear expired cache"""
    _cache.clear_expired()