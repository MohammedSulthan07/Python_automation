import pandas as pd
import os
import matplotlib.pyplot as plt
import smtplib
from email.message import EmailMessage
import psycopg2

# ========== DATA PROCESSING ==========
# Database connection
conn = psycopg2.connect(
    host="localhost",
    database="activity_db",
    user="postgres",
    password="*****"
)

query = "SELECT date, activity, duration FROM activities;"
data = pd.read_sql(query, conn)

conn.close()

activity_summary = data.groupby("activity")["duration"].sum().reset_index()
daily_summary = data.groupby("date")["duration"].sum().reset_index()

total_hours = data["duration"].sum()

top_activity = activity_summary.loc[
    activity_summary["duration"].idxmax()
]["activity"]

# ========== PRODUCTIVITY ANALYSIS ==========
low_days = daily_summary[daily_summary["duration"] < 2]["date"].tolist()

recommendation = ""

if len(low_days) > 0:
    recommendation = f"You had low productivity on: {', '.join(low_days)}. Try setting smaller goals."
else:
    recommendation = "Great consistency! Keep up the good work."

# ========== CREATE REPORT FOLDER ==========
if not os.path.exists("reports"):
    os.makedirs("reports")

activity_summary.to_csv("reports/activity_summary.csv", index=False)
daily_summary.to_csv("reports/daily_summary.csv", index=False)

# ========== GENERATE CHART ==========
plt.figure()
plt.bar(activity_summary["activity"], activity_summary["duration"])
plt.xlabel("Activity")
plt.ylabel("Total Hours")
plt.title("Activity Distribution")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("reports/activity_chart.png")
plt.close()

# ========== TEXT SUMMARY ==========
summary_text = f"""
SMART ACTIVITY REPORT
----------------------
Total Hours Spent: {total_hours}
Top Activity: {top_activity}

Recommendation:
{recommendation}
"""

with open("reports/summary_report.txt", "w") as f:
    f.write(summary_text)

print("✅ V5 Reports generated successfully!")

# ========== EMAIL AUTOMATION ==========
EMAIL_ADDRESS = "msul0******@gmail.com"
EMAIL_PASSWORD = "**** **** **** ****"
RECIPIENT = "***********@gmail.com"

msg = EmailMessage()
msg["Subject"] = "Smart Automated Activity Report"
msg["From"] = EMAIL_ADDRESS
msg["To"] = RECIPIENT

msg.set_content(summary_text)

# Attach text file
with open("reports/summary_report.txt", "rb") as f:
    msg.add_attachment(
        f.read(),
        maintype="application",
        subtype="octet-stream",
        filename="summary_report.txt"
    )

# Attach chart image
with open("reports/activity_chart.png", "rb") as f:
    msg.add_attachment(
        f.read(),
        maintype="image",
        subtype="png",
        filename="activity_chart.png"
    )

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
    smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    smtp.send_message(msg)

print("📧 Email sent successfully!")

