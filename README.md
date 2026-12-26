# Infrastructure Monitoring and Dashboard

A lightweight Python tool that monitors a computer's CPU, RAM, disk space and internet connectivity, sends email alerts and shows a live dashboard.

## How it works
- `monitor.py` checks system usage with psutil and writes to `monitor.log`
- `app.py` reads the log and shows live charts with Streamlit
- An email alert is sent through SMTP (tested with Mailtrap) when a limit is crossed
- State flags prevent repeated emails for the same incident
- If the internet is down, alerts are held in memory and sent when it returns (they are lost if the program stops)

## Built with
Python, psutil, socket, smtplib, Streamlit, pandas

## Setup
1. `pip install -r requirements.txt`
2. Create `config.json` with your own limits and Mailtrap credentials (do not commit it)
3. Run `python monitor.py`
4. In a second terminal, run `streamlit run app.py`
