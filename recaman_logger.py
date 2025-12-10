"""
Recaman Sequence Logger

Logs the Recaman sequence to a file for later analysis and plotting.
Much faster than real-time plotting since we just write numbers to disk.
"""

import json
import time
import signal
import sys
from pathlib import Path


class RecamanLogger:
    """Class to generate and log the Recaman sequence to a file."""
    
    def __init__(self, output_file="recaman_sequence.json", detailed=False):
        self.sequence = [0]
        self.seen = {0}
        self.current_n = 0
        self.max_seen = 0
        self.running = True
        self.output_file = output_file
        self.detailed = detailed  # If True, log n, value, max, missing, rate
        
        # Track statistics
        self.start_time = time.time()
        self.last_log_time = time.time()
        self.log_interval = 1.0  # Log progress every 1 second
        
        # Cache for missing numbers (only recalculate periodically)
        self.last_missing_calc_n = 0
        self.missing_cache = [1, 2, 3, 4, 5]  # Initial guess
        self.missing_cache_interval = 100  # Recalculate every 100 terms
        
        # Open file for writing
        self.file = open(output_file, 'w')
        if detailed:
            # Write detailed JSON array of objects
            self.file.write('[')
            self.file.write(json.dumps({
                'n': 0,
                'value': 0,
                'max': 0,
                'missing': [1, 2, 3, 4, 5],
                'rate': 0
            }))
        else:
            # Write simple JSON array of numbers
            self.file.write('[')
            self.file.write('0')
        self.file.flush()
        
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
    
    def get_cached_missing(self):
        """Get missing numbers, using cache to avoid expensive recalculation."""
        # Only recalculate if enough terms have passed
        if self.current_n - self.last_missing_calc_n >= self.missing_cache_interval:
            self.missing_cache = self.find_lowest_5_missing()
            self.last_missing_calc_n = self.current_n
        return self.missing_cache
    
    def log_term(self, term):
        """Log a term to the file."""
        if self.detailed:
            # Calculate rate
            elapsed = time.time() - self.start_time
            rate = self.current_n / elapsed if elapsed > 0 else 0
            
            # Get cached missing numbers (only recalculates periodically)
            missing = self.get_cached_missing()
            
            # Write detailed JSON object
            entry = {
                'n': self.current_n,
                'value': term,
                'max': self.max_seen,
                'missing': missing,
                'rate': round(rate, 2)
            }
            self.file.write(',' + json.dumps(entry))
        else:
            # Write just the number
            self.file.write(f',{term}')
        
        # Flush periodically to ensure data is written
        if self.current_n % 10000 == 0:
            self.file.flush()
    
    def stop(self, signum=None, frame=None):
        """Stop the sequence generation and close the file."""
        self.running = False
        print("\n\nStopping sequence generation...")
        
        # Close JSON array
        self.file.write(']')
        self.file.close()
        
        self.print_final_stats()
        sys.exit(0)
    
    def print_final_stats(self):
        """Print final statistics."""
        elapsed = time.time() - self.start_time
        file_size = Path(self.output_file).stat().st_size / (1024 * 1024)  # MB
        
        print(f"\n{'='*60}")
        print(f"Final Statistics:")
        print(f"{'='*60}")
        print(f"Total terms generated: {len(self.sequence):,}")
        print(f"Max value seen: {self.max_seen:,}")
        print(f"Output file: {self.output_file}")
        print(f"File size: {file_size:.2f} MB")
        print(f"Total time: {elapsed:.2f} seconds")
        if elapsed > 0:
            print(f"Terms per second: {len(self.sequence) / elapsed:,.0f}")
        print(f"{'='*60}")
        print(f"\nTo plot this data later, use:")
        print(f"  python recaman_plotter.py {self.output_file}")


def main():
    """Main function to generate and log the Recaman sequence."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Log Recaman sequence to file')
    parser.add_argument('-o', '--output', default='recaman_sequence.json',
                       help='Output file path (default: recaman_sequence.json)')
    parser.add_argument('-n', '--max-terms', type=int, default=None,
                       help='Maximum number of terms to generate (default: unlimited)')
    parser.add_argument('-d', '--detailed', action='store_true',
                       help='Log detailed info (n, value, max, missing, rate) instead of just values')
    args = parser.parse_args()
    
    print("Recaman Sequence Logger")
    print("="*60)
    print(f"Output file: {args.output}")
    print(f"Mode: {'Detailed (n, value, max, missing, rate)' if args.detailed else 'Simple (values only)'}")
    print("Press Ctrl+C to stop\n")
    
    logger = RecamanLogger(args.output, detailed=args.detailed)
    
    # Set up signal handler for graceful shutdown
    signal.signal(signal.SIGINT, logger.stop)
    
    # Print initial state
    print(f"n=0: a(0) = 0")
    print("-"*60)
    
    try:
        while logger.running:
            # Check if we've reached max terms
            if args.max_terms and logger.current_n >= args.max_terms:
                print(f"\nReached maximum of {args.max_terms:,} terms.")
                logger.stop()
                break
            
            # Generate next term
            new_term = logger.get_next_term()
            n = logger.current_n
            
            # Log to file
            logger.log_term(new_term)
            
            # Check if we should print progress
            current_time = time.time()
            should_log = (
                current_time - logger.last_log_time >= logger.log_interval or
                n % 10000 == 0 or
                n <= 100  # Always log first 100 terms
            )
            
            if should_log:
                elapsed = current_time - logger.start_time
                
                # Calculate rate
                if elapsed > 0:
                    rate = n / elapsed
                else:
                    rate = 0
                
                # Format output
                if n <= 100:
                    print(f"n={n:3d}: a({n}) = {new_term:6d} | "
                          f"Max: {logger.max_seen:6d} | "
                          f"Rate: {rate:,.0f} terms/sec")
                else:
                    print(f"n={n:8,}: a({n}) = {new_term:10,} | "
                          f"Max: {logger.max_seen:10,} | "
                          f"Rate: {rate:,.0f} terms/sec")
                
                logger.last_log_time = current_time
            
    except KeyboardInterrupt:
        logger.stop()
    except Exception as e:
        print(f"\nError: {e}")
        logger.file.write(']')  # Close JSON array
        logger.file.close()
        logger.print_final_stats()
        sys.exit(1)


if __name__ == "__main__":
    main()

