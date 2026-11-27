# Smart Task Manager

A simple full-stack web application developed using Python Flask and MongoDB Atlas to manage daily tasks efficiently.

## About the Project

Smart Task Manager allows users to organize their daily activities by adding, viewing, editing, deleting, and tracking tasks. It provides a simple dashboard to monitor completed and pending tasks.

## Technologies Used

- **Frontend:** HTML, CSS, Bootstrap
- **Backend:** Python Flask
- **Database:** MongoDB Atlas
- **Database Connectivity:** PyMongo
- **Environment Management:** Python-dotenv

## Features

- Add new tasks
- View all tasks
- Edit existing tasks
- Delete tasks
- Mark tasks as completed or pending
- Search tasks by title
- Filter tasks by status
- Dashboard with task statistics

## Project Structure

```text
Smart_Task_Manager/
│
├── app.py
├── .env
├── .gitignore
├── requirements.txt
│
├── templates/
│   └── index.html
│
└── static/
    └── style.css
```

## Installation and Setup

1. Clone the repository:

   `git clone YOUR_REPOSITORY_URL`

2. Open the project folder:

   `cd Smart_Task_Manager`

3. Create a virtual environment:

   `python -m venv .venv`

4. Activate the virtual environment:

   `.\.venv\Scripts\Activate.ps1`

5. Install dependencies:

   `pip install -r requirements.txt`

6. Create a `.env` file in the project directory and add:

   ```env
   MONGO_URI=your_mongodb_connection_string
   SECRET_KEY=your_secret_key
   ```

7. Run the application:

   `python app.py`

8. Open your browser and visit:

   `http://127.0.0.1:5000`

## Database

The application uses MongoDB Atlas to store task information in the `smart_task_manager` database and `tasks` collection.

## Future Improvements

- Add user authentication
- Add task deadlines and reminders
- Add task priority levels
- Improve dashboard analytics

## Developed By

**Anushka Singh**  
B.Tech – Computer Science and Engineering

---

*Smart Task Manager – Organize your tasks, manage your time.*