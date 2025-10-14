"""
Email Stream Simulator
Generates a stream of email addresses for testing the spam filter
"""
import random
import time
from typing import Generator, Tuple
import faker


class EmailStreamSimulator:
    """
    Simulates a real-time stream of incoming email addresses.
    Mixes legitimate and spam emails based on a spam ratio.
    """
    
    def __init__(self, spam_ratio: float = 0.3):
        """
        Initialize the email stream simulator.
        
        Args:
            spam_ratio: Ratio of spam emails (0.0 to 1.0)
        """
        self.spam_ratio = spam_ratio
        self.fake = faker.Faker()
        
        # Common spam domains and patterns
        self.spam_domains = [
            "spam.com", "scam.net", "phishing.org", "malicious.ru",
            "fake-lottery.com", "virus.cn", "trojan.tk", "botnet.su",
            "419scam.ng", "clickbait.info", "malware.xyz", "hack.pw"
        ]
        
        # Common spam email prefixes
        self.spam_prefixes = [
            "winner", "urgent", "prize", "claim", "verify",
            "suspended", "locked", "confirm", "alert", "warning",
            "admin", "support", "noreply", "service", "notification"
        ]
        
        # Legitimate domains
        self.legit_domains = [
            "gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
            "company.com", "business.net", "work.org", "enterprise.io",
            "university.edu", "government.gov", "research.ac.uk"
        ]
        
    def generate_spam_email(self) -> str:
        """
        Generate a fake spam email address.
        """
        prefix = random.choice(self.spam_prefixes)
        number = random.randint(100, 9999)
        domain = random.choice(self.spam_domains)
        return f"{prefix}{number}@{domain}"
    
    def generate_legit_email(self) -> str:
        """
        Generate a fake legitimate email address.
        """
        # Use Faker to generate realistic names
        first_name = self.fake.first_name().lower()
        last_name = self.fake.last_name().lower()
        
        patterns = [
            f"{first_name}.{last_name}",
            f"{first_name}{last_name}",
            f"{first_name}_{last_name}",
            f"{first_name[0]}{last_name}",
        ]
        
        username = random.choice(patterns)
        domain = random.choice(self.legit_domains)
        return f"{username}@{domain}"
    
    def generate_email(self) -> Tuple[str, bool]:
        """
        Generate a single email address.
        
        Returns:
            Tuple of (email, is_spam)
        """
        is_spam = random.random() < self.spam_ratio
        
        if is_spam:
            email = self.generate_spam_email()
        else:
            email = self.generate_legit_email()
        
        return email, is_spam
    
    def stream(self, count: int = None, delay: float = 0.1) -> Generator[Tuple[str, bool], None, None]:
        """
        Generate a stream of emails.
        
        Args:
            count: Number of emails to generate (None for infinite)
            delay: Delay between emails in seconds
            
        Yields:
            Tuple of (email, is_spam)
        """
        generated = 0
        
        while count is None or generated < count:
            email, is_spam = self.generate_email()
            yield email, is_spam
            
            generated += 1
            
            if delay > 0:
                time.sleep(delay)
    
    def batch(self, count: int) -> list:
        """
        Generate a batch of emails at once.
        
        Args:
            count: Number of emails to generate
            
        Returns:
            List of tuples (email, is_spam)
        """
        return [self.generate_email() for _ in range(count)]


class SpamDatasetGenerator:
    """
    Generate datasets for training/loading into the Bloom Filter.
    """
    
    @staticmethod
    def generate_spam_list(count: int) -> list:
        """
        Generate a list of known spam email addresses.
        
        Args:
            count: Number of spam emails to generate
            
        Returns:
            List of spam email addresses
        """
        simulator = EmailStreamSimulator(spam_ratio=1.0)
        return [email for email, _ in simulator.batch(count)]
    
    @staticmethod
    def generate_mixed_dataset(total: int, spam_ratio: float = 0.3) -> Tuple[list, list]:
        """
        Generate a mixed dataset of spam and legitimate emails.
        
        Args:
            total: Total number of emails
            spam_ratio: Ratio of spam emails
            
        Returns:
            Tuple of (spam_list, legit_list)
        """
        simulator = EmailStreamSimulator(spam_ratio=spam_ratio)
        emails = simulator.batch(total)
        
        spam_list = [email for email, is_spam in emails if is_spam]
        legit_list = [email for email, is_spam in emails if not is_spam]
        
        return spam_list, legit_list
    
    @staticmethod
    def save_to_file(emails: list, filename: str):
        """
        Save email list to a file.
        """
        with open(filename, 'w') as f:
            for email in emails:
                f.write(f"{email}\n")
    
    @staticmethod
    def load_from_file(filename: str) -> list:
        """
        Load email list from a file.
        """
        with open(filename, 'r') as f:
            return [line.strip() for line in f if line.strip()]


if __name__ == "__main__":
    print("=== Email Stream Simulator Demo ===\n")
    
    # Create simulator with 40% spam ratio
    simulator = EmailStreamSimulator(spam_ratio=0.4)
    
    print("Generating 20 sample emails:\n")
    
    spam_count = 0
    legit_count = 0
    
    for i, (email, is_spam) in enumerate(simulator.stream(count=20, delay=0), 1):
        status = "🚨 SPAM" if is_spam else "✅ LEGIT"
        print(f"{i:2d}. {email:40s} {status}")
        
        if is_spam:
            spam_count += 1
        else:
            legit_count += 1
    
    print(f"\nSummary:")
    print(f"  Spam: {spam_count} ({spam_count/20*100:.1f}%)")
    print(f"  Legitimate: {legit_count} ({legit_count/20*100:.1f}%)")
    
    # Generate and save spam dataset
    print("\n=== Generating Spam Dataset ===")
    print("Generating 10,000 spam emails...")
    
    spam_list = SpamDatasetGenerator.generate_spam_list(10000)
    SpamDatasetGenerator.save_to_file(spam_list, "spam_blacklist.txt")
    
    print(f"✓ Saved {len(spam_list):,} spam emails to spam_blacklist.txt")
    print(f"Sample spam emails:")
    for email in spam_list[:5]:
        print(f"  - {email}")
