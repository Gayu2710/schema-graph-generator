from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# FastAPI app
app = FastAPI(title="Schema Graph Viewer")

# Mount static folder for CSS/JS/images
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Jinja2 templates folder
templates = Jinja2Templates(directory="app/templates")

# Home page: serve UI
@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Example API endpoint for graph data
@app.get("/graph")
async def get_graph():
    # Replace this with your actual graph fetching logic
    graph_data = {
        "nodes": [{"id": 1, "label": "Person"}, {"id": 2, "label": "Company"}],
        "edges": [{"from": 1, "to": 2, "relation": "works_at"}]
    }
    return JSONResponse(content=graph_data)

