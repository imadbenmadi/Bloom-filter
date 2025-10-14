# Project Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACES                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌─────────────────┐    ┌──────────────────┐    ┌────────────────┐ │
│  │  Web Dashboard  │    │   CLI Scripts    │    │  API Clients   │ │
│  │ (dashboard.html)│    │ (quick_start.py) │    │  (HTTP/REST)   │ │
│  └────────┬────────┘    └────────┬─────────┘    └────────┬───────┘ │
│           │                      │                       │          │
│           └──────────────────────┼───────────────────────┘          │
│                                  │                                  │
└──────────────────────────────────┼──────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          API LAYER                                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    FastAPI REST API (api.py)                  │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │  POST /api/check           - Check single email               │  │
│  │  POST /api/check/batch     - Check multiple emails            │  │
│  │  POST /api/blacklist       - Add to blacklist                 │  │
│  │  GET  /api/stats           - Get detection stats              │  │
│  │  GET  /api/bloom/stats     - Get Bloom Filter stats           │  │
│  │  GET  /api/health          - Health check                     │  │
│  └────────────────────────┬─────────────────────────────────────┘  │
│                            │                                         │
└────────────────────────────┼─────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       BUSINESS LOGIC LAYER                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │              SpamDetector (spam_detector.py)                  │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │  • check_email(email, actual_is_spam)                         │  │
│  │  • check_stream(stream_generator, max_emails)                 │  │
│  │  • load_spam_blacklist(spam_list)                             │  │
│  │  • get_performance_metrics()                                  │  │
│  │  • print_report()                                             │  │
│  │                                                                │  │
│  │  Metrics Tracked:                                             │  │
│  │    - True Positives / False Positives                         │  │
│  │    - True Negatives / False Negatives                         │  │
│  │    - Accuracy, Precision, Recall, F1 Score                    │  │
│  │    - Lookup time statistics                                   │  │
│  └────────────────────────┬─────────────────────────────────────┘  │
│                            │                                         │
└────────────────────────────┼─────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        DATA STRUCTURE LAYER                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │              BloomFilter (bloom_filter.py)                    │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │  Components:                                                  │  │
│  │    • Bit Array (bitarray)                                     │  │
│  │    • Hash Functions (MurmurHash3 with multiple seeds)         │  │
│  │    • Size Calculator (optimal m and k)                        │  │
│  │                                                                │  │
│  │  Operations:                                                  │  │
│  │    • add(item) - Add item to filter         O(k)              │  │
│  │    • contains(item) - Check membership      O(k)              │  │
│  │    • get_stats() - Get filter statistics    O(1)              │  │
│  │                                                                │  │
│  │  Key Formulas:                                                │  │
│  │    m = -(n * ln(p)) / (ln(2)^2)   [bit array size]           │  │
│  │    k = (m/n) * ln(2)               [hash functions]           │  │
│  │    FP = (1 - e^(-kn/m))^k          [false positive rate]     │  │
│  │                                                                │  │
│  │  Storage:                                                     │  │
│  │    ┌─────────────────────────────────────┐                   │  │
│  │    │ Bit Array [0,1,0,1,1,0,1,0,0,1,...] │                   │  │
│  │    └─────────────────────────────────────┘                   │  │
│  │         ^     ^     ^                                         │  │
│  │         │     │     │                                         │  │
│  │      hash1 hash2 hash3                                        │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
└───────────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      DATA GENERATION LAYER                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │         EmailStreamSimulator (email_stream.py)                │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │  • stream(count, delay) - Generate email stream               │  │
│  │  • batch(count) - Generate batch of emails                    │  │
│  │  • generate_spam_email() - Create spam email                  │  │
│  │  • generate_legit_email() - Create legitimate email           │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │         SpamDatasetGenerator (email_stream.py)                │  │
│  ├──────────────────────────────────────────────────────────────┤  │
│  │  • generate_spam_list(count) - Generate spam dataset          │  │
│  │  • generate_mixed_dataset(total, ratio) - Mixed dataset       │  │
│  │  • save_to_file(emails, filename) - Save dataset              │  │
│  │  • load_from_file(filename) - Load dataset                    │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                       │
└───────────────────────────────────────────────────────────────────────┘

