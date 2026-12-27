from flask import Flask, request, jsonify
import pymysql
import os

app = Flask(__name__)


def get_db():
    return pymysql.connect(
        host=os.environ.get('DB_HOST'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASSWORD'),
        port=int(os.environ.get('DB_PORT', 3306)),
        database='taskmanager',
        cursorclass=pymysql.cursors.DictCursor
    )


@app.route('/')
def index():
    return ("""<html>
    <body>
    <h2>Task Manager</h2>
    <form method="POST" action="/tasks">
    <input type="text" name="title" placeholder="Enter task" required>
    <button type="submit">Add Task</button>
    </form>
    <br>
    <a href="/tasks">View all tasks</a>
    </body>
    </html>""")


@app.route('/tasks', methods=['GET'])
def get_tasks():
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM tasks")
            tasks = cursor.fetchall()
        return jsonify(tasks)
    finally:
        conn.close()


@app.route('/tasks', methods=['POST'])
def add_task():
    data = request.get_json(silent=True) or {}
    title = (request.form.get('title') or data.get('title') or '').strip()
    if not title:
        if request.is_json or request.headers.get('Accept') == 'application/json':      # noqa: E501
            return jsonify({"error": "title is required"}), 400
        return ("""<html>
        <body>
        <p>Task title is required.</p>
        <a href="/">Go back</a>
        </body>
        </html>"""), 400

    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
            task_id = cursor.lastrowid
        conn.commit()

        if request.is_json or request.headers.get('Accept') == 'application/json':      # noqa: E501
            return jsonify({"id": task_id, "title": title, "status": "added"}), 201     # noqa: E501
        return ("""<html>
        <body>
        <p>Task added.</p>
        <a href="/">Go back</a>
        </body>
        </html>""")
    finally:
        conn.close()


@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
            if cursor.rowcount == 0:
                return jsonify({"error": "Task not found", "id": task_id}), 404
        conn.commit()
        return jsonify({"status": "deleted", "id": task_id}), 200
    finally:
        conn.close()


if __name__ == '__main__':
    app.run()
