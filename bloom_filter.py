"""
Bloom Filter Implementation for Spam Detection
A space-efficient probabilistic data structure for membership testing
"""
import math
import mmh3
from bitarray import bitarray


class BloomFilter:
    """
    A Bloom Filter implementation using multiple hash functions.
    
    Attributes:
        size: Size of the bit array
        hash_count: Number of hash functions to use
        bit_array: Bit array to store the filter
        items_count: Number of items added to the filter
    """
    
    def __init__(self, expected_items: int, false_positive_rate: float = 0.01):
        """
        Initialize Bloom Filter with optimal size and hash function count.
        
        Args:
            expected_items: Expected number of items to store
            false_positive_rate: Desired false positive rate (default: 0.01 or 1%)
        """
        self.expected_items = expected_items
        self.false_positive_rate = false_positive_rate
        
        # Calculate optimal size and hash function count
        self.size = self._optimal_size(expected_items, false_positive_rate)
        self.hash_count = self._optimal_hash_count(self.size, expected_items)
        
        # Initialize bit array
        self.bit_array = bitarray(self.size)
        self.bit_array.setall(0)
        
        # Track statistics
        self.items_count = 0
        
    def _optimal_size(self, n: int, p: float) -> int:
        """
        Calculate optimal bit array size.
        Formula: m = -(n * ln(p)) / (ln(2)^2)
        """
        m = -(n * math.log(p)) / (math.log(2) ** 2)
        return int(m)
    
    def _optimal_hash_count(self, m: int, n: int) -> int:
        """
        Calculate optimal number of hash functions.
        Formula: k = (m/n) * ln(2)
        """
        k = (m / n) * math.log(2)
        return int(k)
    
    def _hash(self, item: str, seed: int) -> int:
        """
        Generate hash value for an item using MurmurHash3.
        
        Args:
            item: Item to hash
            seed: Seed for hash function
            
        Returns:
            Hash value modulo bit array size
        """
        return mmh3.hash(item, seed) % self.size
    
    def add(self, item: str):
        """
        Add an item to the Bloom Filter.
        
        Args:
            item: Item to add (email address or domain)
        """
        item = item.lower().strip()
        for i in range(self.hash_count):
            index = self._hash(item, i)
            self.bit_array[index] = 1
        self.items_count += 1
    
    def add_batch(self, items: list):
        """
        Add multiple items to the Bloom Filter.
        
        Args:
            items: List of items to add
        """
        for item in items:
            self.add(item)
    
    def contains(self, item: str) -> bool:
        """
        Check if an item might be in the Bloom Filter.
        
        Args:
            item: Item to check
            
        Returns:
            True if item might be in the set (possible false positive)
            False if item is definitely not in the set (no false negatives)
        """
        item = item.lower().strip()
        for i in range(self.hash_count):
            index = self._hash(item, i)
            if self.bit_array[index] == 0:
                return False
        return True
    
    def get_actual_false_positive_rate(self) -> float:
        """
        Calculate the actual false positive rate based on current state.
        Formula: (1 - e^(-k*n/m))^k
        """
        if self.items_count == 0:
            return 0.0
        
        exponent = -self.hash_count * self.items_count / self.size
        fp_rate = (1 - math.exp(exponent)) ** self.hash_count
        return fp_rate
    
    def get_fill_ratio(self) -> float:
        """
        Get the ratio of bits set to 1 in the bit array.
        """
        return self.bit_array.count() / self.size
    
    def get_stats(self) -> dict:
        """
        Get comprehensive statistics about the Bloom Filter.
        
        Returns:
            Dictionary with filter statistics
        """
        return {
            "size_bits": self.size,
            "size_kb": self.size / 8 / 1024,
            "hash_functions": self.hash_count,
            "items_added": self.items_count,
            "expected_items": self.expected_items,
            "target_fp_rate": self.false_positive_rate,
            "actual_fp_rate": self.get_actual_false_positive_rate(),
            "fill_ratio": self.get_fill_ratio(),
            "bits_set": self.bit_array.count()
        }
    
    def clear(self):
        """
        Clear all items from the Bloom Filter.
        """
        self.bit_array.setall(0)
        self.items_count = 0


if __name__ == "__main__":
    # Example usage
    print("=== Bloom Filter Demo ===\n")
    
    # Create a Bloom Filter for 1 million items with 1% false positive rate
    bf = BloomFilter(expected_items=1_000_000, false_positive_rate=0.01)
    
    print(f"Created Bloom Filter:")
    print(f"  Size: {bf.size:,} bits ({bf.size / 8 / 1024:.2f} KB)")
    print(f"  Hash functions: {bf.hash_count}")
    print(f"  Expected items: {bf.expected_items:,}")
    print(f"  Target false positive rate: {bf.false_positive_rate * 100}%\n")
    
    # Add some spam emails
    spam_emails = [
        "spam@malicious.com",
        "phishing@scam.net",
        "fake@lottery.org",
        "virus@trojan.ru"
    ]
    
    print("Adding spam emails:")
    for email in spam_emails:
        bf.add(email)
        print(f"  Added: {email}")
    
    print("\nChecking emails:")
    test_emails = [
        "spam@malicious.com",      # Should be flagged (true positive)
        "legitimate@company.com",  # Should be safe (true negative)
        "phishing@scam.net",       # Should be flagged (true positive)
        "user@example.com"         # Should be safe (true negative)
    ]
    
    for email in test_emails:
        is_spam = bf.contains(email)
        status = "🚨 SPAM" if is_spam else "✅ SAFE"
        print(f"  {email}: {status}")
    
    print("\n=== Statistics ===")
    stats = bf.get_stats()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value:,}" if isinstance(value, int) else f"  {key}: {value}")
