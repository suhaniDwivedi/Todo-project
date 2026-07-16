# Todo Debug Lab

This is a Django REST Framework based Todo application with a beautiful Single Page Application (SPA) frontend.

## Setup Instructions

### 1. Create a Virtual Environment

Open your terminal, navigate to the project root directory, and run the following command to create a virtual environment:

```bash
python -m venv venv
```

### 2. Activate the Virtual Environment

Before installing dependencies or running the server, you need to activate the virtual environment.

- **Windows:**
  ```bash
  .\venv\Scripts\activate
  ```
- **macOS and Linux:**
  ```bash
  source venv/bin/activate
  ```

### 3. Install Requirements

With the virtual environment activated, install the required packages:

```bash
pip install -r requirements.txt
```

### 4. Run the Application

Navigate to the directory containing `manage.py`, apply any missing migrations (if needed), and run the server:

```bash
cd todo_debug_lab
python manage.py runserver
```

You can now access the full SPA frontend by navigating to `http://127.0.0.1:8000/` in your browser.
