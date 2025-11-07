"""
Realtime plotter using matplotlib for genetic algorithm fitness evolution.

This module provides realtime plotting of GA fitness evolution using matplotlib.
It creates a 2x2 grid of subplots for the 4 parameter settings, with curves for
each dataset and crossover combination. The plot updates in real-time via a
multiprocessing.Queue, and saves the final plot as PNG when all runs complete.
"""

import matplotlib.pyplot as plt  # type: ignore
import time
import math
from typing import Tuple, List, Dict, Optional, Any
import numpy as np  # type: ignore

QtCore = None
try:
    import matplotlib  # type: ignore
    matplotlib.use('QtAgg')
    from PyQt5 import QtCore  # type: ignore
    HAS_QT = True
except ImportError:
    HAS_QT = False

CurveKey = Tuple[str, str, str]  # (setting, crossover, dataset)


class RealtimePlotter:
    """
    Matplotlib-based realtime plotter.

    - 2x4 grid: 4 plots (a,b,c,d) + 4 tables (Data1 uniform, Data1 pmx, Data2 uniform, Data2 pmx)
    - For each setting: 4 curves (Data1 uniform, Data2 uniform, Data1 pmx, Data2 pmx)
    - Consistent colors: uniform=blue, pmx=red; dataset: solid (Data1), dashed (Data2)
    - Consumes updates from a multiprocessing.Queue with tuples:
        (setting, crossover, dataset_name, generations[list[int]], best[list[float]], avg[list[float]])
    - Saves final plot as PNG when all runs complete
    """

    def __init__(self, progress_queue, results_dir, timestamp, total_combos):
        self.progress_queue = progress_queue
        self.results_dir = results_dir
        self.timestamp = timestamp
        plt.ion()  # Interactive mode
        plt.style.use('dark_background')  # Enable dark mode
        self.fig, self.axes = plt.subplots(3, 4, figsize=(40, 15))  # 3x4 grid: 5 plots + 4 tables
        # Add a suptitle and reserve top space so it doesn't overlap charts or tables
        self.fig.suptitle("GA Fitness Evolution (best fitness)", fontsize=16)
        
        try:
            self.fig.canvas.manager.set_window_title("GA Fitness Evolution")  # type: ignore
        except:
            pass
        
        if HAS_QT:
            try:
                self.fig.canvas.manager.window.setWindowFlags(  # type: ignore
                    self.fig.canvas.manager.window.windowFlags() & ~QtCore.Qt.WindowStaysOnTopHint  # type: ignore
                )
                # Do not activate window on show/draw to avoid focus stealing
                self.fig.canvas.manager.window.setAttribute(QtCore.Qt.WA_ShowWithoutActivating, True)  # type: ignore
            except:
                pass
        
        self.axes_dict = {}
        settings = ['a', 'b', 'c', 'd', 'e']
        settings_titles = {
            'a': 'Crossover 100%, Mutation 0%',
            'b': 'Crossover 100%, Mutation 10%',
            'c': 'Crossover 90%, Mutation 0%',
            'd': 'Crossover 90%, Mutation 10%',
            'e': 'Best: Crossover 60%, Mutation 10%'
        }
        # Layout 3x4 for plots
        for i, setting in enumerate(settings):
            row = i // 2
            col = i % 2
            if i == 4:
                row = 2
                col = 0
            ax = self.axes[row, col]
            ax.set_title(settings_titles[setting])
            ax.set_xlabel("Generation")
            ax.set_ylabel("Best fitness")
            ax.grid(True, alpha=0.3)
            self.axes_dict[setting] = ax

        # Lines for aggregated mean per combination (best solid, avg dashed)
        self.lines = {}
        # Shaded bands (±1 std) for best series per combination
        self.bands = {}
        colors = {
            ('uniform', 'Data1', 'best'): (0, 120, 215),
            ('uniform', 'Data1', 'avg'): (0, 120, 215),
            ('uniform', 'Data2', 'best'): (0, 200, 83),
            ('uniform', 'Data2', 'avg'): (0, 200, 83),
            ('pmx', 'Data1', 'best'): (220, 20, 60),
            ('pmx', 'Data1', 'avg'): (220, 20, 60),
            ('pmx', 'Data2', 'best'): (255, 165, 0),
            ('pmx', 'Data2', 'avg'): (255, 165, 0),
        }
        dashes = {
            'best': None,
            'avg': [4, 4]
        }
        for setting in settings:
            ax = self.axes_dict[setting]
            for crossover in ["uniform", "pmx"]:
                for dataset in ["Data1", "Data2"]:
                    # Mean lines
                    for typ in ["best", "avg"]:
                        color = tuple(c/255 for c in colors[(crossover, dataset, typ)])  # Normalize to 0-1
                        dash = dashes[typ]
                        line, = ax.plot([], [], color=color, linestyle='--' if dash else '-', linewidth=2, label=f"{dataset} {crossover} {typ} (mean)")
                        self.lines[(setting, crossover, dataset, typ)] = line
                    # Shaded band for best (±1 std)
                    color_best = tuple(c/255 for c in colors[(crossover, dataset, 'best')])
                    band = ax.fill_between([], [], [], color=color_best, alpha=0.15, linewidth=0)
                    self.bands[(setting, crossover, dataset, 'best')] = band
            ax.legend(fontsize='xx-small')

        # Table axes
        self.table_axes = {
            ('Data1', 'uniform'): self.axes[0, 2],
            ('Data1', 'pmx'): self.axes[0, 3],
            ('Data2', 'uniform'): self.axes[1, 2],
            ('Data2', 'pmx'): self.axes[1, 3]
        }
        for ax in self.table_axes.values():
            ax.axis('off')
        # Hide unused axes
        self.axes[2, 1].set_visible(False)
        self.axes[2, 2].set_visible(False)
        self.axes[2, 3].set_visible(False)

        # Reserve room for the suptitle; then fine-tune spacing between rows
        self.fig.tight_layout(rect=(0, 0, 1, 0.94))
        self.fig.subplots_adjust(top=0.90, hspace=0.4)

        self.current_values = {}  # (setting, crossover, dataset) -> {'best': float, 'avg': float}
        # Per-run series store for aggregation: (setting, crossover, dataset, typ)[run_id] -> (gens, values)
        self.series = {}

        self.start_time = None
        self.run_progress = {}  # key -> {'last_gen': int, 'last_update': float}
        self.completed_runs = set()
        self.total_runs = total_combos  # Track completion at the combo level
        self.last_progress_print = 0
        self.all_completed = False

        # Ensure the window appears immediately with axes rendered
        try:
            self.fig.canvas.draw_idle()
            if hasattr(self.fig.canvas, 'flush_events'):
                self.fig.canvas.flush_events()
            # Some backends require an explicit non-blocking show to create the window
            plt.show(block=False)
        except Exception:
            pass

    def _update_progress(self):
        current_time = time.time()
        if self.start_time is None:
            return False
        # Mark completed runs (no update for 30s)
        for key, data in list(self.run_progress.items()):
            if current_time - data['last_update'] > 30:
                self.completed_runs.add(key)
        # Compute average progress
        total_progress = 0.0
        for key, data in self.run_progress.items():
            if key in self.completed_runs:
                prog = 1.0
            else:
                prog = min(1.0, data['last_gen'] / 1000.0)
            total_progress += prog
        average_progress = total_progress / self.total_runs
        elapsed = current_time - self.start_time
        if average_progress > 0:
            est_total = elapsed / average_progress
            remaining = max(0, est_total - elapsed)
            print(f"\rProgress: {average_progress:.1%} | ETA: {remaining:.0f}s", end='', flush=True)
        else:
            print(f"\rProgress: 0.0% | ETA: unknown", end='', flush=True)
        if len(self.completed_runs) == self.total_runs and average_progress >= 1.0 and not self.all_completed:
            self.all_completed = True
            print("\nAll GA runs completed!")
            # Save the plot
            plt.style.use('default')  # Switch to light mode for saving
            self._update_table()  # Recreate table with light style
            self.fig.canvas.draw()
            image_path = f"{self.results_dir}/discovery_graph.png"
            self.fig.savefig(image_path, dpi=150, bbox_inches='tight')
            print(f"Realtime plot saved to: {image_path}")
            plt.close(self.fig)
            return True  # Signal to stop
        return False

    def _drain_queue(self):
        try:
            while True:
                item = self.progress_queue.get_nowait()
                if not isinstance(item, tuple) or len(item) not in (6, 7):
                    continue
                if len(item) == 6:
                    setting, crossover, dataset_name, generations, best, avg = item
                    run_id = 0
                else:
                    setting, crossover, dataset_name, generations, best, avg, run_id = item
                current_time = time.time()
                key = (setting, crossover, dataset_name)
                last_gen = generations[-1] if generations else 0
                self.run_progress[key] = {'last_gen': last_gen, 'last_update': current_time}
                if self.start_time is None:
                    self.start_time = current_time
                # Store per-run series
                for typ, vals in [('best', best), ('avg', avg)]:
                    skey = (setting, crossover, dataset_name, typ)
                    if skey not in self.series:
                        self.series[skey] = {}
                    self.series[skey][run_id] = (generations[:], vals[:])

                # Aggregate across runs and update mean/band
                self._update_aggregates(setting, crossover, dataset_name)
                
                # Update current values for table
                self.current_values[(setting, crossover, dataset_name)] = {
                    'best': best[-1] if best else 0.0,
                    'avg': avg[-1] if avg else 0.0
                }
        except:
            # Empty queue
            pass

    def _aggregate_mean_std(self, series_dict):
        """Compute mean and std across runs with forward-fill for early-stopped runs.

        Many runs end earlier due to dynamic stopping. To avoid a jagged/biased mean,
        we forward-fill each run with its last observed value so all runs contribute
        up to the max observed generation. This produces smoother aggregates and
        a stable band after some runs finish.

        Returns gens (1..N), mean, std where N is max series length across runs.
        """
        if not series_dict:
            return [], [], []
        max_len = 0
        for _, (gens, vals) in series_dict.items():
            max_len = max(max_len, len(vals))
        if max_len == 0:
            return [], [], []
        means = []
        stds = []
        gens_out = list(range(1, max_len + 1))
        for i in range(max_len):
            samples = []
            for _, (gens, vals) in series_dict.items():
                if not vals:
                    continue
                # Forward-fill past a run's end using its last value
                v = vals[i] if i < len(vals) else vals[-1]
                samples.append(v)
            if samples:
                arr = np.array(samples, dtype=float)
                means.append(float(np.mean(arr)))
                stds.append(float(np.std(arr)))
            else:
                means.append(np.nan)
                stds.append(0.0)
        return gens_out, means, stds

    def _update_aggregates(self, setting: str, crossover: str, dataset_name: str):
        """Update mean lines and std band for a given (setting, crossover, dataset)."""
        # Best aggregate
        best_key = (setting, crossover, dataset_name, 'best')
        avg_key = (setting, crossover, dataset_name, 'avg')

        gens_b, mean_b, std_b = self._aggregate_mean_std(self.series.get(best_key, {}))
        gens_a, mean_a, std_a = self._aggregate_mean_std(self.series.get(avg_key, {}))

        # Update mean lines
        line_best = self.lines.get(best_key)
        line_avg = self.lines.get(avg_key)
        if line_best is not None:
            line_best.set_data(gens_b, mean_b)
        if line_avg is not None:
            line_avg.set_data(gens_a, mean_a)

        # Update shaded band for best
        band_key = (setting, crossover, dataset_name, 'best')
        band = self.bands.get(band_key)
        ax = self.axes_dict[setting]
        # Remove existing band and recreate
        if band is not None:
            try:
                band.remove()
            except Exception:
                pass
        if gens_b:
            upper = [m + s for m, s in zip(mean_b, std_b)]
            lower = [m - s for m, s in zip(mean_b, std_b)]
            color = line_best.get_color() if line_best is not None else '#888888'
            new_band = ax.fill_between(gens_b, lower, upper, color=color, alpha=0.15, linewidth=0)
            self.bands[band_key] = new_band

        # Rescale axes
        ax.relim()
        ax.autoscale_view()

    def _update_table(self):
        settings_rates = {
            'a': (1.0, 0.0),
            'b': (1.0, 0.1),
            'c': (0.9, 0.0),
            'd': (0.9, 0.1),
            'e': (0.6, 0.1)
        }
        for combo in [('Data1', 'uniform'), ('Data1', 'pmx'), ('Data2', 'uniform'), ('Data2', 'pmx')]:
            table_ax = self.table_axes[combo]
            table_ax.clear()
            dataset, crossover = combo
            data = []
            for setting in ['a', 'b', 'c', 'd', 'e']:
                cr, mr = settings_rates[setting]
                key = (setting, crossover, dataset)
                vals = self.current_values.get(key, {'best': 0.0, 'avg': 0.0})
                label = f"{setting.upper()} ({cr*100:.0f}%, {mr*100:.0f}%)"
                data.append([label, f"{vals['best']:.4f}", f"{vals['avg']:.4f}"])
            table = table_ax.table(cellText=data, colLabels=['Setting', 'Best', 'Avg'], loc='center', cellLoc='center')
            table.auto_set_font_size(False)
            table.set_fontsize(9)
            # Stylize table
            widths = [0.5, 0.3, 0.3]  # Wider for more padding
            heights = [0.1] * (len(data) + 1)  # Even taller rows for more padding
            for (i, j), cell in table.get_celld().items():
                if j < len(widths):
                    cell.set_width(widths[j])
                if i < len(heights):
                    cell.set_height(heights[i])
                if i == 0:  # Header
                    cell.set_fontsize(10)
                    cell.set_text_props(weight='bold')
                elif j == 0:  # First column data
                    cell.set_fontsize(8)
                    cell.set_text_props(weight='bold')
                else:
                    cell.set_fontsize(8)
            table_ax.set_title(f"{dataset.upper()} {crossover.upper()}", fontsize=12, fontweight='bold')
            table_ax.axis('off')
            # Set dark mode colors for table cells
            for (i, j), cell in table.get_celld().items():
                if i == 0:  # Header
                    cell.set_facecolor('#444444')
                    cell._text.set_color('white')
                else:
                    cell.set_facecolor('#333333')
                    cell._text.set_color('white')

    def run(self):
        while True:
            self._drain_queue()
            self._update_table()
            if self._update_progress():
                break
            self.fig.canvas.draw_idle()
            if hasattr(self.fig.canvas, 'flush_events'):
                self.fig.canvas.flush_events()
            # Use plt.pause to service GUI event loop across backends
            plt.pause(0.05)


def start_realtime_plot(progress_queue, results_dir, timestamp, total_combos):
    plotter = RealtimePlotter(progress_queue, results_dir, timestamp, total_combos)
    plotter.run()
