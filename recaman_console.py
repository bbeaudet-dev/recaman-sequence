"""
Recaman Sequence Console Logger

A fast, non-visual version that just generates and logs the Recaman sequence
to the console. Much faster than the animated version since there's no plotting overhead.
"""

import time
import signal
import sys


class RecamanSequence:
    """Class to generate and track the Recaman sequence."""
    
    def __init__(self):
        self.sequence = [0]
        self.seen = {0}
        self.current_n = 0
        self.max_seen = 0
        self.running = True
        
        # Track statistics
        self.start_time = time.time()
        self.last_log_time = time.time()
        self.log_interval = 1.0  # Log every 1 second
        
    def get_next_term(self):
        """Generate the next term in the Recaman sequence."""
        n = len(self.sequence)
        prev = self.sequence[-1]
        candidate = prev - n
        
        if candidate > 0 and candidate not in self.seen:
            self.sequence.append(candidate)
            self.seen.add(candidate)
        else:
            candidate = prev + n
            self.sequence.append(candidate)
            self.seen.add(candidate)
        
        self.max_seen = max(self.max_seen, candidate)
        self.current_n = n
        return candidate
    
    def find_lowest_5_missing(self):
        """Find the lowest 5 positive integers not in the sequence."""
        missing = []
        i = 1
        while len(missing) < 5:
            if i not in self.seen:
                missing.append(i)
            i += 1
        return missing
    
    def stop(self, signum=None, frame=None):
        """Stop the sequence generation."""
        self.running = False
        print("\n\nStopping sequence generation...")
        self.print_final_stats()
        sys.exit(0)
    
    def print_final_stats(self):
        """Print final statistics."""
        elapsed = time.time() - self.start_time
        print(f"\n{'='*60}")
        print(f"Final Statistics:")
        print(f"{'='*60}")
        print(f"Total terms generated: {len(self.sequence)}")
        print(f"Max value seen: {self.max_seen}")
        print(f"Lowest 5 missing: {self.find_lowest_5_missing()}")
        print(f"Total time: {elapsed:.2f} seconds")
        if elapsed > 0:
            print(f"Terms per second: {len(self.sequence) / elapsed:.0f}")
        print(f"{'='*60}")


def main():
    """Main function to generate and log the Recaman sequence."""
    print("Recaman Sequence Console Logger")
    print("="*60)
    print("Press Ctrl+C to stop\n")
    
    recaman = RecamanSequence()
    
    # Set up signal handler for graceful shutdown
    signal.signal(signal.SIGINT, recaman.stop)
    
    # Print initial state
    print(f"n=0: a(0) = 0")
    print(f"Max: 0 | Missing: {recaman.find_lowest_5_missing()}")
    print("-"*60)
    
    try:
        while recaman.running:
            # Generate next term
            new_term = recaman.get_next_term()
            n = recaman.current_n
            
            # Check if we should log (every second or every 1000 terms, whichever comes first)
            current_time = time.time()
            should_log = (
                current_time - recaman.last_log_time >= recaman.log_interval or
                n % 1000 == 0 or
                n <= 100  # Always log first 100 terms
            )
            
            if should_log:
                elapsed = current_time - recaman.start_time
                missing_5 = recaman.find_lowest_5_missing()
                
                # Calculate rate
                if elapsed > 0:
                    rate = n / elapsed
                else:
                    rate = 0
                
                # Format output
                if n <= 100:
                    # Detailed output for first 100
                    print(f"n={n:3d}: a({n}) = {new_term:6d} | "
                          f"Max: {recaman.max_seen:6d} | "
                          f"Missing: {missing_5} | "
                          f"Rate: {rate:,.0f} terms/sec")
                else:
                    # Summary output for larger n
                    print(f"n={n:8,}: a({n}) = {new_term:10,} | "
                          f"Max: {recaman.max_seen:10,} | "
                          f"Missing: {missing_5} | "
                          f"Rate: {rate:,.0f} terms/sec")
                
                recaman.last_log_time = current_time
            
            # For very high speeds, we might want to yield occasionally
            # but Python's GIL makes this less necessary
            
    except KeyboardInterrupt:
        recaman.stop()
    except Exception as e:
        print(f"\nError: {e}")
        recaman.print_final_stats()
        sys.exit(1)


if __name__ == "__main__":
    main()

