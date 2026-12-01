"""
Real-Time Simulation Engine for 3D Printer Queue Manager
Simulates hardware printing progress, clock ticks, dynamic job completion,
and triggers the Greedy SJF Scheduler.
"""

import time
import threading
from datetime import datetime
from models import db, Printer, PrintJob
from scheduler import GreedySJFScheduler

class SimulationManager:
    def __init__(self, app=None):
        self.app = app
        self.is_running = False
        self.is_paused = False
        self.speed_multiplier = 30.0  # Default 30x (1 real sec = 30 simulated secs)
        self.thread = None
        self._lock = threading.Lock()

    def init_app(self, app):
        self.app = app
        self.speed_multiplier = app.config.get('DEFAULT_SPEED_MULTIPLIER', 30.0)

    def start(self):
        with self._lock:
            if not self.is_running:
                self.is_running = True
                self.thread = threading.Thread(target=self._run_loop, daemon=True)
                self.thread.start()

    def stop(self):
        with self._lock:
            self.is_running = False

    def pause(self):
        with self._lock:
            self.is_paused = True

    def resume(self):
        with self._lock:
            self.is_paused = False

    def set_speed(self, multiplier: float):
        with self._lock:
            self.speed_multiplier = max(1.0, min(300.0, float(multiplier)))

    def _run_loop(self):
        """Continuous background tick loop."""
        while self.is_running:
            try:
                if not self.is_paused and self.app:
                    with self.app.app_context():
                        self._tick()
            except Exception as e:
                print(f"[Simulation Error] {e}")
            time.sleep(1.0)

    def _tick(self):
        """Executes a single simulation tick (1 second real time)."""
        active_printers = Printer.query.filter_by(status='Printing').all()
        jobs_finished = False

        for printer in active_printers:
            job = printer.current_job
            if not job:
                printer.status = 'Idle'
                printer.progress_pct = 0.0
                printer.elapsed_seconds = 0.0
                continue

            dt_simulated_sec = 1.0 * self.speed_multiplier
            printer.elapsed_seconds += dt_simulated_sec

            total_job_duration_sec = max(6.0, job.estimated_time_min * 60.0)
            progress = (printer.elapsed_seconds / total_job_duration_sec) * 100.0
            printer.progress_pct = min(100.0, progress)

            if printer.progress_pct >= 100.0:
                self._complete_job(printer, job)
                jobs_finished = True

        db.session.commit()

        idle_count = Printer.query.filter_by(status='Idle').count()
        pending_count = PrintJob.query.filter_by(status='Pending').count()
        if (jobs_finished or idle_count > 0) and pending_count > 0:
            GreedySJFScheduler.dispatch_next_job(db.session)

    def _complete_job(self, printer: Printer, job: PrintJob):
        """Marks a job as completed and frees up the assigned 3D printer."""
        now = datetime.now()
        job.status = 'Completed'
        job.completion_time = now

        if job.submission_time:
            job.turnaround_time_sec = max(0.0, (now - job.submission_time).total_seconds())
        else:
            job.turnaround_time_sec = (job.estimated_time_min * 60.0)

        printer.total_jobs_completed += 1
        printer.total_print_time_min += job.estimated_time_min
        printer.status = 'Idle'
        printer.current_job_id = None
        printer.progress_pct = 0.0
        printer.elapsed_seconds = 0.0

    def force_finish_job(self, job_id: int):
        """Developer/Demo utility: Instantly finish an active job."""
        if not self.app:
            return False
        with self.app.app_context():
            job = PrintJob.query.get(job_id)
            if job and job.status == 'In Progress' and job.assigned_printer:
                self._complete_job(job.assigned_printer, job)
                db.session.commit()
                GreedySJFScheduler.dispatch_next_job(db.session)
                return True
            return False

sim_manager = SimulationManager()
