"""
Single-run GA tester with realtime plotting.

Edit the parameters below, then run:
    python src/test.py

This shows a single live plot (best and avg fitness) and a small table of
current values, updating in realtime while the GA runs.
"""

import os
import datetime
import threading
from multiprocessing import Manager
from typing import Optional, List

import matplotlib.pyplot as plt  # type: ignore

from util.ga import genetic_algorithm, load_data


# ======= CONFIG: Easy-to-edit parameters =======
DATASET_NAME = "Data2"          # 'Data1' or 'Data2'
CROSSOVER_TYPE = "pmx"          # 'uniform' or 'pmx'
CROSSOVER_RATE = 0.9             # 0.0 .. 1.0
MUTATION_RATE = 0.1              # 0.0 .. 1.0
MAX_GENERATIONS = 1000
POPULATION_SIZE = 200
RANDOM_SEED = 42
PATIENCE = 50
EPSILON = 1e-4
DYNAMIC_STOP = True
# ===============================================


class SingleRunPlotter:
    """Realtime single-run GA plotter.

    Consumes queue updates of the form:
      (setting, crossover, dataset_name, generations, best, avg[, run_id])
    and updates a single chart + a small table.
    """

    def __init__(self, progress_queue, title: str, save_dir: str, timestamp: str):
        self.q = progress_queue
        self.title = title
        self.save_dir = save_dir
        self.timestamp = timestamp

        plt.ion()
        plt.style.use('dark_background')
        self.fig, (self.ax_plot, self.ax_table) = plt.subplots(1, 2, figsize=(14, 6))
        self.fig.suptitle(self.title, fontsize=14)

        # Plot setup
        self.ax_plot.set_xlabel("Generation")
        self.ax_plot.set_ylabel("Fitness (lower is better)")
        self.ax_plot.grid(True, alpha=0.3)
        (self.line_best,) = self.ax_plot.plot([], [], label="Best", color="#4FC3F7", linewidth=2)
        (self.line_avg,) = self.ax_plot.plot([], [], label="Avg", color="#F06292", linestyle="--", linewidth=2)
        self.ax_plot.legend(loc="upper right")

        # Table setup
        self.ax_table.axis('off')
        self.table = None

        # State
        self.last_gens: List[int] = []
        self.last_best: List[float] = []
        self.last_avg: List[float] = []

        try:
            self.fig.canvas.draw_idle()
            if hasattr(self.fig.canvas, 'flush_events'):
                self.fig.canvas.flush_events()
            plt.show(block=False)
        except Exception:
            pass

    def _drain_queue(self):
        updated = False
        while True:
            try:
                item = self.q.get_nowait()
            except Exception:
                break
            if not isinstance(item, tuple) or len(item) not in (6, 7):
                continue
            if len(item) == 6:
                _, _, _, generations, best, avg = item
            else:
                _, _, _, generations, best, avg, _ = item
            # Keep the latest
            self.last_gens = list(generations)
            self.last_best = list(best)
            self.last_avg = list(avg)
            updated = True
        return updated

    def _update_plot(self):
        self.line_best.set_data(self.last_gens, self.last_best)
        self.line_avg.set_data(self.last_gens, self.last_avg)
        self.ax_plot.relim()
        self.ax_plot.autoscale_view()

    def _update_table(self):
        # Create/refresh a tiny table with latest numbers
        self.ax_table.clear()
        self.ax_table.axis('off')
        best_val = self.last_best[-1] if self.last_best else 0.0
        avg_val = self.last_avg[-1] if self.last_avg else 0.0
        gen_val = self.last_gens[-1] if self.last_gens else 0
        data = [
            ["Generation", f"{gen_val}"],
            ["Best", f"{best_val:.6f}"],
            ["Avg", f"{avg_val:.6f}"],
        ]
        table = self.ax_table.table(cellText=data, colLabels=["Metric", "Value"], loc='center', cellLoc='center')
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        for (i, j), cell in table.get_celld().items():
            if i == 0:  # header
                cell.set_facecolor('#444444')
            else:
                cell.set_facecolor('#333333')
        self.table = table

    def run(self, ga_thread: threading.Thread):
        # Run until GA thread ends and queue is drained
        while ga_thread.is_alive() or True:
            updated = self._drain_queue()
            if updated:
                self._update_plot()
                self._update_table()
            self.fig.canvas.draw_idle()
            if hasattr(self.fig.canvas, 'flush_events'):
                self.fig.canvas.flush_events()
            plt.pause(0.05)
            if not ga_thread.is_alive():
                # Once GA ends, wait briefly to drain any trailing updates, then exit
                trailing = False
                while True:
                    upd = self._drain_queue()
                    trailing = trailing or upd
                    if not upd:
                        break
                break

        # Save final image
        try:
            save_path = os.path.join(self.save_dir, f"single_run_{self.timestamp}.png")
            plt.style.use('default')
            self.fig.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"Saved plot to: {save_path}")
        except Exception:
            pass
        finally:
            try:
                plt.close(self.fig)
            except Exception:
                pass


def run_single():
    # Resolve paths and data
    data_path = os.path.join(os.path.dirname(__file__), '..', 'data', f'{DATASET_NAME}.txt')
    key_len, encrypted = load_data(data_path)
    print(f"Loaded {DATASET_NAME}: key length = {key_len}, ciphertext length = {len(encrypted)}")

    # Prepare results dir
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    results_root = os.path.join(os.path.dirname(__file__), '..', 'results', 'Tests')
    exp_dir = os.path.join(results_root, f'single_{timestamp}')
    os.makedirs(exp_dir, exist_ok=True)

    # Manager queue for realtime updates
    with Manager() as manager:
        progress_queue = manager.Queue()

        # Run GA in background thread so plotting can stay on main thread
        result_holder = {}

        def run_ga():
            best_chromosome, best_series, avg_series = genetic_algorithm(
                crossover_rate=CROSSOVER_RATE,
                mutation_rate=MUTATION_RATE,
                encrypted_text=encrypted,
                chrom_length=key_len,
                crossover_type=CROSSOVER_TYPE,
                progress_queue=progress_queue,
                setting='single',
                dataset_name_arg=DATASET_NAME,
                max_gen=MAX_GENERATIONS,
                pop_size=POPULATION_SIZE,
                seed=RANDOM_SEED,
                patience=PATIENCE,
                epsilon=EPSILON,
                dynamic_stop=DYNAMIC_STOP
            )
            result_holder['best_chromosome'] = best_chromosome
            result_holder['best_series'] = best_series
            result_holder['avg_series'] = avg_series

        ga_thread = threading.Thread(target=run_ga, daemon=True)
        ga_thread.start()

        title = f"Single GA - {DATASET_NAME} | {CROSSOVER_TYPE} | CR={CROSSOVER_RATE}, MR={MUTATION_RATE}"
        plotter = SingleRunPlotter(progress_queue, title, exp_dir, timestamp)
        plotter.run(ga_thread)

    # Print brief summary
    best_series = result_holder.get('best_series') or []
    avg_series = result_holder.get('avg_series') or []
    if best_series:
        print(f"Final best: {best_series[-1]:.6f} | Final avg: {avg_series[-1]:.6f} | Generations: {len(best_series)}")
    else:
        print("No series data captured.")


def main():
    print("GA Single Test Runner")
    print("=" * 50)
    run_single()


if __name__ == "__main__":
    main()
