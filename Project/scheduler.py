"""
Module 2: Greedy Scheduler (Shortest Job First - SJF)
Design and Analysis of Algorithms (DAA) Capstone Project

Algorithmic Principle:
- Objective: Minimize the average waiting time (AWT) across all submitted 3D print jobs.
- Greedy Choice Property: At any scheduling decision point, picking the job with the 
  shortest estimated execution time (t_i <= t_j for all j in pending queue) yields 
  the locally optimal choice that leads to the globally optimal total waiting time.
- Proof (Exchange Argument): Suppose an optimal schedule S has two adjacent jobs (A, B)
  where t_A > t_B. Swapping them decreases job B's waiting time by t_A while increasing
  job A's waiting time by only t_B. Since t_A > t_B, the net change in total waiting 
  time is (t_B - t_A) < 0. Thus, ordering by non-decreasing execution time strictly minimizes AWT.
"""

from datetime import datetime
from typing import List, Dict, Any, Tuple
from models import db, Printer, PrintJob

class GreedySJFScheduler:
    """
    Greedy Scheduler implementing Shortest Job First (SJF) with dynamic queue re-ordering
    and multi-printer assignment.
    """

    @staticmethod
    def get_ordered_queue() -> List[PrintJob]:
        """
        Retrieves all 'Pending' jobs sorted according to the Greedy SJF criterion:
        1. Primary Key: estimated_time_min ASC (Shortest Job First)
        2. Secondary Tie-breaker: submission_time ASC (FCFS tie-break for fairness)
        3. Tertiary Tie-breaker: id ASC
        """
        pending_jobs = PrintJob.query.filter_by(status='Pending').order_by(
            PrintJob.estimated_time_min.asc(),
            PrintJob.submission_time.asc(),
            PrintJob.id.asc()
        ).all()
        return pending_jobs

    @staticmethod
    def dispatch_next_job(db_session=None) -> Tuple[bool, str]:
        """
        Greedy multi-printer dispatch algorithm:
        1. Find all available (Idle) printers.
        2. If no printer is idle or no jobs are pending, nothing to dispatch.
        3. Match available printers greedily with the shortest pending jobs.
        """
        session = db_session or db.session
        
        # 1. Fetch available Idle printers
        idle_printers = Printer.query.filter_by(status='Idle').order_by(Printer.id.asc()).all()
        if not idle_printers:
            return False, "No idle printers available."

        # 2. Fetch pending jobs ordered by SJF
        pending_jobs = GreedySJFScheduler.get_ordered_queue()
        if not pending_jobs:
            return False, "Pending queue is empty."

        dispatched_count = 0
        now = datetime.now()

        # 3. Greedy Assignment Loop
        for printer, job in zip(idle_printers, pending_jobs):
            # Calculate actual waiting time spent in queue (in seconds)
            if job.submission_time:
                wait_sec = (now - job.submission_time).total_seconds()
            else:
                wait_sec = 0.0

            # Update job state
            job.status = 'In Progress'
            job.start_time = now
            job.waiting_time_sec = max(0.0, wait_sec)
            job.printer_id = printer.id

            # Update printer state
            printer.status = 'Printing'
            printer.current_job_id = job.id
            printer.progress_pct = 0.0
            printer.elapsed_seconds = 0.0

            dispatched_count += 1

        session.commit()
        return True, f"Successfully dispatched {dispatched_count} job(s) via Greedy SJF."

    @staticmethod
    def get_queue_projection() -> List[Dict[str, Any]]:
        """
        Calculates projected start times, waiting times, and queue ranking
        for all pending jobs based on the active printers' remaining print times.
        """
        pending_jobs = GreedySJFScheduler.get_ordered_queue()
        active_printers = Printer.query.filter_by(status='Printing').all()
        idle_printers = Printer.query.filter_by(status='Idle').all()
        
        server_free_times = [0.0] * len(idle_printers)
        
        for p in active_printers:
            if p.current_job:
                total_min = p.current_job.estimated_time_min
                done_fraction = (p.progress_pct or 0.0) / 100.0
                remaining_min = max(0.1, total_min * (1.0 - done_fraction))
                server_free_times.append(remaining_min)
            else:
                server_free_times.append(0.0)
                
        if not server_free_times:
            server_free_times = [0.0]

        projected_list = []
        for rank, job in enumerate(pending_jobs, start=1):
            server_free_times.sort()
            next_avail_min = server_free_times[0]
            
            projected_wait_min = next_avail_min
            server_free_times[0] += job.estimated_time_min
            
            job_dict = job.to_dict()
            job_dict['queue_rank'] = rank
            job_dict['projected_wait_min'] = round(projected_wait_min, 1)
            projected_list.append(job_dict)

        return projected_list

    @staticmethod
    def benchmark_sjf_vs_fcfs(job_records: List[PrintJob]) -> Dict[str, Any]:
        """
        Algorithmic Analysis Benchmark:
        Compares Shortest Job First (SJF) vs First-Come First-Served (FCFS)
        on the given set of jobs assuming a normalized single-server/multi-server queue.
        """
        if not job_records:
            return {
                "count": 0,
                "sjf_avg_wait_min": 0.0,
                "fcfs_avg_wait_min": 0.0,
                "sjf_avg_turnaround_min": 0.0,
                "fcfs_avg_turnaround_min": 0.0,
                "efficiency_gain_pct": 0.0,
                "comparison_data": []
            }

        fcfs_order = sorted(job_records, key=lambda x: (x.submission_time or datetime.min, x.id))
        sjf_order = sorted(job_records, key=lambda x: (x.estimated_time_min, x.submission_time or datetime.min))

        def compute_stats(ordered_list):
            cumulative_wait = 0.0
            wait_times = []
            turnaround_times = []
            for j in ordered_list:
                wait_times.append(cumulative_wait)
                turnaround_times.append(cumulative_wait + j.estimated_time_min)
                cumulative_wait += j.estimated_time_min
            return wait_times, turnaround_times

        fcfs_waits, fcfs_tat = compute_stats(fcfs_order)
        sjf_waits, sjf_tat = compute_stats(sjf_order)

        n = len(job_records)
        fcfs_avg_wait = sum(fcfs_waits) / n
        sjf_avg_wait = sum(sjf_waits) / n
        fcfs_avg_tat = sum(fcfs_tat) / n
        sjf_avg_tat = sum(sjf_tat) / n

        gain_pct = 0.0
        if fcfs_avg_wait > 0:
            gain_pct = ((fcfs_avg_wait - sjf_avg_wait) / fcfs_avg_wait) * 100.0

        comparison_points = []
        for i in range(min(15, n)):
            comparison_points.append({
                "job_name": sjf_order[i].file_name[:18],
                "burst_time": round(sjf_order[i].estimated_time_min, 1),
                "sjf_wait": round(sjf_waits[i], 1),
                "fcfs_wait": round(fcfs_waits[i], 1)
            })

        return {
            "count": n,
            "sjf_avg_wait_min": round(sjf_avg_wait, 2),
            "fcfs_avg_wait_min": round(fcfs_avg_wait, 2),
            "sjf_avg_turnaround_min": round(sjf_avg_tat, 2),
            "fcfs_avg_turnaround_min": round(fcfs_avg_tat, 2),
            "efficiency_gain_pct": round(gain_pct, 1),
            "comparison_data": comparison_points
        }
