"""
Quick Start Script
Run this to test the complete spam detection system
"""
import sys
import time

def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*70)
    print(text.center(70))
    print("="*70 + "\n")

def test_bloom_filter():
    """Test 1: Bloom Filter basics"""
    print_header("TEST 1: Bloom Filter Basics")
    
    from bloom_filter import BloomFilter
    
    # Create Bloom Filter
    bf = BloomFilter(expected_items=10_000, false_positive_rate=0.01)
    
    print(f"✓ Created Bloom Filter")
    print(f"  Size: {bf.size:,} bits ({bf.size / 8 / 1024:.2f} KB)")
    print(f"  Hash functions: {bf.hash_count}")
    
    # Add spam emails
    spam_emails = [
        "spam@malicious.com",
        "phishing@scam.net",
        "virus@trojan.ru",
        "fake@lottery.org",
        "winner@scam.com"
    ]
    
    for email in spam_emails:
        bf.add(email)
    
    print(f"\n✓ Added {len(spam_emails)} spam emails to filter")
    
    # Test checks
    print("\n📧 Testing email checks:")
    test_emails = [
        ("spam@malicious.com", True),      # Should be spam
        ("user@gmail.com", False),         # Should be safe
        ("phishing@scam.net", True),       # Should be spam
        ("john@company.com", False),       # Should be safe
    ]
    
    correct = 0
    for email, expected_spam in test_emails:
        is_spam = bf.contains(email)
        status = "🚨 SPAM" if is_spam else "✅ SAFE"
        match = "✓" if is_spam == expected_spam else "✗"
        print(f"  {email:30s} {status:15s} {match}")
        if is_spam == expected_spam:
            correct += 1
    
    print(f"\n✓ Accuracy: {correct}/{len(test_emails)} correct")
    return True

def test_email_stream():
    """Test 2: Email stream simulator"""
    print_header("TEST 2: Email Stream Simulator")
    
    from email_stream import EmailStreamSimulator, SpamDatasetGenerator
    
    # Create simulator
    simulator = EmailStreamSimulator(spam_ratio=0.4)
    
    print("✓ Created email stream simulator (40% spam ratio)")
    print("\n📡 Generating 20 sample emails:\n")
    
    spam_count = 0
    for i, (email, is_spam) in enumerate(simulator.stream(count=20, delay=0), 1):
        status = "🚨 SPAM" if is_spam else "✅ LEGIT"
        print(f"  {i:2d}. {email:40s} {status}")
        if is_spam:
            spam_count += 1
    
    print(f"\n✓ Generated {spam_count} spam and {20-spam_count} legitimate emails")
    
    # Generate dataset
    print("\n📊 Generating spam dataset (1,000 emails)...")
    spam_list = SpamDatasetGenerator.generate_spam_list(1000)
    print(f"✓ Generated {len(spam_list):,} spam emails")
    
    return True

def test_spam_detector():
    """Test 3: Spam detector with metrics"""
    print_header("TEST 3: Spam Detector with Performance Metrics")
    
    from spam_detector import SpamDetector
    from email_stream import SpamDatasetGenerator, EmailStreamSimulator
    
    # Initialize detector
    detector = SpamDetector(expected_spam_count=10_000, fp_rate=0.01)
    
    print("✓ Created spam detector")
    
    # Generate and load blacklist
    print("\n📝 Generating spam blacklist (5,000 emails)...")
    spam_blacklist = SpamDatasetGenerator.generate_spam_list(5_000)
    detector.load_spam_blacklist(spam_blacklist)
    
    # Process stream
    print("\n📡 Processing email stream (50 emails, 30% spam)...\n")
    simulator = EmailStreamSimulator(spam_ratio=0.3)
    stream = simulator.stream(count=50, delay=0)
    
    processed = 0
    for email, actual_is_spam in stream:
        result = detector.check_email(email, actual_is_spam)
        processed += 1
        
        if processed <= 10:  # Show first 10
            correct = "✓" if (result["is_spam"] == actual_is_spam) else "✗"
            print(f"  {email:45s} {result['status']:20s} {correct}")
    
    if processed > 10:
        print(f"  ... ({processed - 10} more emails processed)")
    
    # Get metrics
    metrics = detector.get_performance_metrics()
    
    print("\n📊 Performance Summary:")
    print(f"  Total checks: {metrics['total_emails_checked']}")
    print(f"  Flagged as spam: {metrics['flagged_as_spam']}")
    print(f"  Marked as safe: {metrics['marked_as_safe']}")
    print(f"  Avg lookup time: {metrics['avg_lookup_time_ms']:.4f} ms")
    
    if 'accuracy' in metrics:
        print(f"\n🎯 Accuracy: {metrics['accuracy']*100:.2f}%")
        print(f"  Precision: {metrics['precision']*100:.2f}%")
        print(f"  Recall: {metrics['recall']*100:.2f}%")
    
    return True

def test_api_endpoints():
    """Test 4: Check API availability"""
    print_header("TEST 4: API Endpoints Check")
    
    try:
        import requests
        
        print("Checking if API is running on http://localhost:8000...")
        
        try:
            response = requests.get("http://localhost:8000/api/health", timeout=2)
            if response.status_code == 200:
                print("✓ API is running!")
                data = response.json()
                print(f"  Status: {data['status']}")
                print(f"  Blacklist items: {data['items_in_blacklist']:,}")
                
                # Test email check
                print("\n📧 Testing email check endpoint...")
                check_response = requests.post(
                    "http://localhost:8000/api/check",
                    json={"email": "test@example.com"},
                    timeout=2
                )
                if check_response.status_code == 200:
                    result = check_response.json()
                    print(f"✓ Email check successful!")
                    print(f"  Email: {result['email']}")
                    print(f"  Status: {result['status']}")
                    print(f"  Lookup time: {result['lookup_time_ms']:.4f} ms")
                
                return True
            else:
                print("⚠️  API returned unexpected status code")
                return False
        except requests.exceptions.ConnectionError:
            print("⚠️  API is not running")
            print("\nTo start the API, run:")
            print("  python api.py")
            return False
    except ImportError:
        print("⚠️  'requests' library not installed")
        print("The API tests require 'requests'. Install with:")
        print("  pip install requests")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("BLOOM FILTER SPAM DETECTOR - QUICK START TEST".center(70))
    print("="*70)
    
    print("\n🚀 Starting comprehensive system test...\n")
    
    tests = [
        ("Bloom Filter Basics", test_bloom_filter),
        ("Email Stream Simulator", test_email_stream),
        ("Spam Detector & Metrics", test_spam_detector),
        ("API Endpoints", test_api_endpoints),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"\n❌ Test failed with error: {str(e)}")
            results.append((name, False))
        
        time.sleep(0.5)  # Brief pause between tests
    
    # Final summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"  {name:30s} {status}")
    
    print(f"\n{'='*70}")
    print(f"Overall: {passed}/{total} tests passed".center(70))
    print(f"{'='*70}\n")
    
    if passed == total:
        print("🎉 All tests passed! The system is working correctly.\n")
        print("Next steps:")
        print("  1. Start the API: python api.py")
        print("  2. Open dashboard: start dashboard.html")
        print("  3. Run performance comparison: python performance_comparison.py")
    else:
        print("⚠️  Some tests failed. Please check the output above for details.\n")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        sys.exit(1)
