from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from authlib.integrations.starlette_client import OAuth
from github import Github
import os
import shutil
import subprocess
from dotenv import load_dotenv

load_dotenv()

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace "*" with your specific Vercel URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "super-secret"))

oauth = OAuth()
oauth.register(
    name='github',
    client_id=os.getenv("GITHUB_CLIENT_ID"),
    client_secret=os.getenv("GITHUB_CLIENT_SECRET"),
    access_token_url='https://github.com/login/oauth/access_token',
    access_token_params=None,
    authorize_url='https://github.com/login/oauth/authorize',
    authorize_params=None,
    api_base_url='https://api.github.com/',
    client_kwargs={'scope': 'user:email repo'},
)

# Mock DB for projects
projects_db = {}

@app.get("/login")
async def login(request: Request):
    redirect_uri = request.url_for('auth')
    return await oauth.github.authorize_redirect(request, str(redirect_uri))

@app.get("/auth")
async def auth(request: Request):
    token = await oauth.github.authorize_access_token(request)
    user = token.get('userinfo')
    if user:
        request.session['user'] = user
        request.session['github_token'] = token['access_token']
    return RedirectResponse(url='/')

@app.post("/import")
async def import_project(repo_url: str, request: Request):
    user = request.session.get('user')
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    repo_name = repo_url.split("/")[-1].replace(".git", "")
    workspace_path = f"/home/engine/workspaces/{user['login']}/{repo_name}"
    
    if os.path.exists(workspace_path):
        shutil.rmtree(workspace_path)
    
    os.makedirs(os.path.dirname(workspace_path), exist_ok=True)
    
    # Clone the repo
    try:
        subprocess.run(["git", "clone", repo_url, workspace_path], check=True)
        projects_db[repo_name] = workspace_path
        return {"status": "success", "path": workspace_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files/{repo_name}/{file_path:path}")
async def get_file_content(repo_name: str, file_path: str):
    path = projects_db.get(repo_name)
    if not path:
        raise HTTPException(status_code=404, detail="Project not found")
    
    full_path = os.path.join(path, file_path)
    if not os.path.exists(full_path):
        raise HTTPException(status_code=404, detail="File not found")
        
    try:
        with open(full_path, "r") as f:
            return {"content": f.read(), "path": file_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/files/{repo_name}/{file_path:path}")
async def save_file_content(repo_name: str, file_path: str, request: Request):
    data = await request.json()
    content = data.get("content")
    path = projects_db.get(repo_name)
    if not path:
        raise HTTPException(status_code=404, detail="Project not found")
    
    full_path = os.path.join(path, file_path)
    try:
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w") as f:
            f.write(content)
        return {"status": "saved"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Placeholder for Agent Chat endpoint
@app.post("/chat")
async def chat(message: str, repo_name: str):
    # This would link to the LangGraph agent created earlier
    # For now, just a placeholder
    return {"reply": f"Processing '{message}' in {repo_name}..."}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
