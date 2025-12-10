# Recaman Sequence

Tools for exploring the Recaman sequence, including both an animated visualization and a fast console logger.

## What is the Recaman sequence?

The Recaman sequence is a mathematical sequence defined by:

- a(0) = 0
- For n > 0: a(n) = a(n-1) - n if that value is positive and not already in the sequence, otherwise a(n) = a(n-1) + n

This creates a fascinating pattern when visualized with arcs connecting consecutive terms.

## Installation

1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Animated Visualization

Run the animation:

```bash
python recaman_animation.py
```

The animation will display in a matplotlib window, showing the sequence building up term by term with beautiful rainbow arcs.

**Features:**

- Animated visualization showing arcs forming as the sequence progresses
- Infinite rainbow color pattern
- Tracks lowest 5 missing numbers and MAX value seen
- Flash animations when special values are added
- Slow for first 100 terms, then runs as fast as computationally possible
- Click "End" button to stop

### Console Logger (Fast, No Plotting)

For maximum speed without visualization overhead:

```bash
python recaman_console.py
```

This version generates the sequence as fast as possible and logs progress to the console. Press Ctrl+C to stop.

**Features:**

- Generates sequence at maximum speed (no rendering overhead)
- Logs every term for first 100, then periodically after that
- Shows current term, max value, lowest 5 missing numbers
- Displays generation rate (terms per second)
- Final statistics on exit

### File Logger (Log Now, Plot Later)

For maximum performance, log the sequence to a file and plot it later:

```bash
# Generate and log sequence (very fast - millions of terms/sec)
python recaman_logger.py -o my_sequence.json

# Plot the logged sequence later (much faster than real-time)
python recaman_plotter.py my_sequence.json
```

**Why is this faster?**

- **Logging**: Just writing numbers to disk is extremely cheap (~1-10 microseconds per term)
- **Plotting later**: Can optimize rendering (draw all arcs at once, no animation overhead, batch operations)
- **Cost comparison**:
  - Real-time plotting: ~10-100ms per frame (limited by matplotlib rendering)
  - Logging to file: ~0.001-0.01ms per term (1000-10000x faster!)
  - Plotting from file: ~1-10 seconds total (regardless of sequence size, since it's one render)

**File size**: Each term is ~4-6 bytes in JSON format. 1 million terms ≈ 5-6 MB.

## Performance

- **Console version** (`recaman_console.py`): Millions of terms per second (no I/O overhead)
- **File logger** (`recaman_logger.py`): Millions of terms per second (minimal disk I/O)
- **Animated version** (`recaman_animation.py`): 10-100 FPS (limited by matplotlib rendering)
- **Plotter** (`recaman_plotter.py`): Renders entire sequence in seconds (one-time cost)

## Why Are Some Numbers Hard to Reach?

Numbers like 1355 and 2406 are "late bloomers" in the Recaman sequence. This happens because:

1. **Alternating pattern**: The sequence zigzags (subtract/add), creating gaps
2. **No duplicates**: Once a number appears, it can't appear again
3. **Large jumps**: As n grows, jumps become huge, making specific numbers hard to hit
4. **Mathematical mystery**: This is an open problem! We don't know if every number eventually appears.
