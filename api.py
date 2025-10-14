"""
FastAPI REST API for Spam Detection
Provides endpoints for checking emails and managing the spam filter
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
import uvicorn
from datetime import datetime

from spam_detector import SpamDetector
from email_stream import EmailStreamSimulator, SpamDatasetGenerator


# Initialize FastAPI app
app = FastAPI(
    title="Real-Time Email Spam Checker API",
    description="A lightweight spam detection system using Bloom Filters",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize spam detector (global instance)
detector = SpamDetector(expected_spam_count=1_000_000, fp_rate=0.01)

# Track API statistics
api_stats = {
    "start_time": datetime.now(),
    "total_requests": 0,
    "check_requests": 0,
    "batch_requests": 0
}


# Request/Response Models
class EmailCheck(BaseModel):
    email: str = Field(..., description="Email address to check")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com"
            }
        }


class EmailCheckResponse(BaseModel):
    email: str
    is_spam: bool
    status: str
    lookup_time_ms: float
    confidence: str
    timestamp: str


class BatchEmailCheck(BaseModel):
    emails: List[str] = Field(..., description="List of email addresses to check")
    
    class Config:
        json_schema_extra = {
            "example": {
                "emails": ["user1@example.com", "spam@malicious.com"]
            }
        }


class BatchEmailCheckResponse(BaseModel):
    total: int
    spam_count: int
    safe_count: int
    results: List[EmailCheckResponse]
    avg_lookup_time_ms: float


class AddToBlacklist(BaseModel):
    emails: List[str] = Field(..., description="List of spam emails to add to blacklist")
    
    class Config:
        json_schema_extra = {
            "example": {
                "emails": ["spam1@bad.com", "spam2@evil.com"]
            }
        }


class GenerateDatasetRequest(BaseModel):
    count: int = Field(default=10000, ge=100, le=1000000, description="Number of spam emails to generate")


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Real-Time Email Spam Checker API",
        "version": "1.0.0",
        "description": "A lightweight spam detection system using Bloom Filters",
        "endpoints": {
            "check": "POST /api/check - Check if an email is spam",
            "batch": "POST /api/check/batch - Check multiple emails",
            "blacklist": "POST /api/blacklist - Add emails to blacklist",
            "stats": "GET /api/stats - Get detection statistics",
            "bloom_stats": "GET /api/bloom/stats - Get Bloom Filter statistics",
            "generate": "POST /api/generate-dataset - Generate spam dataset",
            "health": "GET /api/health - Health check"
        }
    }


@app.post("/api/check", response_model=EmailCheckResponse)
async def check_email(request: EmailCheck):
    """
    Check if a single email address is spam.
    
    Returns detection result with lookup time and confidence level.
    """
    api_stats["total_requests"] += 1
    api_stats["check_requests"] += 1
    
    try:
        result = detector.check_email(request.email)
        
        # Determine confidence based on Bloom Filter statistics
        bf_stats = detector.bloom_filter.get_stats()
        fp_rate = bf_stats['actual_fp_rate']
        
        if result['is_spam']:
            confidence = f"High (FP Rate: {fp_rate*100:.2f}%)"
        else:
            confidence = "Absolute (No false negatives)"
        
        return EmailCheckResponse(
            email=result['email'],
            is_spam=result['is_spam'],
            status=result['status'],
            lookup_time_ms=result['lookup_time_ms'],
            confidence=confidence,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/check/batch", response_model=BatchEmailCheckResponse)
async def check_emails_batch(request: BatchEmailCheck):
    """
    Check multiple email addresses at once.
    
    Returns aggregated results with statistics.
    """
    api_stats["total_requests"] += 1
    api_stats["batch_requests"] += 1
    
    try:
        results = []
        total_lookup_time = 0
        spam_count = 0
        
        for email in request.emails:
            result = detector.check_email(email)
            
            bf_stats = detector.bloom_filter.get_stats()
            fp_rate = bf_stats['actual_fp_rate']
            
            if result['is_spam']:
                confidence = f"High (FP Rate: {fp_rate*100:.2f}%)"
                spam_count += 1
            else:
                confidence = "Absolute"
            
            results.append(EmailCheckResponse(
                email=result['email'],
                is_spam=result['is_spam'],
                status=result['status'],
                lookup_time_ms=result['lookup_time_ms'],
                confidence=confidence,
                timestamp=datetime.now().isoformat()
            ))
            
            total_lookup_time += result['lookup_time_ms']
        
        return BatchEmailCheckResponse(
            total=len(request.emails),
            spam_count=spam_count,
            safe_count=len(request.emails) - spam_count,
            results=results,
            avg_lookup_time_ms=total_lookup_time / len(request.emails) if request.emails else 0
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/blacklist")
async def add_to_blacklist(request: AddToBlacklist):
    """
    Add email addresses to the spam blacklist.
    
    Updates the Bloom Filter with new spam emails.
    """
    api_stats["total_requests"] += 1
    
    try:
        detector.bloom_filter.add_batch(request.emails)
        detector.known_spam.update(request.emails)
        
        return {
            "success": True,
            "message": f"Added {len(request.emails)} emails to blacklist",
            "total_spam_emails": detector.bloom_filter.items_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_statistics():
    """
    Get comprehensive detection statistics and performance metrics.
    """
    api_stats["total_requests"] += 1
    
    metrics = detector.get_performance_metrics()
    uptime = (datetime.now() - api_stats["start_time"]).total_seconds()
    
    return {
        "api_stats": {
            "uptime_seconds": uptime,
            "total_requests": api_stats["total_requests"],
            "check_requests": api_stats["check_requests"],
            "batch_requests": api_stats["batch_requests"],
            "requests_per_minute": api_stats["total_requests"] / (uptime / 60) if uptime > 0 else 0
        },
        "detection_stats": metrics
    }


@app.get("/api/bloom/stats")
async def get_bloom_filter_stats():
    """
    Get detailed Bloom Filter statistics.
    """
    api_stats["total_requests"] += 1
    
    stats = detector.bloom_filter.get_stats()
    
    return {
        "bloom_filter": stats,
        "memory_efficiency": {
            "bytes_per_item": (stats['size_bits'] / 8) / stats['items_added'] if stats['items_added'] > 0 else 0,
            "compression_ratio": f"1:{stats['items_added'] / (stats['size_bits'] / 8) if stats['size_bits'] > 0 else 0:.2f}"
        }
    }


@app.post("/api/generate-dataset")
async def generate_spam_dataset(request: GenerateDatasetRequest, background_tasks: BackgroundTasks):
    """
    Generate a spam dataset and load it into the Bloom Filter.
    
    This operation runs in the background for large datasets.
    """
    api_stats["total_requests"] += 1
    
    try:
        if request.count <= 10000:
            # Small dataset - generate synchronously
            spam_list = SpamDatasetGenerator.generate_spam_list(request.count)
            detector.load_spam_blacklist(spam_list)
            
            return {
                "success": True,
                "message": f"Generated and loaded {len(spam_list):,} spam emails",
                "total_spam_emails": detector.bloom_filter.items_count,
                "processing": "completed"
            }
        else:
            # Large dataset - generate in background
            def generate_and_load():
                spam_list = SpamDatasetGenerator.generate_spam_list(request.count)
                detector.load_spam_blacklist(spam_list)
            
            background_tasks.add_task(generate_and_load)
            
            return {
                "success": True,
                "message": f"Generating {request.count:,} spam emails in background",
                "processing": "background",
                "note": "Check /api/bloom/stats to monitor progress"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """
    Health check endpoint for monitoring.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "bloom_filter_loaded": detector.bloom_filter.items_count > 0,
        "items_in_blacklist": detector.bloom_filter.items_count
    }


# Initialize with sample data on startup
@app.on_event("startup")
async def startup_event():
    """
    Load initial spam blacklist on startup.
    """
    print("🚀 Starting Spam Detector API...")
    print("📝 Generating initial spam blacklist...")
    
    # Generate initial blacklist of 10,000 spam emails
    spam_list = SpamDatasetGenerator.generate_spam_list(10_000)
    detector.load_spam_blacklist(spam_list)
    
    print(f"✅ Loaded {len(spam_list):,} spam emails")
    print(f"📊 Bloom Filter size: {detector.bloom_filter.get_stats()['size_kb']:.2f} KB")
    print("🎯 API ready to accept requests!")


if __name__ == "__main__":
    print("="*70)
    print("Real-Time Email Spam Checker API".center(70))
    print("="*70)
    print("\nStarting server on http://localhost:8000")
    print("API documentation: http://localhost:8000/docs")
    print("Alternative docs: http://localhost:8000/redoc")
    print("\nPress Ctrl+C to stop the server\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
