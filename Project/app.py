"""
3D Printer Queue Manager - Main Flask Web Application
DAA Capstone Project
Team: POLNATI ABHIRAMA KRISHNA, OBILI SAI NIKIL, PRANAV A S, 192524281
"""

import os
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, Response
from config import Config
from models import db, Printer, PrintJob
from scheduler import GreedySJFScheduler
from simulation import sim_manager

def create_app(config_override=None, seed=True):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_override:
        app.config.update(config_override)

    db.init_app(app)
    sim_manager.init_app(app)

    with app.app_context():
        db.create_all()
        if seed:
            seed_initial_data()
        sim_manager.start()

    # Register routes
    register_routes(app)
    return app


def seed_initial_data():
    """Seeds default 3D printers and benchmark sample jobs if database is empty."""
    if Printer.query.count() == 0:
        default_printers = [
            Printer(name="Prusa i3 MK3S+ (Alpha)", model="Prusa Research MK3S+", status="Idle"),
            Printer(name="Bambu Lab X1-Carbon (Beta)", model="Bambu Lab X1-C", status="Idle"),
            Printer(name="Creality Ender 3 V2 (Gamma)", model="Creality Ender 3 V2", status="Idle"),
            Printer(name="Ultimaker S5 Pro (Delta)", model="Ultimaker S5 Dual", status="Idle")
        ]
        db.session.add_all(default_printers)
        db.session.commit()

    if PrintJob.query.count() == 0:
        base_time = datetime.now() - timedelta(minutes=45)
        # Seed completed historical jobs for immediate analytics
        completed_samples = [
            PrintJob(
                user_name="Polnati Abhirama", student_id="192524201", file_name="geartrain_gearbox.stl",
                file_size_mb=12.4, estimated_time_min=18.0, material_type="PLA",
                infill_percentage=20, layer_height=0.20, status="Completed",
                submission_time=base_time - timedelta(minutes=60),
                start_time=base_time - timedelta(minutes=58),
                completion_time=base_time - timedelta(minutes=40),
                waiting_time_sec=120.0, turnaround_time_sec=1200.0, printer_id=1
            ),
            PrintJob(
                user_name="Sai Nikil", student_id="192524202", file_name="quadcopter_motor_mount.stl",
                file_size_mb=8.1, estimated_time_min=25.0, material_type="PETG",
                infill_percentage=40, layer_height=0.16, status="Completed",
                submission_time=base_time - timedelta(minutes=55),
                start_time=base_time - timedelta(minutes=50),
                completion_time=base_time - timedelta(minutes=25),
                waiting_time_sec=300.0, turnaround_time_sec=1800.0, printer_id=2
            ),
            PrintJob(
                user_name="Pranav A S", student_id="192524203", file_name="sensor_enclosure_lid.stl",
                file_size_mb=4.6, estimated_time_min=12.0, material_type="ABS",
                infill_percentage=30, layer_height=0.20, status="Completed",
                submission_time=base_time - timedelta(minutes=45),
                start_time=base_time - timedelta(minutes=42),
                completion_time=base_time - timedelta(minutes=30),
                waiting_time_sec=180.0, turnaround_time_sec=900.0, printer_id=3
            )
        ]
        db.session.add_all(completed_samples)

        # Seed initial pending jobs with varied print times to highlight Greedy SJF sorting
        pending_samples = [
            PrintJob(user_name="Arun Kumar", student_id="192524210", file_name="drone_propeller_guard.stl",
                     file_size_mb=6.2, estimated_time_min=35.0, material_type="PLA", infill_percentage=25, layer_height=0.20, status="Pending",
                     submission_time=base_time + timedelta(minutes=5)),
            PrintJob(user_name="Deepak Raj", student_id="192524211", file_name="micro_keychain_token.stl",
                     file_size_mb=1.5, estimated_time_min=8.0, material_type="PLA", infill_percentage=15, layer_height=0.20, status="Pending",
                     submission_time=base_time + timedelta(minutes=6)),
            PrintJob(user_name="Meera Nair", student_id="192524212", file_name="robotic_gripper_finger.stl",
                     file_size_mb=15.0, estimated_time_min=45.0, material_type="PETG", infill_percentage=50, layer_height=0.16, status="Pending",
                     submission_time=base_time + timedelta(minutes=8)),
            PrintJob(user_name="Kavya Patel", student_id="192524213", file_name="cable_clip_holder.stl",
                     file_size_mb=2.1, estimated_time_min=14.0, material_type="ABS", infill_percentage=20, layer_height=0.20, status="Pending",
                     submission_time=base_time + timedelta(minutes=10)),
            PrintJob(user_name="Vikram Singh", student_id="192524214", file_name="vibration_damper_foot.stl",
                     file_size_mb=3.8, estimated_time_min=10.0, material_type="TPU", infill_percentage=35, layer_height=0.20, status="Pending",
                     submission_time=base_time + timedelta(minutes=12))
        ]
        db.session.add_all(pending_samples)
        db.session.commit()

        # Perform initial greedy dispatch to occupy idle printers
        GreedySJFScheduler.dispatch_next_job(db.session)


