"""
Recaman Sequence Plotter

Plots a previously logged Recaman sequence from a JSON file.
Much faster than real-time plotting since we can optimize the rendering.
"""

import json
import matplotlib.pyplot as plt
from matplotlib.colors import hsv_to_rgb
import numpy as np
import argparse
from pathlib import Path


def draw_arc(ax, x1, y1, x2, y2, n, total_arcs):
    """Draw a semicircular arc between two points with infinite rainbow pattern."""
    # Calculate center and radius
    center_x = (x1 + x2) / 2
    center_y = 0
    radius = abs(x2 - x1) / 2
    
    # Determine if arc goes up or down (alternate based on step number)
    direction = 1 if n % 2 == 0 else -1
    
    # Adaptive point count: fewer points for large sequences
    if total_arcs > 10000:
        num_points = 10
    elif total_arcs > 5000:
        num_points = 15
    elif total_arcs > 1000:
        num_points = 20
    elif total_arcs > 500:
        num_points = 30
    elif total_arcs > 200:
        num_points = 50
    else:
        num_points = 100
    
    # Create arc points
    theta = np.linspace(0, np.pi, num_points)
    x = center_x + radius * np.cos(theta)
    y = center_y + direction * radius * np.sin(theta)
    
    # Infinite rainbow pattern
    hue = (n * 0.1) % 1.0
    saturation = 0.9
    value = 0.9
    rgb = hsv_to_rgb([hue, saturation, value])
    
    ax.plot(x, y, color=rgb, linewidth=1.5, alpha=0.8)


def plot_sequence(sequence, output_file=None):
    """Plot the entire Recaman sequence at once."""
    print(f"Plotting {len(sequence):,} terms...")
    
    # Create figure
    fig = plt.figure(figsize=(16, 8))
    fig.patch.set_facecolor('white')
    ax = plt.axes([0.05, 0.15, 0.9, 0.8])
    
    # Draw all arcs
    total_arcs = len(sequence) - 1
    print("Drawing arcs...")
    for i in range(total_arcs):
        if i % 10000 == 0 and i > 0:
            print(f"  Progress: {i:,} / {total_arcs:,} arcs ({100*i/total_arcs:.1f}%)")
        draw_arc(ax, sequence[i], 0, sequence[i+1], 0, i, total_arcs)
    
    # Draw points (only if sequence is reasonably sized)
    x_points = sequence
    if len(x_points) <= 5000:
        y_points = [0] * len(x_points)
        ax.scatter(x_points[:-1], y_points[:-1], c='blue', s=30, zorder=5, alpha=0.6)
        ax.scatter(x_points[-1], y_points[-1], c='red', s=100, zorder=6, marker='*')
    
    # Set axis properties
    if len(x_points) > 0:
        margin = max(x_points) * 0.1
        ax.set_xlim(min(x_points) - margin, max(x_points) + margin)
        ax.set_ylim(-max(x_points) * 0.6, max(x_points) * 0.6)
    
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)
    ax.set_title(f'Recaman Sequence (n = {len(sequence) - 1:,})', 
                fontsize=14, fontweight='bold')
    ax.set_xlabel('Value', fontsize=12)
    ax.axhline(y=0, color='black', linewidth=0.5, linestyle='--', alpha=0.5)
    
    # Calculate and display statistics
    seen = set(sequence)
    max_seen = max(sequence)
    
    # Find lowest 5 missing
    missing = []
    i = 1
    while len(missing) < 5:
        if i not in seen:
            missing.append(i)
        i += 1
    
    stats_text = (f'Max value: {max_seen:,}\n'
                  f'Lowest 5 missing: {missing}')
    ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, 
            fontsize=10, verticalalignment='top', family='monospace',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))
    
    print("Rendering plot...")
    plt.tight_layout()
    
    if output_file:
        print(f"Saving to {output_file}...")
        plt.savefig(output_file, dpi=150, bbox_inches='tight')
        print(f"Saved!")
    else:
        plt.show()


def main():
    """Main function to plot a logged sequence."""
    parser = argparse.ArgumentParser(description='Plot a logged Recaman sequence')
    parser.add_argument('input_file', nargs='?', default='recaman_sequence.json',
                       help='Input JSON file (default: recaman_sequence.json)')
    parser.add_argument('-o', '--output', default=None,
                       help='Output image file (default: display interactively)')
    parser.add_argument('--max-terms', type=int, default=None,
                       help='Maximum number of terms to plot (default: all)')
    
    args = parser.parse_args()
    
    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"Error: File '{args.input_file}' not found.")
        print("First generate a sequence using: python recaman_logger.py")
        return
    
    print(f"Loading sequence from {args.input_file}...")
    with open(input_path, 'r') as f:
        sequence = json.load(f)
    
    if args.max_terms:
        sequence = sequence[:args.max_terms + 1]
        print(f"Limiting to first {args.max_terms:,} terms")
    
    print(f"Loaded {len(sequence):,} terms")
    plot_sequence(sequence, args.output)


if __name__ == "__main__":
    main()

