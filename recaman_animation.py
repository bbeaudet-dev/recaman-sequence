"""
Recaman Sequence Animation

The Recaman sequence is defined by:
- a(0) = 0
- For n > 0: a(n) = a(n-1) - n if that value is positive and not already in the sequence,
  otherwise a(n) = a(n-1) + n

This script creates an animated visualization showing arcs connecting consecutive terms.
"""

import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Button
from matplotlib.colors import hsv_to_rgb
import numpy as np


class RecamanAnimation:
    """Class to manage the Recaman sequence animation state."""
    
    def __init__(self):
        self.sequence = [0]
        self.seen = {0}
        self.running = True
        self.current_n = 0
        self.max_seen = 0
        self.previous_max_seen = 0
        self.previous_missing_10 = []
        self.flash_value = None
        self.flash_frames = 0
        self.flash_max_value = None
        self.flash_max_frames = 0
        
    def get_next_term(self):
        """Generate the next term in the Recaman sequence."""
        if not self.running:
            return None
            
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
        """Find the lowest 5 positive integers not in the sequence.
        Optimized: cache the last checked position to avoid re-checking.
        """
        missing = []
        # Start from 1, but we can optimize by caching if needed
        # For now, this is fast enough (O(n) where n is typically small)
        i = 1
        while len(missing) < 5:
            if i not in self.seen:
                missing.append(i)
            i += 1
        return missing
    
    def stop(self, event):
        """Stop the animation."""
        self.running = False


def draw_arc(ax, x1, y1, x2, y2, n, total_arcs):
    """Draw a semicircular arc between two points with infinite rainbow pattern.
    Optimized: reduces point count for large sequences to improve performance.
    """
    # Calculate center and radius
    center_x = (x1 + x2) / 2
    center_y = 0
    radius = abs(x2 - x1) / 2
    
    # Determine if arc goes up or down (alternate based on step number)
    direction = 1 if n % 2 == 0 else -1
    
    # Adaptive point count: fewer points for large sequences to improve performance
    # This is a major bottleneck - reducing points significantly speeds things up
    if total_arcs > 1000:
        num_points = 20  # Very few points for very large sequences
    elif total_arcs > 500:
        num_points = 30
    elif total_arcs > 200:
        num_points = 50
    else:
        num_points = 100  # Full resolution for small sequences
    
    # Create arc points
    theta = np.linspace(0, np.pi, num_points)
    x = center_x + radius * np.cos(theta)
    y = center_y + direction * radius * np.sin(theta)
    
    # Infinite rainbow pattern using HSV color space
    # Hue cycles from 0 to 1 (0-360 degrees), saturation and value are fixed
    hue = (n * 0.1) % 1.0  # Multiply by 0.1 to get nice color transitions
    saturation = 0.9
    value = 0.9
    rgb = hsv_to_rgb([hue, saturation, value])
    
    ax.plot(x, y, color=rgb, linewidth=1.5, alpha=0.8)


