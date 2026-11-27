
from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo import MongoClient
from bson.objectid import ObjectId
from dotenv import load_dotenv
from datetime import datetime
from pymongo.errors import PyMongoError
import os

# -----------------------------------
# Application Configuration
# -----------------------------------

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "task-manager-secret")

# -----------------------------------
# MongoDB Database Connection
# -----------------------------------

MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise RuntimeError("MongoDB connection string is missing in .env")

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client["smart_task_manager"]
tasks_collection = db["tasks"]

# -----------------------------------
# Helper Functions
# -----------------------------------

def get_task(task_id):
    """Find a task using its MongoDB ID."""
    if not ObjectId.is_valid(task_id):
        return None

    return tasks_collection.find_one({
        "_id": ObjectId(task_id)
    })


def get_dashboard_stats():
    """Calculate dashboard task statistics."""
    total = tasks_collection.count_documents({})
    completed = tasks_collection.count_documents({
        "completed": True
    })
    pending = total - completed

    return total, completed, pending


# -----------------------------------
# Home / Dashboard Route
# -----------------------------------

@app.route("/")
def home():

    search = request.args.get("search", "").strip()
    status = request.args.get("status", "all")

    query = {}

    if search:
        query["title"] = {
            "$regex": search,
            "$options": "i"
        }

    if status == "pending":
        query["completed"] = False

    elif status == "completed":
        query["completed"] = True

    all_tasks = list(
        tasks_collection.find(query).sort("_id", -1)
    )

    total, completed, pending = get_dashboard_stats()

    return render_template(
        "index.html",
        all_tasks=all_tasks,
        total=total,
        completed=completed,
        pending=pending,
        search=search,
        status=status,
        edit_task=None
    )


# -----------------------------------
# Add New Task
# -----------------------------------

@app.route("/add", methods=["POST"])
def add_task():

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "Medium")
    due_date = request.form.get("due_date", "").strip()

    if not title:
        flash("Task title is required!", "danger")
        return redirect(url_for("home"))

    if priority not in ["Low", "Medium", "High"]:
        priority = "Medium"

    new_task = {
        "title": title,
        "description": description,
        "priority": priority,
        "due_date": due_date,
        "completed": False,
        "created_at": datetime.now()
    }

    try:
        tasks_collection.insert_one(new_task)
        flash("Task added successfully!", "success")

    except PyMongoError:
        flash("Unable to add task. Please try again.", "danger")

    return redirect(url_for("home"))


# -----------------------------------
# Edit Existing Task
# -----------------------------------

@app.route("/edit/<task_id>", methods=["GET", "POST"])
def edit_task(task_id):

    task = get_task(task_id)

    if not task:
        flash("Task not found!", "danger")
        return redirect(url_for("home"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", "Medium")
        due_date = request.form.get("due_date", "").strip()

        if not title:
            flash("Task title cannot be empty!", "danger")
            return redirect(url_for("edit_task", task_id=task_id))

        if priority not in ["Low", "Medium", "High"]:
            priority = "Medium"

        try:
            tasks_collection.update_one(
                {"_id": ObjectId(task_id)},
                {"$set": {
                    "title": title,
                    "description": description,
                    "priority": priority,
                    "due_date": due_date
                }}
            )

            flash("Task updated successfully!", "success")

        except PyMongoError:
            flash("Unable to update task.", "danger")

        return redirect(url_for("home"))

    all_tasks = list(tasks_collection.find().sort("_id", -1))
    total, completed, pending = get_dashboard_stats()

    return render_template(
        "index.html",
        all_tasks=all_tasks,
        total=total,
        completed=completed,
        pending=pending,
        search="",
        status="all",
        edit_task=task
    )


# -----------------------------------
# Mark Task as Completed / Pending
# -----------------------------------

@app.route("/toggle/<task_id>")
def toggle_task(task_id):

    task = get_task(task_id)

    if not task:
        flash("Task not found!", "danger")
        return redirect(url_for("home"))

    try:
        tasks_collection.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {
                "completed": not task["completed"]
            }}
        )

        flash("Task status updated!", "success")

    except PyMongoError:
        flash("Unable to update task status.", "danger")

    return redirect(url_for("home"))


# -----------------------------------
# Delete Task
# -----------------------------------

@app.route("/delete/<task_id>")
def delete_task(task_id):

    if not ObjectId.is_valid(task_id):
        flash("Invalid task ID!", "danger")
        return redirect(url_for("home"))

    try:
        result = tasks_collection.delete_one({
            "_id": ObjectId(task_id)
        })

        if result.deleted_count:
            flash("Task deleted successfully!", "success")
        else:
            flash("Task not found!", "danger")

    except PyMongoError:
        flash("Unable to delete task.", "danger")

    return redirect(url_for("home"))


# -----------------------------------
# Application Error Handling
# -----------------------------------

@app.errorhandler(404)
def page_not_found(error):
    return "Page not found!", 404


# -----------------------------------
# Run Application
# -----------------------------------

if __name__ == "__main__":
    try:
        client.admin.command("ping")
        print("MongoDB Connected Successfully!")
        print("Smart Task Manager is running...")

        app.run(debug=True)

    except PyMongoError as error:
        print("MongoDB Connection Failed:", error)
