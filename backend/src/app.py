from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import pandas as pd


app = FastAPI()


@app.get('/', response_class=HTMLResponse)
async def index():
    try:
        df = pd.read_csv('data/outputs/updated_providers.csv')
        # simple HTML table
        return df.to_html(classes='table')
    except Exception as e:
        return f"<h3>No results yet</h3><p>{e}</p>"