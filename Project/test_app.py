"""
Automated Verification & Unit Tests for 3D Printer Queue Manager
Tests:
- Database initialization and models
- Module 1: Job submission & parameter validation
- Module 2: Greedy SJF queue ordering and dynamic re-scheduling
- Module 2: Exchange argument benchmark comparison (SJF vs FCFS)
- Module 3: Queue visualization API endpoints
"""

import unittest
from datetime import datetime, timedelta
from app import create_app
from models import db, Printer, PrintJob
from scheduler import GreedySJFScheduler
from simulation import sim_manager

class Test3DPrinterQueueManager(unittest.TestCase):
    def setUp(self):
        # Create app with in-memory SQLite for isolated unit tests
        self.app = create_app(config_override={
            'TESTING': True,
            'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'
        }, seed=False)
        self.client = self.app.test_client()

        with self.app.app_context():
            db.drop_all()
            db.create_all()
            # Add 2 test printers
            p1 = Printer(name="Printer Alpha", model="Ender 3", status="Idle")
            p2 = Printer(name="Printer Beta", model="Prusa MK3", status="Idle")
            db.session.add_all([p1, p2])
            db.session.commit()

    def tearDown(self):
        sim_manager.stop()
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_job_submission_and_validation(self):
        """Test Module 1: Input validation & job creation"""
        response = self.client.post('/api/jobs', json={
            "user_name": "Test User",
            "student_id": "192524281",
            "file_name": "test_gear.stl",
            "file_size_mb": 5.0,
            "estimated_time_min": 20.0,
            "material_type": "PLA",
            "infill_percentage": 30,
            "layer_height": 0.20
        })
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertTrue(data['success'])

        # Invalid submission: missing user name
        bad_response = self.client.post('/api/jobs', json={
            "user_name": "",
            "student_id": "192524281",
            "file_name": "test_gear.stl",
            "file_size_mb": 5.0,
            "estimated_time_min": 20.0
        })
        self.assertEqual(bad_response.status_code, 400)

    def test_greedy_sjf_ordering(self):
        """Test Module 2: Greedy Scheduler orders by shortest burst time first"""
        with self.app.app_context():
            # Make sure printers are busy so jobs remain in pending queue
            for p in Printer.query.all():
                p.status = 'Maintenance'
            db.session.commit()

            # Create 3 jobs with burst times: 45 min, 10 min, 25 min
            j1 = PrintJob(user_name="User1", student_id="ID1", file_name="long_job.stl",
                          file_size_mb=10, estimated_time_min=45.0, status='Pending')
            j2 = PrintJob(user_name="User2", student_id="ID2", file_name="short_job.stl",
                          file_size_mb=2, estimated_time_min=10.0, status='Pending')
            j3 = PrintJob(user_name="User3", student_id="ID3", file_name="medium_job.stl",
                          file_size_mb=5, estimated_time_min=25.0, status='Pending')
            db.session.add_all([j1, j2, j3])
            db.session.commit()

            ordered = GreedySJFScheduler.get_ordered_queue()
            self.assertEqual(len(ordered), 3)
            # SJF must place shortest first: j2 (10 min), j3 (25 min), j1 (45 min)
            self.assertEqual(ordered[0].file_name, "short_job.stl")
            self.assertEqual(ordered[1].file_name, "medium_job.stl")
            self.assertEqual(ordered[2].file_name, "long_job.stl")

    def test_greedy_dispatch(self):
        """Test Greedy multi-printer dispatch"""
        with self.app.app_context():
            # Set printers to Idle
            for p in Printer.query.all():
                p.status = 'Idle'
            j1 = PrintJob(user_name="User1", student_id="ID1", file_name="job1.stl",
                          file_size_mb=3, estimated_time_min=15.0, status='Pending')
            j2 = PrintJob(user_name="User2", student_id="ID2", file_name="job2.stl",
                          file_size_mb=5, estimated_time_min=30.0, status='Pending')
            db.session.add_all([j1, j2])
            db.session.commit()

            success, msg = GreedySJFScheduler.dispatch_next_job(db.session)
            self.assertTrue(success)

            # Both printers should now be Printing
            active_printers = Printer.query.filter_by(status='Printing').count()
            self.assertEqual(active_printers, 2)

    def test_sjf_vs_fcfs_benchmark(self):
        """Test DAA comparative benchmark calculation"""
        with self.app.app_context():
            now = datetime.now()
            # Job A arrived first but has huge burst time (50m)
            # Job B arrived second with small burst time (5m)
            jA = PrintJob(user_name="A", student_id="A", file_name="A.stl",
                          estimated_time_min=50.0, submission_time=now - timedelta(minutes=10))
            jB = PrintJob(user_name="B", student_id="B", file_name="B.stl",
                          estimated_time_min=5.0, submission_time=now - timedelta(minutes=5))

            benchmark = GreedySJFScheduler.benchmark_sjf_vs_fcfs([jA, jB])
            # Under FCFS: Wait(A)=0, Wait(B)=50 => AWT = 25.0
            # Under SJF: Wait(B)=0, Wait(A)=5 => AWT = 2.5
            self.assertEqual(benchmark['fcfs_avg_wait_min'], 25.0)
            self.assertEqual(benchmark['sjf_avg_wait_min'], 2.5)
            self.assertGreater(benchmark['efficiency_gain_pct'], 0)

    def test_routes_status_codes(self):
        """Test frontend and API route availability"""
        res_index = self.client.get('/')
        self.assertEqual(res_index.status_code, 200)

        res_analytics = self.client.get('/analytics')
        self.assertEqual(res_analytics.status_code, 200)

        res_history = self.client.get('/history')
        self.assertEqual(res_history.status_code, 200)

        res_queue = self.client.get('/api/queue')
        self.assertEqual(res_queue.status_code, 200)

if __name__ == '__main__':
    unittest.main()
