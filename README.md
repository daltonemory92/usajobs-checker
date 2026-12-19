# usajobs-checker

A Python script that checks USAJOBS every day for new federal cyber and IT internship postings, then alerts me by email and a Windows pop-up so I never miss one.

## Why I built it
As a Scholarship for Service scholar, I need a federal internship, and good postings can open and close within days. I kept forgetting to check USAJOBS by hand, so I wrote a script that checks for me and tells me only about postings I haven't seen yet.

## How it works
1. **Searches the USAJOBS API** with four saved searches (cyber/IT internships by job series, SFS postings, cyber internships in any series, and cyber student jobs).
2. **Remembers what it has already seen** by saving each job's ID to `seen_jobs.txt`, so I only hear about new postings.
3. **Formats each new job** with the title, agency, location, closing date and link.
4. **Alerts me three ways:** an email, a Windows pop-up, and a running log in `new_jobs.txt`. Each one runs on its own, so if one fails, the others still happen.

I run it once a day with Windows Task Scheduler.

## Setup
1. Request a free API key from the [USAJOBS Developer site](https://developer.usajobs.gov/).
2. Install the packages:
   ```
   pip install requests plyer
   ```
3. Set your credentials as environment variables (then reopen your terminal):
   ```
   setx USAJOBS_API_KEY "your-api-key"
   setx USAJOBS_EMAIL "you@example.com"
   setx GMAIL_APP_PASSWORD "your-gmail-app-password"
   ```
   The email alert uses a Gmail app password, not your regular password. Email is optional: without it, you still get the pop-up and the log file.
4. Run it:
   ```
   python usajobs_checker.py
   ```

## Security note
No keys or passwords are stored in the code. The script reads them from environment variables, so the code can be shared publicly while the credentials stay on my machine. The files the script creates (`seen_jobs.txt`, `new_jobs.txt`) are excluded with `.gitignore`.

## Built with
Python, the USAJOBS Search API, `requests`, `smtplib`, and `plyer`