```

## Data Flow

### 1. Email Check Flow

```
Email Address
    │
    ▼
┌──────────────────┐
│  Normalize       │ (lowercase, trim)
│  email@DOMAIN    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Hash k times    │ (MurmurHash3 with seeds 0, 1, 2, ..., k-1)
│  h₀, h₁, ..., hₖ │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Check bits      │ (Check if all k bits are set to 1)
│  bit[h₀], bit[h₁]│
│  ..., bit[hₖ]    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  All bits = 1?   │
│  YES → SPAM      │
│  NO  → SAFE      │
└──────────────────┘
```

### 2. Add to Blacklist Flow

```
Spam Email
    │
    ▼
┌──────────────────┐
│  Normalize       │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Hash k times    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Set k bits      │ (Set bit[h₀], bit[h₁], ..., bit[hₖ] to 1)
│  bit[hᵢ] = 1     │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Update stats    │ (Increment item count)
└──────────────────┘
```

## Component Dependencies

```
bloom_filter.py
    └─── bitarray (external)
    └─── mmh3 (external)

email_stream.py
    └─── faker (external)
    └─── random (stdlib)

spam_detector.py
    ├─── bloom_filter.py
    └─── email_stream.py

api.py
    ├─── fastapi (external)
    ├─── uvicorn (external)
    ├─── spam_detector.py
    └─── email_stream.py

performance_comparison.py
    ├─── bloom_filter.py
    ├─── email_stream.py
    └─── matplotlib (external, optional)

dashboard.html
    └─── api.py (via HTTP)
```

## Performance Characteristics

### Memory Complexity

```
Bloom Filter:  O(m) = O(n * log(1/p))
Python Set:    O(n) with high constant factor
Python List:   O(n) with higher constant factor

Where:
  m = bit array size
  n = number of items
  p = target false positive rate
```

### Time Complexity

```
Operation       | Bloom Filter | Set     | List
----------------|--------------|---------|-------
Insert          | O(k)         | O(1)    | O(1)
Lookup          | O(k)         | O(1)    | O(n)
Space per item  | ~10 bits     | ~32 B   | ~36 B

Where k = number of hash functions (typically 3-10)
```

### False Positive Rate

```
Theoretical:  (1 - e^(-kn/m))^k
Measured:     Tracked in real-time by detector

Trade-off:
  Lower FP rate → More memory needed
  Higher FP rate → Less memory needed

No false negatives ever!
```

## Configuration Files

```
config.py
    ├─── BLOOM_FILTER_CONFIG
    │    ├─── expected_items: 1,000,000
    │    └─── false_positive_rate: 0.01
    ├─── STREAM_CONFIG
    │    ├─── spam_ratio: 0.3
    │    └─── delay_seconds: 0.1
    ├─── DATASET_CONFIG
    └─── API_CONFIG

Presets:
    ├─── HIGH_PRECISION (0.1% FP)
    ├─── BALANCED (1% FP)
    ├─── MEMORY_EFFICIENT (5% FP)
    ├─── SMALL_SCALE (10K items)
    └─── LARGE_SCALE (10M items)
```

## Testing & Validation

```
quick_start.py
    ├─── Test 1: Bloom Filter Basics
    ├─── Test 2: Email Stream Simulator
    ├─── Test 3: Spam Detector & Metrics
    └─── Test 4: API Endpoints

performance_comparison.py
    ├─── Memory Usage Comparison
    ├─── Lookup Speed Comparison
    └─── Visualization Generation
```

## Error Handling

```
API Level:
    └─── HTTPException (FastAPI)
         ├─── 400 Bad Request
         ├─── 500 Internal Server Error
         └─── 422 Validation Error

Core Level:
    └─── ValueError (invalid parameters)
    └─── TypeError (incorrect types)

Stream Level:
    └─── Graceful degradation
    └─── Logging of errors
```

This architecture ensures:

-   ✅ Modularity (each component is independent)
-   ✅ Scalability (can handle millions of emails)
-   ✅ Performance (microsecond-level lookups)
-   ✅ Maintainability (clear separation of concerns)
-   ✅ Extensibility (easy to add new features)
