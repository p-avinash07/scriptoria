import os
import sys
from dotenv import load_dotenv

# Ensure root project directory is in python path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

load_dotenv(os.path.join(root_dir, '.env'))

from backend.app import create_app

app = create_app()

if __name__ == '__main__':
    print("Starting Scriptoria Server from modular backend package...")
    app.run(host='127.0.0.1', port=5000, debug=True, use_reloader=False)
