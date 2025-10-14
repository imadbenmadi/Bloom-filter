"""
Spam Detector
Combines Bloom Filter with spam detection logic and performance metrics
"""
import time
from typing import Dict, List, Tuple
from bloom_filter import BloomFilter
from email_stream import EmailStreamSimulator, SpamDatasetGenerator


class SpamDetector:
    """
    Real-time spam detection system using Bloom Filter.
    Tracks performance metrics and false positive rates.
    """
    
    def __init__(self, expected_spam_count: int = 1_000_000, fp_rate: float = 0.01):
        """
        Initialize the spam detector.
        
        Args:
            expected_spam_count: Expected number of spam emails in blacklist
            fp_rate: Target false positive rate
        """
        self.bloom_filter = BloomFilter(expected_spam_count, fp_rate)
        
        # Performance tracking
        self.stats = {
            "total_checks": 0,
            "flagged_as_spam": 0,
            "marked_as_safe": 0,
            "true_positives": 0,    # Correctly identified spam
            "true_negatives": 0,    # Correctly identified legitimate
            "false_positives": 0,   # Legit marked as spam (Bloom Filter error)
            "false_negatives": 0,   # Spam marked as safe (shouldn't happen with Bloom Filter)
            "total_time_ms": 0.0,
            "avg_lookup_time_ms": 0.0
        }
        
        # Store known spam for validation
        self.known_spam = set()
        
    def load_spam_blacklist(self, spam_list: List[str]):
        """
        Load spam blacklist into the Bloom Filter.
        
        Args:
            spam_list: List of spam email addresses
        """
        print(f"Loading {len(spam_list):,} spam emails into Bloom Filter...")
        start_time = time.time()
        
        self.bloom_filter.add_batch(spam_list)
        self.known_spam.update(spam_list)
        
        load_time = time.time() - start_time
        print(f"✓ Loaded in {load_time:.3f} seconds")
        print(f"✓ Memory usage: {self.bloom_filter.get_stats()['size_kb']:.2f} KB")
        
    def check_email(self, email: str, actual_is_spam: bool = None) -> Dict:
        """
        Check if an email is spam using the Bloom Filter.
        
        Args:
            email: Email address to check
            actual_is_spam: Ground truth for performance tracking (optional)
            
        Returns:
            Dictionary with detection result and metadata
        """
        start_time = time.perf_counter()
        
        # Check with Bloom Filter
        is_flagged = self.bloom_filter.contains(email)
        
        lookup_time = (time.perf_counter() - start_time) * 1000  # Convert to ms
        
        # Update statistics
        self.stats["total_checks"] += 1
        self.stats["total_time_ms"] += lookup_time
        self.stats["avg_lookup_time_ms"] = self.stats["total_time_ms"] / self.stats["total_checks"]
        
        if is_flagged:
            self.stats["flagged_as_spam"] += 1
        else:
            self.stats["marked_as_safe"] += 1
        
        # Track accuracy if ground truth is provided
        if actual_is_spam is not None:
            if is_flagged and actual_is_spam:
                self.stats["true_positives"] += 1
            elif not is_flagged and not actual_is_spam:
                self.stats["true_negatives"] += 1
            elif is_flagged and not actual_is_spam:
                self.stats["false_positives"] += 1
            elif not is_flagged and actual_is_spam:
                self.stats["false_negatives"] += 1
        
        return {
            "email": email,
            "is_spam": is_flagged,
            "lookup_time_ms": lookup_time,
            "status": "🚨 POTENTIAL SPAM" if is_flagged else "✅ SAFE"
        }
    
    def check_stream(self, stream_generator, max_emails: int = None, verbose: bool = True):
        """
        Process a stream of emails.
        
        Args:
            stream_generator: Generator yielding (email, is_spam) tuples
            max_emails: Maximum emails to process (None for all)
            verbose: Print each email check
        """
        processed = 0
        
        for email, actual_is_spam in stream_generator:
            if max_emails and processed >= max_emails:
                break
            
            result = self.check_email(email, actual_is_spam)
            
            if verbose:
                actual_status = "SPAM" if actual_is_spam else "LEGIT"
                correct = "✓" if (result["is_spam"] == actual_is_spam) else "✗"
                print(f"{processed+1:4d}. {email:45s} | Detected: {result['status']:20s} | Actual: {actual_status:5s} {correct}")
            
            processed += 1
        
        return processed
    
    def get_performance_metrics(self) -> Dict:
        """
        Calculate comprehensive performance metrics.
        """
        total_with_truth = (self.stats["true_positives"] + 
                           self.stats["true_negatives"] + 
                           self.stats["false_positives"] + 
                           self.stats["false_negatives"])
        
        metrics = {
            "total_emails_checked": self.stats["total_checks"],
            "flagged_as_spam": self.stats["flagged_as_spam"],
            "marked_as_safe": self.stats["marked_as_safe"],
            "avg_lookup_time_ms": self.stats["avg_lookup_time_ms"],
            "bloom_filter_stats": self.bloom_filter.get_stats()
        }
        
        # Only include accuracy metrics if we have ground truth data
        if total_with_truth > 0:
            accuracy = (self.stats["true_positives"] + self.stats["true_negatives"]) / total_with_truth
            
            # Precision: Of all emails flagged as spam, how many were actually spam?
            precision = (self.stats["true_positives"] / 
                        (self.stats["true_positives"] + self.stats["false_positives"])
                        if (self.stats["true_positives"] + self.stats["false_positives"]) > 0 else 0)
            
            # Recall: Of all actual spam emails, how many did we catch?
            recall = (self.stats["true_positives"] / 
                     (self.stats["true_positives"] + self.stats["false_negatives"])
                     if (self.stats["true_positives"] + self.stats["false_negatives"]) > 0 else 0)
            
            # F1 Score
            f1_score = (2 * precision * recall / (precision + recall)
                       if (precision + recall) > 0 else 0)
            
            metrics.update({
                "true_positives": self.stats["true_positives"],
                "true_negatives": self.stats["true_negatives"],
                "false_positives": self.stats["false_positives"],
                "false_negatives": self.stats["false_negatives"],
                "accuracy": accuracy,
                "precision": precision,
                "recall": recall,
                "f1_score": f1_score,
                "measured_fp_rate": self.stats["false_positives"] / total_with_truth if total_with_truth > 0 else 0
            })
        
        return metrics
    
    def print_report(self):
        """
        Print a comprehensive performance report.
        """
        metrics = self.get_performance_metrics()
        
        print("\n" + "="*70)
        print("SPAM DETECTOR PERFORMANCE REPORT".center(70))
        print("="*70)
        
        print("\n📊 Detection Summary:")
        print(f"  Total emails checked: {metrics['total_emails_checked']:,}")
        print(f"  Flagged as spam: {metrics['flagged_as_spam']:,}")
        print(f"  Marked as safe: {metrics['marked_as_safe']:,}")
        print(f"  Average lookup time: {metrics['avg_lookup_time_ms']:.4f} ms")
        
        if "accuracy" in metrics:
            print("\n🎯 Accuracy Metrics:")
            print(f"  Accuracy: {metrics['accuracy']*100:.2f}%")
            print(f"  Precision: {metrics['precision']*100:.2f}%")
            print(f"  Recall: {metrics['recall']*100:.2f}%")
            print(f"  F1 Score: {metrics['f1_score']:.4f}")
            
            print("\n📈 Confusion Matrix:")
            print(f"  True Positives (Spam correctly detected): {metrics['true_positives']:,}")
            print(f"  True Negatives (Legit correctly passed): {metrics['true_negatives']:,}")
            print(f"  False Positives (Legit marked as spam): {metrics['false_positives']:,}")
            print(f"  False Negatives (Spam missed): {metrics['false_negatives']:,}")
            print(f"  Measured FP Rate: {metrics['measured_fp_rate']*100:.2f}%")
        
        bf_stats = metrics['bloom_filter_stats']
        print("\n🔍 Bloom Filter Statistics:")
        print(f"  Size: {bf_stats['size_bits']:,} bits ({bf_stats['size_kb']:.2f} KB)")
        print(f"  Hash functions: {bf_stats['hash_functions']}")
        print(f"  Items stored: {bf_stats['items_added']:,}")
        print(f"  Fill ratio: {bf_stats['fill_ratio']*100:.2f}%")
        print(f"  Theoretical FP rate: {bf_stats['actual_fp_rate']*100:.2f}%")
        print(f"  Target FP rate: {bf_stats['target_fp_rate']*100:.2f}%")
        
        print("\n" + "="*70)


if __name__ == "__main__":
    print("=== Real-Time Spam Detector Demo ===\n")
    
    # Initialize detector
    detector = SpamDetector(expected_spam_count=100_000, fp_rate=0.01)
    
    # Generate and load spam blacklist
    print("Step 1: Generating spam blacklist...")
    spam_blacklist = SpamDatasetGenerator.generate_spam_list(50_000)
    detector.load_spam_blacklist(spam_blacklist)
    
    # Create email stream simulator
    print("\nStep 2: Starting email stream simulation...")
    print("(Processing 100 emails with 30% spam ratio)\n")
    
    simulator = EmailStreamSimulator(spam_ratio=0.3)
    stream = simulator.stream(count=100, delay=0)
    
    # Process stream
    detector.check_stream(stream, verbose=True)
    
    # Print performance report
    detector.print_report()