def animate_recaman(frame, ax, recaman, anim):
    """Animation function called for each frame."""
    if not recaman.running:
        return
    
    # Get current top 5 missing before generating next term
    current_missing_5 = recaman.find_lowest_5_missing()
    
    # Store previous max before generating next term
    previous_max = recaman.max_seen
    
    # Generate next term
    new_term = recaman.get_next_term()
    
    # Check if the new term was in the top 5 missing (flash effect!)
    if new_term is not None and new_term in current_missing_5:
        recaman.flash_value = new_term
        recaman.flash_frames = 10  # Flash for 10 frames
    
    # Check if max value increased (flash effect!)
    if recaman.max_seen > previous_max:
        recaman.flash_max_value = recaman.max_seen
        recaman.flash_max_frames = 10  # Flash for 10 frames
    
    # Update previous missing list for next frame
    recaman.previous_missing_10 = current_missing_5
    
    # Decrease flash frames
    if recaman.flash_frames > 0:
        recaman.flash_frames -= 1
    if recaman.flash_max_frames > 0:
        recaman.flash_max_frames -= 1
    
    if len(recaman.sequence) < 2:
        return
    
    ax.clear()
    
    # Draw arcs up to current term
    # Pass total_arcs for adaptive point count optimization
    total_arcs = len(recaman.sequence) - 1
    for i in range(total_arcs):
        draw_arc(ax, recaman.sequence[i], 0, recaman.sequence[i+1], 0, i, total_arcs)
    
    # Draw points
    # Performance note: For very large sequences, we could skip drawing all points
    # and only draw the most recent ones, but for now we draw all for completeness
    x_points = recaman.sequence
    y_points = [0] * len(x_points)
    
    # Highlight the most recent point
    if len(x_points) > 0:
        # Only draw all points if sequence is reasonably sized (performance optimization)
        if len(x_points) <= 5000:
            ax.scatter(x_points[:-1], y_points[:-1], c='blue', s=30, zorder=5, alpha=0.6)
        ax.scatter(x_points[-1], y_points[-1], c='red', s=100, zorder=6, marker='*')
    
    # Subtle vertical line flash effect when a top 10 missing number is added
    if recaman.flash_value is not None and recaman.flash_frames > 0:
        flash_alpha = recaman.flash_frames / 10.0
        
        # Find the position of the flashed value
        if recaman.flash_value in x_points:
            flash_x = recaman.flash_value
            
            # Get y limits for vertical line
            if len(x_points) > 0:
                y_max = max(x_points) * 0.6
            else:
                y_max = 10
            
            # Draw subtle vertical line that fades
            ax.axvline(x=flash_x, ymin=0.1, ymax=0.9, 
                      color='yellow', linewidth=3, alpha=flash_alpha * 0.6, 
                      linestyle='-', zorder=10)
    
    # Subtle vertical line flash effect when max value increases
    if recaman.flash_max_value is not None and recaman.flash_max_frames > 0:
        flash_alpha = recaman.flash_max_frames / 10.0
        
        # Find the position of the max value
        flash_x = recaman.flash_max_value
        
        # Draw subtle vertical line that fades
        ax.axvline(x=flash_x, ymin=0.1, ymax=0.9, 
                  color='cyan', linewidth=3, alpha=flash_alpha * 0.6, 
                  linestyle='-', zorder=10)
    
    # Set axis properties
    if len(x_points) > 0:
        margin = max(x_points) * 0.1
        ax.set_xlim(min(x_points) - margin, max(x_points) + margin)
        ax.set_ylim(-max(x_points) * 0.6, max(x_points) * 0.6)
    
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)
    ax.set_title(f'Recaman Sequence (n = {recaman.current_n})', 
                fontsize=14, fontweight='bold')
    ax.set_xlabel('Value', fontsize=12)
    ax.axhline(y=0, color='black', linewidth=0.5, linestyle='--', alpha=0.5)
    
    # Display lowest 5 missing numbers on separate row (below title area)
    missing_5 = recaman.find_lowest_5_missing()
    missing_text = 'Lowest 5 numbers NOT in sequence: ' + ', '.join(map(str, missing_5))
    
    # Add flash effect to missing numbers text box
    missing_box_alpha = 0.9
    missing_box_color = 'wheat'
    if recaman.flash_frames > 0:
        flash_alpha = recaman.flash_frames / 10.0
        missing_box_alpha = 0.9 + (flash_alpha * 0.1)
        missing_box_color = 'yellow'
    
    ax.text(0.02, 0.92, missing_text, transform=ax.transAxes, 
            fontsize=10, verticalalignment='top', family='monospace',
            bbox=dict(boxstyle='round', facecolor=missing_box_color, alpha=missing_box_alpha))
    
    # Display MAX value seen on row below
    max_text = f'MAX value seen: {recaman.max_seen}'
    # Add flash effect to text box when max increases
    max_box_alpha = 0.9
    max_box_color = 'lightblue'
    if recaman.flash_max_frames > 0:
        flash_alpha = recaman.flash_max_frames / 10.0
        max_box_alpha = 0.9 + (flash_alpha * 0.1)  # Slight brightness increase
        max_box_color = 'cyan'  # Flash color
    
    ax.text(0.02, 0.84, max_text, transform=ax.transAxes, 
            fontsize=10, verticalalignment='top', family='monospace',
            fontweight='bold',
            bbox=dict(boxstyle='round', facecolor=max_box_color, alpha=max_box_alpha, edgecolor='blue', linewidth=2))
    
    # Adjust animation speed: slow for first 100, then as fast as possible
    if recaman.current_n <= 100:
        # Slow and steady for first 100 terms so you can see the pattern form
        interval = 100  # 100ms = nice and visible
    else:
        # After 100, go as fast as computationally possible
        # PERFORMANCE BOTTLENECKS (in order of impact):
        # 1. Matplotlib rendering - Drawing all the arcs is the BIGGEST bottleneck
        #    - Each arc uses 20-100 points (adaptive based on sequence size)
        #    - With 10,000 terms = 10,000 arcs = 200,000-1,000,000 points to render
        #    - ax.clear() + full redraw every frame is expensive
        #    - This is typically 10-100x slower than Python computation
        # 2. Python overhead - Loop iterations, function calls (minor bottleneck)
        #    - Finding lowest 5 missing: O(n) where n is usually small
        #    - Sequence generation: O(1) per term (very fast)
        # 3. Your computer - CPU/GPU for rendering (hardware dependent)
        #    - Faster CPU = faster matplotlib rendering
        #    - GPU acceleration not used by matplotlib (CPU-only)
        # Setting to 0.1ms - matplotlib will go as fast as it can render
        interval = 0.1
    
    # Update animation interval
    # Note: matplotlib has a practical minimum around 1-5ms due to rendering time
    # The actual frame rate will be limited by how fast matplotlib can draw
    # Typical speeds: 10-100 FPS depending on sequence size and your hardware
    anim.event_source.interval = max(0.1, interval)


def main():
    """Main function to create and display the animation."""
    print("Starting Recaman sequence animation...")
    print("Click 'End' button to stop the animation.")
    
    # Create Recaman state
    recaman = RecamanAnimation()
    
    # Create figure and axis - make it wider
    fig = plt.figure(figsize=(16, 8))
    fig.patch.set_facecolor('white')
    
    # Create main plot area taking up most of the space
    ax = plt.axes([0.05, 0.15, 0.9, 0.8])  # [left, bottom, width, height]
    
    # Create End button
    ax_button = plt.axes([0.45, 0.02, 0.1, 0.05])
    button = Button(ax_button, 'End', color='lightcoral', hovercolor='red')
    button.on_clicked(recaman.stop)
    
    # Create animation - use a generator for infinite frames
    def frame_generator():
        frame = 0
        while recaman.running:
            yield frame
            frame += 1
    
    # Use a list to hold anim reference so it can be accessed in closure
    anim_ref = [None]
    
    # Create animation function that can access anim_ref
    def animate_wrapper(frame):
        return animate_recaman(frame, ax, recaman, anim_ref[0])
    
    # Create animation
    anim = animation.FuncAnimation(
        fig, 
        animate_wrapper,
        frames=frame_generator(),
        interval=100,  # Initial interval (slow for first 100 terms)
        repeat=False,
        blit=False,
        cache_frame_data=False  # Disable caching for better performance at high speeds
    )
    
    # Store anim reference so animate_recaman can update interval
    anim_ref[0] = anim
    
    plt.show()


if __name__ == "__main__":
    main()

