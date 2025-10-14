"""
Configuration settings for the Spam Detection System
"""
from typing import Dict, Any


class Config:
    """
    Configuration class for the spam detection system.
    Adjust these values based on your requirements.
    """
    
    # Bloom Filter Configuration
    BLOOM_FILTER_CONFIG = {
        "expected_items": 1_000_000,      # Expected number of spam emails
        "false_positive_rate": 0.01,      # 1% false positive rate
    }
    
    # Email Stream Configuration
    STREAM_CONFIG = {
        "spam_ratio": 0.3,                # 30% spam in simulated stream
        "delay_seconds": 0.1,             # Delay between emails in stream
    }
    
    # Dataset Generation
    DATASET_CONFIG = {
        "initial_blacklist_size": 10_000, # Initial spam emails to load
        "blacklist_file": "spam_blacklist.txt",
    }
    
    # API Configuration
    API_CONFIG = {
        "host": "0.0.0.0",
        "port": 8000,
        "reload": False,                  # Set to True for development
        "log_level": "info",
    }
    
    # Performance Thresholds
    PERFORMANCE_CONFIG = {
        "max_lookup_time_ms": 1.0,        # Warning if lookup takes longer
        "max_fp_rate": 0.02,              # Warning if FP rate exceeds this
    }
    
    @classmethod
    def get_bloom_config(cls) -> Dict[str, Any]:
        """Get Bloom Filter configuration"""
        return cls.BLOOM_FILTER_CONFIG
    
    @classmethod
    def get_stream_config(cls) -> Dict[str, Any]:
        """Get stream configuration"""
        return cls.STREAM_CONFIG
    
    @classmethod
    def get_dataset_config(cls) -> Dict[str, Any]:
        """Get dataset configuration"""
        return cls.DATASET_CONFIG
    
    @classmethod
    def get_api_config(cls) -> Dict[str, Any]:
        """Get API configuration"""
        return cls.API_CONFIG
    
    @classmethod
    def get_performance_config(cls) -> Dict[str, Any]:
        """Get performance configuration"""
        return cls.PERFORMANCE_CONFIG


# Presets for different use cases
class Presets:
    """
    Predefined configurations for different scenarios.
    """
    
    # High precision: Lower false positive rate, more memory
    HIGH_PRECISION = {
        "expected_items": 1_000_000,
        "false_positive_rate": 0.001,  # 0.1% FP rate
    }
    
    # Balanced: Good balance between memory and accuracy
    BALANCED = {
        "expected_items": 1_000_000,
        "false_positive_rate": 0.01,   # 1% FP rate
    }
    
    # Memory efficient: Higher FP rate, less memory
    MEMORY_EFFICIENT = {
        "expected_items": 1_000_000,
        "false_positive_rate": 0.05,   # 5% FP rate
    }
    
    # Small scale: For testing or small deployments
    SMALL_SCALE = {
        "expected_items": 10_000,
        "false_positive_rate": 0.01,
    }
    
    # Large scale: For production with millions of emails
    LARGE_SCALE = {
        "expected_items": 10_000_000,
        "false_positive_rate": 0.01,
    }


if __name__ == "__main__":
    print("=== Configuration Overview ===\n")
    
    print("Default Configuration:")
    print(f"  Bloom Filter: {Config.get_bloom_config()}")
    print(f"  Stream: {Config.get_stream_config()}")
    print(f"  Dataset: {Config.get_dataset_config()}")
    print(f"  API: {Config.get_api_config()}")
    print(f"  Performance: {Config.get_performance_config()}")
    
    print("\n\nAvailable Presets:")
    print(f"  High Precision: {Presets.HIGH_PRECISION}")
    print(f"  Balanced: {Presets.BALANCED}")
    print(f"  Memory Efficient: {Presets.MEMORY_EFFICIENT}")
    print(f"  Small Scale: {Presets.SMALL_SCALE}")
    print(f"  Large Scale: {Presets.LARGE_SCALE}")
