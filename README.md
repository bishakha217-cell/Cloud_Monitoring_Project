# 📊 Fault-Tolerant Infrastructure Monitoring & Real-Time Visualization Pipeline

An automated, lightweight system monitoring agent and interactive dashboard designed to track host infrastructure health (CPU, RAM, Disk Space, and Gateway Connectivity). Built with a decoupled architecture, the system guarantees automated incident alerting via email while maintaining a live graphical dashboard for system administrators.

---

## 🎯 Project Overview & Purpose
In large-scale enterprises (such as **Amazon, Walmart, Microsoft, and Infosys**), manual infrastructure verification is impossible. A single minute of unmonitored server downtime costs thousands of dollars. 

This project solves that problem by acting as an **Automated Digital Watchman**. It samples core hardware registers every few seconds, cross-references usage against safe boundaries, and triggers immediate alerts when anomalies occur—all while preserving a completely live, graphical interface for the IT operations team.

---

## 🏗️ System Architecture
The project utilizes a **decoupled design pattern** where the backend daemon and the frontend interface operate as isolated processes sharing a localized log layer. This ensures that a failure or closure of the dashboard will never compromise the critical monitoring engine.

```text
┌────────────────────────┐      ┌────────────────────────┐      ┌────────────────────────┐
│  Core Backend Agent    │ ───> │  Central Log Database  │ ───> │ Interactive Dashboard  │
│      (monitor.py)      │      │     (monitor.log)      │      │        (app.py)        │
└───────────┬────────────┘      └────────────────────────┘      └────────────────────────┘
            │
            ▼ (If Overloaded)
┌────────────────────────┐
│  Email Alert Pipeline  │ (Mailtrap SMTP Dashboard)
└────────────────────────┘
```

---

## 🛠️ Key Technical Features
* **Microprocessor Resource Profiling**: Direct polling of hardware layer stats including CPU core clock cycles, Virtual Memory (RAM) page allocation, and physical Disk cluster capacity.
* **Layer 3/4 Link Verification**: Uses low-level network socket programming to perform continuous handshakes with core DNS gateways (`8.8.8.8:53`) to check internet availability.
* **Fault-Tolerant Incident Queue**: If the host drops network connectivity, critical hardware warnings are cached inside a local RAM memory array instead of crashing, flushing automatically to the cloud once the link is re-established.
* **Anti-Spam State Tracking**: Implements Finite State Machine (FSM) flags to ensure an active incident triggers exactly **one** email notification rather than flooding the administrator's mailbox.

---

## 💻 Tech Stack & Dependencies
* **Core Language**: Python 3.x (Anaconda Environment)
* **Hardware Interfacing**: `psutil`
* **Networking & Protocols**: `socket`, `smtplib` (SMTP over TLS)
* **Frontend Visualization**: `streamlit`, `pandas`, `re` (Regular Expressions)

---

## 📁 Workspace Directory Structure
```text
Cloud_Monitoring_Project/
│
├── config.json          # Environment parameters, alert limits & API keys
├── monitor.py           # Core background infrastructure daemon
├── app.py               # Interactive Streamlit tracking dashboard
├── requirements.txt     # Explicit external package dependencies
├── .gitignore           # Keeps private credentials off GitHub
└── monitor.log          # Unified data transport layer (Generated automatically)
```

---

## 🚀 Installation & Execution Guide

### 1. Environment Setup
Open your **Anaconda Prompt** as an Administrator, navigate to your project directory, and install the verified dependencies:
```bash
cd C:\Users\janob\Desktop\Cloud_Monitoring_Project
pip install -r requirements.txt
```

### 2. Launching the Backend Watchman
Run the main monitoring engine to start analyzing hardware metrics and feeding the log pipeline:
```bash
python monitor.py
```

### 3. Deploying the Live UI Dashboard
Open a **second** Anaconda Prompt window, navigate back to the project folder, and spin up the web frontend:
```bash
streamlit run app.py
```
*Your system web browser will launch automatically, rendering real-time performance line charts updated every 3 seconds.*

---

## 📡 ECE Academic Alignment (For Engineering Evaluations)
This project maps directly onto the 4th-year **Electronics and Communication Engineering (ECE)** syllabus by bridging physical hardware tracking with telecommunication stacks:
1. **Operating Systems & Microprocessors**: Interfacing with register metrics through high-level abstraction libraries.
2. **Computer Networks (TCP/IP)**: Validating packet delivery across Transport (Layer 4) and Network (Layer 3) paths via sockets.
3. **Digital Systems Design**: Utilizing state logic loops that behave like digital **Finite State Machines** to handle unpredictable system behaviors safely.