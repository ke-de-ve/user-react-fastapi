# User app

## Installing

1. Python
   * Install **uv, Python 3.12, fastapi, pydantic** 
   ```shell
   curl -LsSf https://astral.sh/uv/install.sh | sh   
   uv python install 3.12
   uv pip install fastapi, pydantic
   
   uv pip freeze > requirements.txt
   # edit requirements.txt to remove unrelated libraries
   
   pip install -r requirements.txt
   ```
   
2. FrontEnd
   * Initialize the frontend in app/
   ```shell
   cd app
   npm init -y
   npm install react-router-dom
   npm install -D typescript vite @vitejs/plugin-react @types/react @types/react-dom
   ```
3. start the app
   ```shell
   cd backend
   uvicorn main:app  --host 0.0.0.0 --port 8000 # --reload
   
   cd app
   uv vite 0.0.0.0:5173 
   ```
   ```shell
   
   
    
   ```

