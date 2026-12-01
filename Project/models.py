from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Printer(db.Model):
    __tablename__ = 'printers'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    model = db.Column(db.String(100), nullable=False, default="Generic FDM")
    status = db.Column(db.String(30), nullable=False, default="Idle")  # Idle, Printing, Maintenance
    current_job_id = db.Column(db.Integer, db.ForeignKey('print_jobs.id', use_alter=True, name='fk_printer_current_job', ondelete='SET NULL'), nullable=True)
    
    # Live simulation tracking
    progress_pct = db.Column(db.Float, default=0.0)
    elapsed_seconds = db.Column(db.Float, default=0.0)
    
    # Lifetime analytics
    total_jobs_completed = db.Column(db.Integer, default=0)
    total_print_time_min = db.Column(db.Float, default=0.0)

    # Relationships
    current_job = db.relationship('PrintJob', foreign_keys=[current_job_id], post_update=True)
    jobs_assigned = db.relationship('PrintJob', foreign_keys='PrintJob.printer_id', backref='assigned_printer', lazy=True)

    def to_dict(self):
        current_job_data = None
        if self.current_job:
            current_job_data = {
                "id": self.current_job.id,
                "user_name": self.current_job.user_name,
                "student_id": self.current_job.student_id,
                "file_name": self.current_job.file_name,
                "estimated_time_min": self.current_job.estimated_time_min,
                "material_type": self.current_job.material_type,
                "infill_percentage": self.current_job.infill_percentage,
                "layer_height": self.current_job.layer_height,
                "start_time": self.current_job.start_time.isoformat() if self.current_job.start_time else None
            }
            
        return {
            "id": self.id,
            "name": self.name,
            "model": self.model,
            "status": self.status,
            "current_job_id": self.current_job_id,
            "current_job": current_job_data,
            "progress_pct": round(self.progress_pct, 1),
            "elapsed_seconds": round(self.elapsed_seconds, 1),
            "total_jobs_completed": self.total_jobs_completed,
            "total_print_time_min": round(self.total_print_time_min, 1)
        }


class PrintJob(db.Model):
    __tablename__ = 'print_jobs'

    id = db.Column(db.Integer, primary_key=True)
    user_name = db.Column(db.String(100), nullable=False)
    student_id = db.Column(db.String(50), nullable=False)
    file_name = db.Column(db.String(255), nullable=False)
    file_size_mb = db.Column(db.Float, nullable=False, default=1.0)
    estimated_time_min = db.Column(db.Float, nullable=False)
    
    # 3D Print Parameters
    material_type = db.Column(db.String(50), nullable=False, default='PLA')  # PLA, ABS, PETG, TPU, Resin
    infill_percentage = db.Column(db.Integer, nullable=False, default=20)    # 10% - 100%
    layer_height = db.Column(db.Float, nullable=False, default=0.20)         # mm (e.g. 0.12, 0.16, 0.20, 0.28)
    
    # Queue & Lifecycle Status
    status = db.Column(db.String(30), nullable=False, default='Pending')     # Pending, In Progress, Completed, Cancelled
    
    # Timestamps
    submission_time = db.Column(db.DateTime, nullable=False, default=datetime.now)
    start_time = db.Column(db.DateTime, nullable=True)
    completion_time = db.Column(db.DateTime, nullable=True)
    
    # DAA Metrics (Waiting Time & Turnaround Time)
    waiting_time_sec = db.Column(db.Float, default=0.0)
    turnaround_time_sec = db.Column(db.Float, default=0.0)
    
    # Assigned Printer
    printer_id = db.Column(db.Integer, db.ForeignKey('printers.id', ondelete='SET NULL'), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_name": self.user_name,
            "student_id": self.student_id,
            "file_name": self.file_name,
            "file_size_mb": round(self.file_size_mb, 2),
            "estimated_time_min": round(self.estimated_time_min, 1),
            "material_type": self.material_type,
            "infill_percentage": self.infill_percentage,
            "layer_height": self.layer_height,
            "status": self.status,
            "submission_time": self.submission_time.strftime("%Y-%m-%d %H:%M:%S") if self.submission_time else None,
            "start_time": self.start_time.strftime("%Y-%m-%d %H:%M:%S") if self.start_time else None,
            "completion_time": self.completion_time.strftime("%Y-%m-%d %H:%M:%S") if self.completion_time else None,
            "waiting_time_sec": round(self.waiting_time_sec, 1),
            "turnaround_time_sec": round(self.turnaround_time_sec, 1),
            "printer_id": self.printer_id,
            "printer_name": self.assigned_printer.name if self.assigned_printer else None
        }
