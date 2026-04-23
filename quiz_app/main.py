import tkinter as tk
from tkinter import messagebox
import mysql.connector
import json
import random

# --- GLOBAL VARIABLES ---
# We use these to keep track of the quiz state across different functions
current_questions = []
q_index = 0
score = 0
time_left =60
current_user = ""


# --- DATABASE SETUP ---
def get_db_connection():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="Tiwariji.com",
            database="quiz_db"
        )
    except:
        messagebox.showerror("Error", "Could not connect to SQL Database")
        return None


def start_quiz_logic(username):
    global current_questions, q_index, score, time_left, current_user
    current_user = username
    q_index = 0
    score = 0
    time_left = 60

    # Load and shuffle questions
    with open("questions.json", "r") as f:
        current_questions = json.load(f)
        random.shuffle(current_questions)

    open_quiz_window()


def check_answer():
    global q_index, score

    selected = var_choice.get()
    if not selected:
        messagebox.showwarning("Warning", "Please select an option!")
        return

    # Negative Marking Logic
    correct_answer = current_questions[q_index]["answer"]
    if selected == correct_answer:
        score += 4
    else:
        score -= 1

    q_index += 1

    if q_index < len(current_questions):
        display_question()
    else:
        finish_quiz()


def display_question():
    # Update the UI with the next question
    q_data = current_questions[q_index]
    lbl_question.config(text=f"Q{q_index + 1}: {q_data['question']}")
    var_choice.set(None)  # Reset selection

    for i in range(4):
        option_text = q_data["options"][i]
        radio_btns[i].config(text=option_text, value=option_text)


def run_timer():
    global time_left
    if time_left > 0:
        time_left -= 1
        lbl_timer.config(text=f"Time Remaining: {time_left}s")
        quiz_window.after(1000, run_timer)
    else:
        messagebox.showinfo("Time Up", "Your time has expired!")
        finish_quiz()


def finish_quiz():
    # Save score to SQL
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO leaderboard (username, score) VALUES (%s, %s)", (current_user, score))
        conn.commit()
        conn.close()

    messagebox.showinfo("Result", f"Quiz Over!\nFinal Score: {score}")
    quiz_window.destroy()
    root.deiconify()  # Show login screen again


# --- GUI WINDOWS ---

def open_quiz_window():
    global quiz_window, lbl_question, var_choice, radio_btns, lbl_timer

    root.withdraw()  # Hide login window
    quiz_window = tk.Toplevel()
    quiz_window.title("Quiz in Progress")
    quiz_window.geometry("500x450")

    lbl_timer = tk.Label(quiz_window, text=f"Time Remaining: {time_left}s", fg="red", font=("Arial", 10, "bold"))
    lbl_timer.pack(pady=10)

    lbl_question = tk.Label(quiz_window, text="", font=("Arial", 12, "bold"), wraplength=400)
    lbl_question.pack(pady=20)

    var_choice = tk.StringVar()
    radio_btns = []
    for i in range(4):
        rb = tk.Radiobutton(quiz_window, text="", variable=var_choice, font=("Arial", 11))
        rb.pack(anchor="w", padx=60, pady=5)
        radio_btns.append(rb)

    btn_submit = tk.Button(quiz_window, text="Submit Answer", bg="green", fg="white", command=check_answer)
    btn_submit.pack(pady=30)

    display_question()
    run_timer()


def open_admin_panel():
    admin_win = tk.Toplevel()
    admin_win.title("Admin - Leaderboard")
    admin_win.geometry("300x400")

    tk.Label(admin_win, text="Top Scores", font=("Arial", 14, "underline")).pack(pady=10)

    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT username, score FROM leaderboard ORDER BY score DESC LIMIT 10")
        for row in cursor.fetchall():
            tk.Label(admin_win, text=f"{row[0]} : {row[1]}").pack()
        conn.close()


def attempt_login():
    u = entry_user.get()
    p = entry_pass.get()

    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT role FROM users WHERE username=%s AND password=%s", (u, p))
        user_record = cursor.fetchone()
        conn.close()

        if user_record:
            if user_record['role'] == 'admin':
                open_admin_panel()
            else:
                start_quiz_logic(u)
        else:
            messagebox.showerror("Failed", "Invalid Username or Password")


# --- MAIN LOGIN SCREEN ---
root = tk.Tk()
root.title("College Quiz System")
root.geometry("350x300")

tk.Label(root, text="Login to Quiz", font=("Arial", 16)).pack(pady=20)

tk.Label(root, text="Username:").pack()
entry_user = tk.Entry(root)
entry_user.pack(pady=5)

tk.Label(root, text="Password:").pack()
entry_pass = tk.Entry(root, show="*")
entry_pass.pack(pady=5)

tk.Button(root, text="Login", width=15, command=attempt_login).pack(pady=20)

root.mainloop()