# 3D Printer Queue Manager (DAA Capstone Project)

**3D Printer Queue Manager** is a full-stack web application developed for optimizing 3D printing workflows using the **Greedy Scheduling Algorithm: Shortest Job First (SJF)**. It minimizes the average waiting time of submitted print tasks, provides real-time multi-printer queue visualization, and includes empirical comparisons between Greedy SJF and First-Come First-Served (FCFS).

---

## 👥 Team Details
* **Project Title:** 3D Printer Queue Manager
* **Domain:** Design and Analysis of Algorithms (DAA) Capstone
* **Team Members:**
  1. **POLNATI ABHIRAMA KRISHNA** - Greedy Algorithm & Backend Engine
  2. **OBILI SAI NIKIL** - Database Schema & Simulation Controller
  3. **PRANAV A S** - Full-Stack Architecture & Real-Time Queue
  4. **192524281** - Data Analytics & Algorithm Visualization

---

## 🏛️ System Architecture & Core Modules

```
                          [ Client Browser (HTML5 / Bootstrap 5 / Chart.js) ]
                                                   |
                     (REST API / Real-time Polling / Dynamic State Sync)
                                                   |
                                                   v
                         [ Flask Web Server (REST Endpoints & Controllers) ]
                            |                                           |
                            v                                           v
           [ Greedy SJF Scheduler Engine ]             [ Real-Time Simulation Runner ]
       - Shortest Job First Priority Queue         - Background Ticker & Progress Calc
       - Dynamic Re-ordering on arrival/finish     - Multi-Printer Auto-Dispatch Loop
       - SJF vs FCFS Theoretical Benchmark         - Speed Scaler (1x, 10x, 30x, 60x)
                            \                                           /
                             \                                         /
                              v                                       v
                             [ SQLite Database (SQLAlchemy ORM Models) ]
                                     - Printer Table
                                     - PrintJob Table
```

### Module 1: Job Input & Submission Portal
- Form inputs: Student Name, Student ID / Registration No., File Name (`.stl`, `.obj`, `.gcode`), File Size (MB), Estimated Print Time (minutes), Material (`PLA`, `PETG`, `ABS`, `TPU`, `Resin`), Infill Percentage (10%–100%), and Layer Height (0.12–0.28 mm).
- **Built-in Slicer Estimator:** Provides automatic print time calculation based on model geometry parameters.
- Validates client and server-side data, then commits to SQLite database with status `Pending`.

### Module 2: Greedy Scheduler (Shortest Job First - SJF)
- **Objective Function:** Minimize Average Waiting Time:
  $$\text{AWT} = \frac{1}{n} \sum_{i=1}^{n} W_i$$
- **Greedy Strategy:** At each scheduling epoch, pick job $i \in Q$ such that:
  $$t_i = \min_{j \in Q} \{ t_j \}$$
- **Tie-Breaking Rule:** First-Come First-Served (FCFS) on earlier `submission_time`.
- **Dynamic Re-ordering:** Queue is re-evaluated and sorted whenever a new job arrives or an active job finishes.
- **Multi-Server Greedy Dispatch:** Maps idle 3D printers to the highest priority (shortest) pending jobs.

### Module 3: Real-Time Print Queue Visualization
- **Fleet Overview Cards:** Live status for 4 physical 3D printers (`Prusa i3 MK3S+`, `Bambu Lab X1-Carbon`, `Creality Ender 3 V2`, `Ultimaker S5 Pro`) showing active job, material badge, elapsed time, and dynamic animated progress bar.
- **Upcoming Queue Table:** Shows ranked positions (`#1`, `#2`, `#3`), burst time ($t_i$), waiting time so far, projected wait time, and cancel triggers.
- **Historical Audit Log:** Audits completed print jobs with turnaround times and allows CSV export.
- **Chart.js Visualizations:**
  - SJF vs FCFS Waiting Time Bar Chart (direct visual proof of waiting time reduction)
  - Material Filament Usage (Doughnut)
  - Printer Fleet Throughput & Operating Time (Bar)
  - Job Lifecycle Status Breakdown (Pie)

### Module 4: Database & Schema Models
- **`Printer` Model:** `id`, `name`, `model`, `status` (`Idle`, `Printing`, `Maintenance`), `current_job_id`, `progress_pct`, `elapsed_seconds`, `total_jobs_completed`, `total_print_time_min`.
- **`PrintJob` Model:** `id`, `user_name`, `student_id`, `file_name`, `file_size_mb`, `estimated_time_min`, `material_type`, `infill_percentage`, `layer_height`, `status` (`Pending`, `In Progress`, `Completed`, `Cancelled`), `submission_time`, `start_time`, `completion_time`, `waiting_time_sec`, `turnaround_time_sec`, `printer_id`.

---

## 🧮 DAA Theoretical Analysis: The Exchange Argument

### Proof of Greedy Choice Optimality
1. Suppose an optimal schedule $S^*$ is not ordered by non-decreasing execution time.
2. Then there must exist two adjacent jobs $(A, B)$ in $S^*$ such that $t_A > t_B$, where job $A$ is scheduled immediately before job $B$.
3. Let $T$ be the total waiting time up to the start of job $A$.
   - Under $S^*$:
     $$W_A = T, \quad W_B = T + t_A \implies W_A + W_B = 2T + t_A$$
4. Construct a new schedule $S'$ by swapping jobs $A$ and $B$:
   - Under $S'$:
     $$W_B' = T, \quad W_A' = T + t_B \implies W_A' + W_B' = 2T + t_B$$
5. Compute the difference in total waiting time:
   $$(W_A' + W_B') - (W_A + W_B) = t_B - t_A < 0 \quad (\text{since } t_A > t_B)$$
6. The swap strictly decreases the total waiting time without affecting any job after $B$.
7. By induction, sorting jobs by $t_i \le t_{i+1}$ yields the global minimum average waiting time.

### Asymptotic Complexity
| Operation | Data Structure / Algorithm | Time Complexity | Space Complexity |
|---|---|---|---|
| Queue Ordering | Min-Heap / Priority Sorting | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n)$ |
| Dynamic Dispatch | Greedy Dequeue | $\mathcal{O}(1)$ | $\mathcal{O}(1)$ |
| Slicer Heuristic | Direct Computation | $\mathcal{O}(1)$ | $\mathcal{O}(1)$ |
| FCFS vs SJF Benchmark | Dual Array Sweep | $\mathcal{O}(n \log n)$ | $\mathcal{O}(n)$ |

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+ (Tested on Python 3.12 / 3.14)
- `pip` package manager

### 2. Installation
Clone the repository or navigate to the project directory:
```bash
cd "Project DAA"
py -m pip install -r requirements.txt
```

### 3. Launch the Application
Run the Flask server:
```bash
py app.py
```
Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🧪 Interactive Demonstration Guide
1. **Explore the Fleet Overview:** Observe the 4 3D printers and their active print jobs advancing in real time.
2. **Speed Controls:** Use the top toolbar to switch between `1x` (real-time) and accelerated speeds (`10x`, `30x`, `60x`).
3. **Submit a New Job:**
   - In Module 1, enter a file with short burst time (e.g. 5 min).
   - Notice how Greedy SJF dynamically inserts it ahead of longer jobs in the queue!
4. **Inspect Algorithm Analytics:**
   - Navigate to `/analytics` to see the live **SJF vs FCFS Waiting Time** comparative chart and efficiency gain percentage.
5. **Print History:**
   - Navigate to `/history` to filter and export completed job records to CSV.
