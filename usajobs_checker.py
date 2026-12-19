# usajobs_checker.py
# Checks USAJOBS for new cyber/IT internship postings.
# When it finds new ones, it:
#   1. emails you a list
#   2. shows a Windows pop-up
#   3. adds them to new_jobs.txt
#
# Needs these environment variables (set with setx):
#   USAJOBS_API_KEY     - the key USAJOBS emailed you
#   USAJOBS_EMAIL       - the email you used for the API request (also gets the alerts)
#   GMAIL_APP_PASSWORD  - Gmail app password, used to send the email
#
# Needs these packages:  pip install requests plyer

import os
import smtplib
from datetime import datetime
from email.message import EmailMessage

import requests

# ---------- Settings ----------

API_KEY = os.environ.get("USAJOBS_API_KEY")
MY_EMAIL = os.environ.get("USAJOBS_EMAIL")
GMAIL_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD")

# Files are saved in the same folder as this script
FOLDER = os.path.dirname(os.path.abspath(__file__))
SEEN_FILE = os.path.join(FOLDER, "seen_jobs.txt")
LOG_FILE = os.path.join(FOLDER, "new_jobs.txt")

# 15328 = the "Internships" job type on USAJOBS
# Each search is a name plus the filters to send to the API
SEARCHES = [
    ("Cyber/IT Internships (2210/1550)", {"JobCategoryCode": "2210;1550;2299;1599", "PositionOfferingTypeCode": "15328"}),
    ("SFS Postings", {"Keyword": '"Scholarship for Service"'}),
    ("Cyber Internships - Any Series", {"Keyword": "cyber", "PositionOfferingTypeCode": "15328"}),
    ("Cyber Student Jobs", {"Keyword": "cyber", "HiringPath": "student"}),
]


# ---------- Step 1: Ask USAJOBS for jobs ----------

def search_usajobs(filters):
    headers = {
        "Host": "data.usajobs.gov",
        "User-Agent": MY_EMAIL,
        "Authorization-Key": API_KEY,
    }
    filters["ResultsPerPage"] = 250
    response = requests.get("https://data.usajobs.gov/api/search", headers=headers, params=filters, timeout=30)
    response.raise_for_status()
    data = response.json()
    return data["SearchResult"]["SearchResultItems"]


# ---------- Step 2: Remember which jobs we've already seen ----------

def load_seen_ids():
    if not os.path.exists(SEEN_FILE):
        return set()
    with open(SEEN_FILE, "r") as f:
        return set(line.strip() for line in f if line.strip())


def save_seen_ids(seen_ids):
    with open(SEEN_FILE, "w") as f:
        for job_id in sorted(seen_ids):
            f.write(job_id + "\n")


# ---------- Step 3: Turn a job into readable text ----------

def describe_job(item, search_name):
    job = item["MatchedObjectDescriptor"]
    close_date = job.get("ApplicationCloseDate", "")[:10]  # just the YYYY-MM-DD part
    text = job["PositionTitle"] + "\n"
    text += "  Agency:   " + job.get("OrganizationName", "") + "\n"
    text += "  Location: " + job.get("PositionLocationDisplay", "") + "\n"
    text += "  Closes:   " + close_date + "\n"
    text += "  Found by: " + search_name + "\n"
    text += "  Link:     " + job.get("PositionURI", "") + "\n"
    return text


# ---------- Step 4: The three ways to tell you ----------

def send_email(body, count):
    msg = EmailMessage()
    msg["Subject"] = "USAJOBS: " + str(count) + " new internship posting(s)"
    msg["From"] = MY_EMAIL
    msg["To"] = MY_EMAIL
    msg.set_content(body)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(MY_EMAIL, GMAIL_PASSWORD)
        server.send_message(msg)


def show_popup(count):
    from plyer import notification
    notification.notify(
        title="USAJOBS Checker",
        message=str(count) + " new internship posting(s). Check your email or new_jobs.txt.",
        timeout=15,
    )


def write_to_file(body):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write("===== " + datetime.now().strftime("%Y-%m-%d %I:%M %p") + " =====\n")
        f.write(body + "\n")


# ---------- Main program ----------

def main():
    if not API_KEY or not MY_EMAIL:
        print("Missing USAJOBS_API_KEY or USAJOBS_EMAIL. Set them with setx and reopen your terminal.")
        return

    seen_ids = load_seen_ids()
    new_jobs = []

    for search_name, filters in SEARCHES:
        try:
            results = search_usajobs(filters)
        except Exception as error:
            print("Search failed:", search_name, "-", error)
            continue

        print(search_name + ": " + str(len(results)) + " results")
        for item in results:
            job_id = item["MatchedObjectId"]
            if job_id not in seen_ids:
                seen_ids.add(job_id)  # add now so the same job isn't listed twice
                new_jobs.append(describe_job(item, search_name))

    if len(new_jobs) == 0:
        print("No new postings today.")
        return

    count = len(new_jobs)
    body = "New USAJOBS postings found:\n\n" + "\n".join(new_jobs)
    print(body)

    # Each one is tried on its own, so if one fails the others still happen
    write_to_file(body)

    try:
        show_popup(count)
    except Exception as error:
        print("Pop-up failed:", error)

    if GMAIL_PASSWORD:
        try:
            send_email(body, count)
            print("Email sent.")
        except Exception as error:
            print("Email failed:", error)
    else:
        print("No GMAIL_APP_PASSWORD set, so no email was sent.")

    # Only save the seen list at the end, after you've been told
    save_seen_ids(seen_ids)


main()