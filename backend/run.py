import os
from dotenv import load_dotenv

# Load .env from root or backend directory
base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
env_file = os.path.join(base_dir, '.env')
if os.path.exists(env_file):
    load_dotenv(env_file)
else:
    load_dotenv()

from backend.app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True, use_reloader=False)
