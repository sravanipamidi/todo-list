import sqlite3
import getpass
import csv
from openpyxl import Workbook

DB_NAME = 'todo.db'

# --- User Authentication ---
def init_user_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT NOT NULL
    )''')
    conn.commit()
    conn.close()

def register_user():
    username = input('Choose a username: ')
    password = getpass.getpass('Choose a password: ')
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
        conn.commit()
        print('User registered!')
    except sqlite3.IntegrityError:
        print('Username already exists.')
    conn.close()

def login_user():
    username = input('Username: ')
    password = getpass.getpass('Password: ')
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password))
    user = c.fetchone()
    conn.close()
    if user:
        print('Login successful!')
        return username
    else:
        print('Invalid credentials.')
        return None

# --- Task Management ---
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        description TEXT NOT NULL,
        due TEXT,
        priority TEXT DEFAULT 'Medium',
        category TEXT,
        notes TEXT,
        completed INTEGER DEFAULT 0,
        starred INTEGER DEFAULT 0,
        FOREIGN KEY(user) REFERENCES users(username)
    )''')
    conn.commit()
    conn.close()

def add_task(user):
    description = input('Enter task description: ')
    due = input('Enter due date and time (YYYY-MM-DD HH:MM) or leave blank: ')
    priority = input('Enter priority (High/Medium/Low, default Medium): ')
    if priority not in ['High', 'Medium', 'Low']:
        priority = 'Medium'
    category = input('Enter category or tag (optional): ')
    notes = input('Enter notes (optional): ')
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('INSERT INTO tasks (user, description, due, priority, category, notes) VALUES (?, ?, ?, ?, ?, ?)',
              (user, description, due if due else None, priority, category, notes))
    conn.commit()
    conn.close()
    print('Task added!')

def list_tasks(user, sort_by_priority=False):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if sort_by_priority:
        # High first, then Medium, then Low
        c.execute('''SELECT id, description, due, priority, category, notes, completed, starred FROM tasks WHERE user = ? ORDER BY CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END, due''', (user,))
    else:
        c.execute('SELECT id, description, due, priority, category, notes, completed, starred FROM tasks WHERE user = ?', (user,))
    tasks = c.fetchall()
    conn.close()
    return tasks

def complete_task(task_id, user):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('UPDATE tasks SET completed = 1 WHERE id = ? AND user = ?', (task_id, user))
    conn.commit()
    conn.close()

last_deleted_task = None
last_edited_task = None
def delete_task(task_id, user):
    global last_deleted_task
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT * FROM tasks WHERE id = ? AND user = ?', (task_id, user))
    last_deleted_task = c.fetchone()
    c.execute('DELETE FROM tasks WHERE id = ? AND user = ?', (task_id, user))
    conn.commit()
    conn.close()

def edit_task(task_id, user):
    global last_edited_task
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT * FROM tasks WHERE id = ? AND user = ?', (task_id, user))
    last_edited_task = c.fetchone()
    c.execute('SELECT description, due, priority, category, notes FROM tasks WHERE id = ? AND user = ?', (task_id, user))
    row = c.fetchone()
    if not row:
        print('Task not found.')
        conn.close()
        return
    print(f'Current description: {row[0]}')
    new_desc = input('Enter new description (leave blank to keep unchanged): ')
    if not new_desc:
        new_desc = row[0]
    print(f'Current due date/time: {row[1] if row[1] else "None"}')
    new_due = input('Enter new due date and time (YYYY-MM-DD HH:MM) or leave blank to keep unchanged: ')
    if not new_due:
        new_due = row[1]
    print(f'Current priority: {row[2]}')
    new_priority = input('Enter new priority (High/Medium/Low, leave blank to keep unchanged): ')
    if new_priority not in ['High', 'Medium', 'Low']:
        new_priority = row[2]
    print(f'Current category: {row[3] if row[3] else "None"}')
    new_category = input('Enter new category (leave blank to keep unchanged): ')
    if not new_category:
        new_category = row[3]
    print(f'Current notes: {row[4] if row[4] else "None"}')
    new_notes = input('Enter new notes (leave blank to keep unchanged): ')
    if not new_notes:
        new_notes = row[4]
    c.execute('UPDATE tasks SET description = ?, due = ?, priority = ?, category = ?, notes = ? WHERE id = ? AND user = ?',
              (new_desc, new_due, new_priority, new_category, new_notes, task_id, user))
    conn.commit()
    conn.close()
    print('Task updated!')

