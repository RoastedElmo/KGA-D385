================================================================================
KGA-D385 (Knowledge Gate Alpha)
================================================================================

OVERVIEW
--------
KGA-D385 is a Python-based study and assessment web application powered by a
local backend server and JSON module data (MODULES.json). It serves interactive
study content and quiz layers directly through your local browser.


PREREQUISITES
-------------
- Python 3.10 or higher (tested with Python 3.13)
- Git (to clone the repository)
- Any required Python packages used by main.py (e.g., fastapi, uvicorn)


QUICK START
-----------
1. Clone the repository:
   git clone https://github.com/RoastedElmo/KGA-D385.git
   cd KGA-D385

2. (Optional) Create and activate a virtual environment:
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate

3. Install dependencies (if applicable):
   pip install fastapi uvicorn

4. Start the application:
   python main.py

5. Open your web browser and navigate to the local address shown in the
   terminal (for example: http://127.0.0.1:8000 or the port displayed on
   startup).


PROJECT STRUCTURE
-----------------
- main.py        : Entry point that launches the local web server and API
- MODULES.json   : Study modules and question banks loaded at startup
- CHAPTERS/      : Chapter source content
- MODULES/       : Additional module resources
- NOTES/         : Reference notes
- static/        : Frontend CSS, JavaScript, and static assets
- Templates/     : HTML templates served by the application


STOPPING THE SERVER
-------------------
Press Ctrl+C in the terminal window running main.py to shut down the server.
================================================================================