"""
Performance Comparison: Bloom Filter vs Traditional Methods
Compare memory usage and lookup times
"""
import time
import sys
from typing import List, Dict
import matplotlib.pyplot as plt

from bloom_filter import BloomFilter
from email_stream import SpamDatasetGenerator


class PerformanceComparison:
    """
    Compare Bloom Filter performance with traditional methods.
    """
    
    @staticmethod
    def measure_memory(obj) -> int:
        """
        Measure memory usage of an object in bytes.
        """
        return sys.getsizeof(obj)
    
    @staticmethod
    def test_bloom_filter(spam_list: List[str], test_emails: List[str]) -> Dict:
        """
        Test Bloom Filter performance.
        """
        print("\n📊 Testing Bloom Filter...")
        
        # Create and populate Bloom Filter
        start_time = time.time()
        bf = BloomFilter(expected_items=len(spam_list), false_positive_rate=0.01)
        bf.add_batch(spam_list)
        load_time = time.time() - start_time
        
        # Measure memory
        stats = bf.get_stats()
        memory_kb = stats['size_kb']
        
        # Test lookups
        start_time = time.perf_counter()
        for email in test_emails:
            bf.contains(email)
        lookup_time = (time.perf_counter() - start_time) * 1000  # ms
        
        avg_lookup = lookup_time / len(test_emails)
        
        print(f"  ✓ Load time: {load_time:.3f} seconds")
        print(f"  ✓ Memory usage: {memory_kb:.2f} KB")
        print(f"  ✓ Avg lookup time: {avg_lookup:.6f} ms")
        print(f"  ✓ False positive rate: {stats['actual_fp_rate']*100:.2f}%")
        
        return {
            "name": "Bloom Filter",
            "load_time": load_time,
            "memory_kb": memory_kb,
            "avg_lookup_ms": avg_lookup,
            "total_lookup_ms": lookup_time,
            "fp_rate": stats['actual_fp_rate']
        }
    
    @staticmethod
    def test_python_set(spam_list: List[str], test_emails: List[str]) -> Dict:
        """
        Test Python set performance.
        """
        print("\n📊 Testing Python Set...")
        
        # Create and populate set
        start_time = time.time()
        spam_set = set(spam_list)
        load_time = time.time() - start_time
        
        # Measure memory
        memory_bytes = sys.getsizeof(spam_set)
        # Add memory for strings
        for item in spam_set:
            memory_bytes += sys.getsizeof(item)
        memory_kb = memory_bytes / 1024
        
        # Test lookups
        start_time = time.perf_counter()
        for email in test_emails:
            email in spam_set
        lookup_time = (time.perf_counter() - start_time) * 1000  # ms
        
        avg_lookup = lookup_time / len(test_emails)
        
        print(f"  ✓ Load time: {load_time:.3f} seconds")
        print(f"  ✓ Memory usage: {memory_kb:.2f} KB")
        print(f"  ✓ Avg lookup time: {avg_lookup:.6f} ms")
        print(f"  ✓ False positive rate: 0.00% (exact)")
        
        return {
            "name": "Python Set",
            "load_time": load_time,
            "memory_kb": memory_kb,
            "avg_lookup_ms": avg_lookup,
            "total_lookup_ms": lookup_time,
            "fp_rate": 0.0
        }
    
    @staticmethod
    def test_python_list(spam_list: List[str], test_emails: List[str]) -> Dict:
        """
        Test Python list performance (worst case).
        """
        print("\n📊 Testing Python List...")
        
        # Create list
        start_time = time.time()
        spam_list_copy = list(spam_list)
        load_time = time.time() - start_time
        
        # Measure memory
        memory_bytes = sys.getsizeof(spam_list_copy)
        for item in spam_list_copy:
            memory_bytes += sys.getsizeof(item)
        memory_kb = memory_bytes / 1024
        
        # Test lookups
        start_time = time.perf_counter()
        for email in test_emails:
            email in spam_list_copy
        lookup_time = (time.perf_counter() - start_time) * 1000  # ms
        
        avg_lookup = lookup_time / len(test_emails)
        
        print(f"  ✓ Load time: {load_time:.3f} seconds")
        print(f"  ✓ Memory usage: {memory_kb:.2f} KB")
        print(f"  ✓ Avg lookup time: {avg_lookup:.6f} ms")
        print(f"  ✓ False positive rate: 0.00% (exact)")
        
        return {
            "name": "Python List",
            "load_time": load_time,
            "memory_kb": memory_kb,
            "avg_lookup_ms": avg_lookup,
            "total_lookup_ms": lookup_time,
            "fp_rate": 0.0
        }
    
    @staticmethod
    def run_comparison(spam_count: int = 100_000, test_count: int = 10_000):
        """
        Run comprehensive performance comparison.
        """
        print("="*70)
        print("PERFORMANCE COMPARISON: Bloom Filter vs Traditional Methods".center(70))
        print("="*70)
        
        print(f"\nGenerating dataset:")
        print(f"  Spam blacklist size: {spam_count:,}")
        print(f"  Test emails: {test_count:,}")
        
        # Generate datasets
        spam_list = SpamDatasetGenerator.generate_spam_list(spam_count)
        test_emails = SpamDatasetGenerator.generate_spam_list(test_count)
        
        print(f"\n✓ Dataset generated")
        
        # Run tests
        results = []
        results.append(PerformanceComparison.test_bloom_filter(spam_list, test_emails))
        results.append(PerformanceComparison.test_python_set(spam_list, test_emails))
        results.append(PerformanceComparison.test_python_list(spam_list, test_emails))
        
        # Print comparison
        print("\n" + "="*70)
        print("COMPARISON SUMMARY".center(70))
        print("="*70)
        
        print(f"\n{'Method':<20} {'Memory (KB)':<15} {'Avg Lookup (ms)':<20} {'Speedup':<15}")
        print("-"*70)
        
        baseline_lookup = results[0]['avg_lookup_ms']
        
        for result in results:
            speedup = baseline_lookup / result['avg_lookup_ms'] if result['avg_lookup_ms'] > 0 else 0
            print(f"{result['name']:<20} {result['memory_kb']:>10,.2f}     "
                  f"{result['avg_lookup_ms']:>12.6f}        {speedup:>6.2f}x")
        
        # Calculate memory savings
        bf_memory = results[0]['memory_kb']
        set_memory = results[1]['memory_kb']
        memory_savings = ((set_memory - bf_memory) / set_memory) * 100
        
        print(f"\n💡 Key Insights:")
        print(f"  • Bloom Filter uses {memory_savings:.1f}% less memory than Python Set")
        print(f"  • Memory per item:")
        print(f"    - Bloom Filter: {bf_memory / spam_count * 1024:.2f} bytes/item")
        print(f"    - Python Set: {set_memory / spam_count * 1024:.2f} bytes/item")
        print(f"  • Trade-off: {results[0]['fp_rate']*100:.2f}% false positive rate")
        
        return results
    
    @staticmethod
    def plot_results(results: List[Dict]):
        """
        Create visualization of comparison results.
        """
        try:
            import matplotlib.pyplot as plt
            import numpy as np
            
            methods = [r['name'] for r in results]
            memory = [r['memory_kb'] for r in results]
            lookup_times = [r['avg_lookup_ms'] for r in results]
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
            
            # Memory comparison
            colors = ['#4CAF50', '#2196F3', '#FF9800']
            bars1 = ax1.bar(methods, memory, color=colors)
            ax1.set_ylabel('Memory Usage (KB)', fontsize=12)
            ax1.set_title('Memory Usage Comparison', fontsize=14, fontweight='bold')
            ax1.tick_params(axis='x', rotation=15)
            
            # Add value labels on bars
            for bar in bars1:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:,.0f} KB',
                        ha='center', va='bottom', fontsize=10)
            
            # Lookup time comparison
            bars2 = ax2.bar(methods, lookup_times, color=colors)
            ax2.set_ylabel('Average Lookup Time (ms)', fontsize=12)
            ax2.set_title('Lookup Speed Comparison', fontsize=14, fontweight='bold')
            ax2.tick_params(axis='x', rotation=15)
            
            # Add value labels on bars
            for bar in bars2:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.6f} ms',
                        ha='center', va='bottom', fontsize=10)
            
            plt.tight_layout()
            plt.savefig('performance_comparison.png', dpi=300, bbox_inches='tight')
            print(f"\n📊 Chart saved as 'performance_comparison.png'")
            plt.show()
            
        except ImportError:
            print("\n⚠️  matplotlib not installed. Skipping visualization.")
            print("   Install with: pip install matplotlib")


if __name__ == "__main__":
    # Run comparison
    results = PerformanceComparison.run_comparison(spam_count=100_000, test_count=10_000)
    
    # Create visualization
    PerformanceComparison.plot_results(results)
