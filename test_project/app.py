import sqlite3
import subprocess
import os

# Hardcoded secret - Gitleaks should catch this
AWS_SECRET_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE1234567890"

app_db = sqlite3.connect("app.db")


def get_user(username):
    # SQL Injection - Semgrep should catch this
    cursor = app_db.cursor()
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cursor.execute(query)
    return cursor.fetchall()


def ping_host(hostname):
    # Command Injection - Semgrep should catch this
    return subprocess.run("ping -c 1 " + hostname, shell=True, capture_output=True)


def load_config(path):
    # Insecure deserialization / eval usage
    with open(path) as f:
        config = eval(f.read())
    return config