def register_routes(app):
    @app.before_request
    def ensure_database():
        try:
            Printer.query.limit(1).all()
        except Exception:
            db.create_all()
            seed_initial_data()

    @app.context_processor
    def inject_metadata():
        return {
            "project_title": app.config.get("PROJECT_TITLE", "3D Printer Queue Manager"),
            "team_members": app.config.get("TEAM_MEMBERS", [])
        }

    @app.route('/')
    def index():
        printers = Printer.query.order_by(Printer.id.asc()).all()
        pending_jobs = GreedySJFScheduler.get_queue_projection()
        completed_jobs = PrintJob.query.filter_by(status='Completed').order_by(PrintJob.completion_time.desc()).limit(10).all()
        return render_template(
            'index.html',
            printers=printers,
            pending_jobs=pending_jobs,
            completed_jobs=completed_jobs,
            speed=sim_manager.speed_multiplier,
            is_paused=sim_manager.is_paused
        )

    @app.route('/analytics')
    def analytics():
        all_jobs = PrintJob.query.all()
        benchmark_data = GreedySJFScheduler.benchmark_sjf_vs_fcfs(all_jobs)
        return render_template('analytics.html', benchmark=benchmark_data)

    @app.route('/history')
    def history():
        jobs = PrintJob.query.order_by(PrintJob.submission_time.desc()).all()
        return render_template('history.html', jobs=jobs)

    # -----------------------------
    # REST API Endpoints
    # -----------------------------

    @app.route('/api/queue', methods=['GET'])
    def api_get_queue():
        printers = [p.to_dict() for p in Printer.query.order_by(Printer.id.asc()).all()]
        pending_jobs = GreedySJFScheduler.get_queue_projection()
        completed_jobs = [j.to_dict() for j in PrintJob.query.filter_by(status='Completed').order_by(PrintJob.completion_time.desc()).limit(15).all()]
        
        all_jobs = PrintJob.query.all()
        benchmark = GreedySJFScheduler.benchmark_sjf_vs_fcfs(all_jobs)

        return jsonify({
            "success": True,
            "printers": printers,
            "pending_queue": pending_jobs,
            "completed_jobs": completed_jobs,
            "simulation": {
                "is_running": sim_manager.is_running,
                "is_paused": sim_manager.is_paused,
                "speed_multiplier": sim_manager.speed_multiplier
            },
            "benchmark_summary": benchmark
        })

    @app.route('/api/jobs', methods=['POST'])
    def api_submit_job():
        try:
            data = request.get_json() if request.is_json else request.form
            
            user_name = data.get('user_name', '').strip()
            student_id = data.get('student_id', '').strip()
            file_name = data.get('file_name', '').strip()
            file_size_mb = float(data.get('file_size_mb', 1.0))
            estimated_time_min = float(data.get('estimated_time_min', 0.0))
            material_type = data.get('material_type', 'PLA').strip()
            infill_percentage = int(data.get('infill_percentage', 20))
            layer_height = float(data.get('layer_height', 0.20))

            if not user_name:
                return jsonify({"success": False, "error": "User Name is required."}), 400
            if not student_id:
                return jsonify({"success": False, "error": "Student ID is required."}), 400
            if not file_name:
                return jsonify({"success": False, "error": "File Name is required."}), 400
            if estimated_time_min <= 0:
                return jsonify({"success": False, "error": "Estimated print time must be greater than 0 minutes."}), 400
            if file_size_mb <= 0:
                return jsonify({"success": False, "error": "File size must be greater than 0 MB."}), 400
            if not (10 <= infill_percentage <= 100):
                return jsonify({"success": False, "error": "Infill percentage must be between 10% and 100%."}), 400

            new_job = PrintJob(
                user_name=user_name,
                student_id=student_id,
                file_name=file_name,
                file_size_mb=file_size_mb,
                estimated_time_min=estimated_time_min,
                material_type=material_type,
                infill_percentage=infill_percentage,
                layer_height=layer_height,
                status='Pending',
                submission_time=datetime.now()
            )
            db.session.add(new_job)
            db.session.commit()

            dispatched, msg = GreedySJFScheduler.dispatch_next_job(db.session)

            return jsonify({
                "success": True,
                "message": f"Print job '{file_name}' submitted successfully!",
                "job": new_job.to_dict(),
                "dispatched_immediately": dispatched
            }), 201

        except Exception as e:
            db.session.rollback()
            return jsonify({"success": False, "error": str(e)}), 500

    @app.route('/api/jobs/<int:job_id>/cancel', methods=['POST'])
    def api_cancel_job(job_id):
        job = PrintJob.query.get_or_404(job_id)
        if job.status == 'Completed':
            return jsonify({"success": False, "error": "Cannot cancel completed job."}), 400
        
        if job.status == 'In Progress' and job.assigned_printer:
            job.assigned_printer.status = 'Idle'
            job.assigned_printer.current_job_id = None
            job.assigned_printer.progress_pct = 0.0
            job.assigned_printer.elapsed_seconds = 0.0
            
        job.status = 'Cancelled'
        job.completion_time = datetime.now()
        db.session.commit()

        GreedySJFScheduler.dispatch_next_job(db.session)
        return jsonify({"success": True, "message": f"Job #{job_id} cancelled."})

    @app.route('/api/jobs/<int:job_id>/finish', methods=['POST'])
    def api_finish_job(job_id):
        success = sim_manager.force_finish_job(job_id)
        if success:
            return jsonify({"success": True, "message": f"Job #{job_id} completed."})
        return jsonify({"success": False, "error": "Job is not currently printing or not found."}), 400

    @app.route('/api/printers/<int:printer_id>/toggle-status', methods=['POST'])
    def api_toggle_printer_status(printer_id):
        printer = Printer.query.get_or_404(printer_id)
        if printer.status == 'Printing':
            return jsonify({"success": False, "error": "Cannot set printing machine to Maintenance directly. Cancel or wait for job."}), 400
        
        if printer.status == 'Idle':
            printer.status = 'Maintenance'
        else:
            printer.status = 'Idle'
            
        db.session.commit()

        if printer.status == 'Idle':
            GreedySJFScheduler.dispatch_next_job(db.session)

        return jsonify({"success": True, "printer": printer.to_dict()})

    @app.route('/api/simulation/control', methods=['POST'])
    def api_simulation_control():
        data = request.get_json() or {}
        action = data.get('action')
        
        if action == 'pause':
            sim_manager.pause()
        elif action == 'resume':
            sim_manager.resume()
        elif action == 'set_speed':
            speed = float(data.get('speed', 30.0))
            sim_manager.set_speed(speed)
        else:
            return jsonify({"success": False, "error": f"Unknown action '{action}'"}), 400

        return jsonify({
            "success": True,
            "is_paused": sim_manager.is_paused,
            "speed_multiplier": sim_manager.speed_multiplier
        })

    @app.route('/api/reset-demo', methods=['POST'])
    def api_reset_demo():
        PrintJob.query.delete()
        for p in Printer.query.all():
            p.status = 'Idle'
            p.current_job_id = None
            p.progress_pct = 0.0
            p.elapsed_seconds = 0.0
            p.total_jobs_completed = 0
            p.total_print_time_min = 0.0
        db.session.commit()

        seed_initial_data()
        return jsonify({"success": True, "message": "Demo data reset successfully."})

    @app.route('/api/analytics-data', methods=['GET'])
    def api_analytics_data():
        all_jobs = PrintJob.query.all()
        benchmark = GreedySJFScheduler.benchmark_sjf_vs_fcfs(all_jobs)

        materials = db.session.query(PrintJob.material_type, db.func.count(PrintJob.id)).group_by(PrintJob.material_type).all()
        material_counts = {mat: count for mat, count in materials}

        statuses = db.session.query(PrintJob.status, db.func.count(PrintJob.id)).group_by(PrintJob.status).all()
        status_counts = {st: count for st, count in statuses}

        printers = Printer.query.all()
        printer_stats = [{
            "name": p.name.split('(')[0].strip(),
            "completed": p.total_jobs_completed,
            "print_time_min": p.total_print_time_min,
            "status": p.status
        } for p in printers]

        return jsonify({
            "success": True,
            "benchmark": benchmark,
            "materials": material_counts,
            "statuses": status_counts,
            "printers": printer_stats
        })


if __name__ == '__main__':
    import sys
    import threading
    import webbrowser

    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

    app = create_app()
    port = int(os.environ.get('PORT', 5000))
    print("\n=======================================================")
    print("[*] 3D PRINTER QUEUE MANAGER (DAA CAPSTONE)")
    print("[*] TEAM: POLNATI ABHIRAMA KRISHNA | OBILI SAI NIKIL | PRANAV A S | 192524281")
    print(f"[*] Running server at: http://127.0.0.1:{port}")
    print("[*] Automatically opening your browser...")
    print("=======================================================\n")

    def _launch_browser():
        try:
            webbrowser.open(f"http://127.0.0.1:{port}")
        except Exception:
            pass

    threading.Timer(1.2, _launch_browser).start()
    app.run(host='0.0.0.0', port=port, debug=True, use_reloader=False)