def undo_last_action(user):
    global last_deleted_task, last_edited_task
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if last_deleted_task and last_deleted_task[1] == user:
        # Restore deleted task
        c.execute('''INSERT INTO tasks (id, user, description, due, priority, category, notes, completed, starred) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  last_deleted_task)
        conn.commit()
        print('Last deleted task restored!')
        last_deleted_task = None
    elif last_edited_task and last_edited_task[1] == user:
        # Restore edited task
        c.execute('''UPDATE tasks SET description=?, due=?, priority=?, category=?, notes=?, completed=?, starred=? WHERE id=? AND user=?''',
                  (last_edited_task[2], last_edited_task[3], last_edited_task[4], last_edited_task[5], last_edited_task[6], last_edited_task[7], last_edited_task[8], last_edited_task[0], user))
        conn.commit()
        print('Last edit undone!')
        last_edited_task = None
    else:
        print('No action to undo.')
    conn.close()

def star_task(task_id, user):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('UPDATE tasks SET starred = 1 WHERE id = ? AND user = ?', (task_id, user))
    conn.commit()
    conn.close()
    print('Task starred!')

def export_tasks_csv(user):
    tasks = list_tasks(user)
    with open(f'{user}_tasks.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['ID', 'Description', 'Due', 'Priority', 'Category', 'Notes', 'Completed', 'Starred'])
        for t in tasks:
            writer.writerow(t)
    print(f'Tasks exported to {user}_tasks.csv')

def export_tasks_excel(user):
    tasks = list_tasks(user)
    wb = Workbook()
    ws = wb.active
    ws.title = 'Tasks'
    ws.append(['ID', 'Description', 'Due', 'Priority', 'Category', 'Notes', 'Completed', 'Starred'])
    for t in tasks:
        ws.append(list(t))
    filename = f'{user}_tasks.xlsx'
    wb.save(filename)
    print(f'Tasks exported to {filename}')

def search_tasks(user, keyword):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''SELECT id, description, due, priority, category, notes, completed, starred FROM tasks WHERE user = ? AND (description LIKE ? OR category LIKE ? OR notes LIKE ?)''', (user, f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
    tasks = c.fetchall()
    conn.close()
    return tasks

def main():
    init_user_db()
    init_db()
    print('1. Register')
    print('2. Login')
    choice = input('Choose an option: ')
    user = None
    if choice == '1':
        register_user()
        user = login_user()
    elif choice == '2':
        user = login_user()
    else:
        print('Invalid choice.')
        return
    if not user:
        return
    while True:
        print('\nTo-Do List')
        print('1. Add Task')
        print('2. View Tasks')
        print('3. View Tasks (Sorted by Priority)')
        print('4. Complete Task')
        print('5. Delete Task')
        print('6. Edit Task')
        print('7. Star Task')
        print('8. Export Tasks to CSV')
        print('9. Search Tasks')
        print('10. Export Tasks to Excel')
        print('11. Undo Last Action')
        print('12. Exit')
        choice = input('Choose an option: ')
        if choice == '1':
            add_task(user)
        elif choice == '2':
            tasks = list_tasks(user)
            show_tasks_with_reminders(tasks)
        elif choice == '3':
            tasks = list_tasks(user, sort_by_priority=True)
            show_tasks_with_reminders(tasks)
        elif choice == '4':
            task_id = input('Enter task ID to complete: ')
            complete_task(task_id, user)
            print('Task marked as completed!')
        elif choice == '5':
            task_id = input('Enter task ID to delete: ')
            delete_task(task_id, user)
            print('Task deleted!')
        elif choice == '6':
            task_id = input('Enter task ID to edit: ')
            edit_task(task_id, user)
        elif choice == '7':
            task_id = input('Enter task ID to star: ')
            star_task(task_id, user)
        elif choice == '8':
            export_tasks_csv(user)
        elif choice == '9':
            keyword = input('Enter keyword to search: ')
            results = search_tasks(user, keyword)
            show_tasks_with_reminders(results)
        elif choice == '10':
            export_tasks_excel(user)
        elif choice == '11':
            undo_last_action(user)
        elif choice == '12':
            break
        else:
            print('Invalid choice. Try again.')

import datetime
def show_tasks_with_reminders(tasks):
    now = datetime.datetime.now()
    for t in tasks:
        status = '✓' if t[6] else ' '
        star = '*' if t[7] else ' '
        due = f' (Due: {t[2]})' if t[2] else ''
        reminder = ''
        if t[2]:
            try:
                due_time = datetime.datetime.strptime(t[2], '%Y-%m-%d %H:%M')
                if 0 <= (due_time - now).total_seconds() <= 86400:
                    reminder = '  <<< REMINDER: Due soon!'
            except Exception:
                pass
        print(f'{t[0]}. [{status}]{star} {t[1]}{due} [Priority: {t[3]}] [Category: {t[4]}]{reminder}')
        if t[5]:
            print(f'    Notes: {t[5]}')

if __name__ == '__main__':
    main()
