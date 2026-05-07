def edit_task(task_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT description, due FROM tasks WHERE id = ?', (task_id,))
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
    c.execute('UPDATE tasks SET description = ?, due = ? WHERE id = ?', (new_desc, new_due, task_id))
    conn.commit()
    conn.close()
    print('Task updated!')
import sqlite3

DB_NAME = 'todo.db'

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        description TEXT NOT NULL,
        due TEXT,
        completed INTEGER DEFAULT 0
    )''')
    conn.commit()
    conn.close()

def add_task(description):
    due = input('Enter due date and time (YYYY-MM-DD HH:MM) or leave blank: ')
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('INSERT INTO tasks (description, due) VALUES (?, ?)', (description, due if due else None))
    conn.commit()
    conn.close()

def list_tasks():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT id, description, due, completed FROM tasks')
    tasks = c.fetchall()
    conn.close()
    return tasks

def complete_task(task_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('UPDATE tasks SET completed = 1 WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()

def delete_task(task_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()

def main():
    init_db()
    while True:
        print('\nTo-Do List')
        print('1. Add Task')
        print('2. View Tasks')
        print('3. Complete Task')
        print('4. Delete Task')
        print('5. Edit Task')
        print('6. Exit')
        choice = input('Choose an option: ')
        if choice == '1':
            desc = input('Enter task description: ')
            add_task(desc)
            print('Task added!')
        elif choice == '2':
            tasks = list_tasks()
            for t in tasks:
                status = '✓' if t[3] else ' '
                due = f' (Due: {t[2]})' if t[2] else ''
                print(f'{t[0]}. [{status}] {t[1]}{due}')
        elif choice == '3':
            task_id = input('Enter task ID to complete: ')
            complete_task(task_id)
            print('Task marked as completed!')
        elif choice == '4':
            task_id = input('Enter task ID to delete: ')
            delete_task(task_id)
            print('Task deleted!')
        elif choice == '5':
            task_id = input('Enter task ID to edit: ')
            edit_task(task_id)
        elif choice == '6':
            break
        else:
            print('Invalid choice. Try again.')

if __name__ == '__main__':
    main()
