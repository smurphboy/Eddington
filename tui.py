import os
from collections import defaultdict
from pathlib import Path
from textual.app import App, ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Button, Input, Label, RadioSet, RadioButton, RichLog, ProgressBar
from textual.worker import Worker, WorkerState
from eddington_core import get_activity_data, calculate_eddington_number, calculate_needed_for_next

LAST_DIR_FILE = Path.home() / ".eddington_last_dir"

class EddingtonApp(App):
    CSS = """
    Screen {
        align: center middle;
    }

    Container {
        width: 80%;
        height: 90%;
        border: solid green;
        padding: 1;
    }

    #input-container {
        height: auto;
        margin-bottom: 1;
    }

    #options-container {
        height: auto;
        margin-bottom: 1;
    }

    #results-log {
        height: 1fr;
        border: solid white;
        background: $surface;
        margin-bottom: 1;
    }
    
    #buttons-container {
        height: auto;
        align: center middle;
    }

    Button {
        width: 45%;
        margin: 1;
    }
    
    ProgressBar {
        margin-bottom: 1;
        display: none;
    }
    
    ProgressBar.-visible {
        display: block;
    }
    """

    BINDINGS = [
        ("escape", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Container(
            Vertical(
                Label("Directory containing .fit files:"),
                Input(placeholder="/path/to/fit/files", id="dir-input"),
                id="input-container"
            ),
            Vertical(
                Label("Units:"),
                RadioSet(
                    RadioButton("Miles", id="miles"),
                    RadioButton("Kilometers", id="km"),
                    RadioButton("Both", id="both", value=True),
                    id="unit-selector"
                ),
                id="options-container"
            ),
            Horizontal(
                Button("Calculate", variant="primary", id="calc-btn"),
                Button("Exit", variant="error", id="exit-btn"),
                id="buttons-container"
            ),
            ProgressBar(id="progress-bar", show_eta=True),
            RichLog(id="results-log", highlight=True, markup=True)
        )
        yield Footer()

    def on_mount(self) -> None:
        # Load last directory
        if LAST_DIR_FILE.exists():
            try:
                last_dir = LAST_DIR_FILE.read_text().strip()
                if last_dir:
                    self.query_one("#dir-input", Input).value = last_dir
            except Exception:
                pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "exit-btn":
            self.exit()
            return

        if event.button.id == "calc-btn":
            raw_directory = self.query_one("#dir-input", Input).value
            # Expand ~ to user home directory
            directory = os.path.expanduser(raw_directory)
            
            if not directory or not os.path.isdir(directory):
                self.query_one("#results-log", RichLog).write(f"[red]Error: Invalid directory: {directory}[/red]")
                return
            
            # Save directory
            try:
                LAST_DIR_FILE.write_text(raw_directory)
            except Exception:
                pass
            
            self.query_one("#results-log", RichLog).clear()
            self.query_one("#results-log", RichLog).write(f"Scanning {directory}...")
            self.query_one("#calc-btn", Button).disabled = True
            
            # Reset and show progress bar
            pbar = self.query_one("#progress-bar", ProgressBar)
            pbar.update(total=None, progress=0)
            pbar.add_class("-visible")
            
            self.run_worker(self.calculate_eddington_thread_wrapper(directory), thread=True)

    def calculate_eddington_thread_wrapper(self, directory):
        # Wrapper to pass to run_worker
        def work():
            self.calculate_eddington_thread(directory)
        return work

    def calculate_eddington_thread(self, directory: str):
        # This will run in a worker thread
        daily_totals_meters = defaultdict(float)
        fit_files = []
        
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.lower().endswith('.fit'):
                    fit_files.append(os.path.join(root, file))
        
        if not fit_files:
            self.call_from_thread(self.query_one("#results-log", RichLog).write, "[yellow]No .fit files found.[/yellow]")
            return

        self.call_from_thread(self.query_one("#results-log", RichLog).write, f"Found {len(fit_files)} files. Processing...")
        
        # Update progress bar total
        self.call_from_thread(self.update_progress_total, len(fit_files))
        
        file_count = 0
        for i, file_path in enumerate(fit_files):
            result = get_activity_data(file_path)
            if result:
                date, meters = result
                daily_totals_meters[date] += meters
                file_count += 1
            
            # Update progress
            self.call_from_thread(self.update_progress_advance, 1)

        self.call_from_thread(self.show_results, daily_totals_meters, file_count)

    def update_progress_total(self, total):
        self.query_one("#progress-bar", ProgressBar).update(total=total)

    def update_progress_advance(self, amount):
        self.query_one("#progress-bar", ProgressBar).advance(amount)

    def show_results(self, daily_totals_meters, file_count):
        # Hide progress bar when done
        self.query_one("#progress-bar", ProgressBar).remove_class("-visible")
        
        log = self.query_one("#results-log", RichLog)
        log.write(f"\n[green]Processed {file_count} valid activity files.[/green]")
        log.write(f"Found {len(daily_totals_meters)} unique days with activity.")
        
        if not daily_totals_meters:
            log.write("No valid data found.")
            self.query_one("#calc-btn", Button).disabled = False
            return

        daily_miles = [m * 0.000621371 for m in daily_totals_meters.values()]
        daily_km = [m * 0.001 for m in daily_totals_meters.values()]
        
        selected_unit = self.query_one("#unit-selector", RadioSet).pressed_button.id
        
        if selected_unit in ["miles", "both"]:
            e_miles = calculate_eddington_number(daily_miles)
            needed_miles = calculate_needed_for_next(daily_miles, e_miles)
            log.write(f"\n[bold]Your Eddington Number (Miles) is: {e_miles}[/bold]")
            log.write(f"(You have cycled {e_miles} miles on {e_miles} days)")
            log.write(f"To reach {e_miles + 1}, you need {needed_miles} more days of {e_miles + 1} miles or more.")

        if selected_unit in ["km", "both"]:
            e_km = calculate_eddington_number(daily_km)
            needed_km = calculate_needed_for_next(daily_km, e_km)
            log.write(f"\n[bold]Your Eddington Number (Km) is: {e_km}[/bold]")
            log.write(f"(You have cycled {e_km} km on {e_km} days)")
            log.write(f"To reach {e_km + 1}, you need {needed_km} more days of {e_km + 1} km or more.")
            
        self.query_one("#calc-btn", Button).disabled = False

    def on_worker_state_changed(self, event: Worker.StateChanged) -> None:
        if event.worker.is_finished:
             self.query_one("#calc-btn", Button).disabled = False

if __name__ == "__main__":
    app = EddingtonApp()
    app.run()
