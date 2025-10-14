# 🎯 Quick Start Guide

Welcome to the Real-Time Email Spam Checker! This guide will help you get started quickly.

## 🚀 5-Minute Quick Start

### Step 1: Install Dependencies (1 minute)

```powershell
pip install -r requirements.txt
```

### Step 2: Run Quick Test (2 minutes)

```powershell
python quick_start.py
```

This will:

-   ✅ Test the Bloom Filter implementation
-   ✅ Test the email stream simulator
-   ✅ Test the spam detector with metrics
-   ✅ Check if the API is running

### Step 3: Start the API (1 minute)

Open a new terminal and run:

```powershell
python api.py
```

The API will be available at: http://localhost:8000

### Step 4: Open the Dashboard (1 minute)

```powershell
start dashboard.html
```

## 📖 Detailed Usage

### Option 1: Command-Line Testing

#### Test Bloom Filter Only

```powershell
python bloom_filter.py
```

#### Test Spam Detector

```powershell
python spam_detector.py
```

#### Run Performance Comparison

```powershell
python performance_comparison.py
```

### Option 2: Using the API

1. **Start the API server:**

    ```powershell
    python api.py
    ```

2. **Test with cURL or PowerShell:**

    ```powershell
    # Check single email
    Invoke-RestMethod -Uri "http://localhost:8000/api/check" `
      -Method Post `
      -ContentType "application/json" `
      -Body '{"email":"test@example.com"}'

    # Get statistics
    Invoke-RestMethod -Uri "http://localhost:8000/api/stats"
    ```

3. **Or visit the interactive docs:**
    - http://localhost:8000/docs (Swagger UI)
    - http://localhost:8000/redoc (ReDoc)

### Option 3: Using the Web Dashboard

1. Start the API (see above)
2. Open `dashboard.html` in your browser
3. Use the interface to:
    - Check single emails
    - Check multiple emails at once
    - View live statistics
    - Monitor the email stream

## 🎓 Learning Path

### Beginner

1. Start with `bloom_filter.py` to understand the basics
2. Run `quick_start.py` to see everything in action
3. Explore the dashboard

### Intermediate

1. Study `spam_detector.py` for detection logic
2. Experiment with different configurations in `config.py`
3. Run `performance_comparison.py`

### Advanced

1. Use the API to integrate with your applications
2. Modify the Bloom Filter parameters
3. Add your own spam datasets

## 🔧 Common Tasks

### Change False Positive Rate

Edit `config.py`:

```python
BLOOM_FILTER_CONFIG = {
    "expected_items": 1_000_000,
    "false_positive_rate": 0.001,  # Changed from 0.01 to 0.001
}
```

### Load Custom Spam List

```python
from spam_detector import SpamDetector

detector = SpamDetector()

# Load from file
with open('my_spam_list.txt', 'r') as f:
    spam_list = [line.strip() for line in f]

detector.load_spam_blacklist(spam_list)
```

### Use Different Presets

```python
from bloom_filter import BloomFilter
from config import Presets

# Use high precision preset
config = Presets.HIGH_PRECISION
bf = BloomFilter(
    expected_items=config['expected_items'],
    false_positive_rate=config['false_positive_rate']
)
```

## 📊 Understanding the Results

### Bloom Filter Stats

-   **Size**: Total memory used by the bit array
-   **Hash functions**: Number of hash functions used
-   **Fill ratio**: Percentage of bits set to 1
-   **False positive rate**: Probability of false positives

### Detection Metrics

-   **Accuracy**: Overall correctness
-   **Precision**: Of flagged emails, how many are actually spam
-   **Recall**: Of actual spam, how many did we catch
-   **F1 Score**: Harmonic mean of precision and recall

### Performance Metrics

-   **Lookup time**: Time to check one email (microseconds)
-   **Memory per item**: Bytes used per stored email
-   **Throughput**: Emails processed per second

## ❓ Troubleshooting

### Import errors?

```powershell
pip install -r requirements.txt
```

### API not starting?

```powershell
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Or use a different port
python api.py --port 8080
```

### Dashboard not connecting?

Make sure the API is running and check the browser console for errors.

## 🎯 Next Steps

After getting familiar with the basics:

1. **Experiment** with different configurations
2. **Compare** performance with different dataset sizes
3. **Integrate** the API with your own applications
4. **Extend** the system with new features

## 📚 Additional Resources

-   [README.md](README.md) - Complete documentation
-   [config.py](config.py) - Configuration options
-   API Docs: http://localhost:8000/docs

## 💡 Tips

-   Start with small datasets (10K items) for testing
-   Use the `quick_start.py` script to verify everything works
-   Check the API health endpoint regularly: `/api/health`
-   Monitor memory usage as you scale up

---

**Ready to detect spam? Let's go! 🚀**
