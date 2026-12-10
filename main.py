from fastapi import FastAPI, HTTPException, Response
from datetime import datetime
from typing import Any
from random import randint



app = FastAPI()

data : Any = [
    {
        "campaign_id" : 1,
        "name" : "Summer Launch",
        "created_at" : datetime.now(),
        "due_date" : datetime.now()
    },
    {
        "campaign_id" : 2,
        "name" : "Black Launch",
        "created_at" : datetime.now(),
        "due_date" : datetime.now()
    }

]
@app.get("/")
async def root():
    return {"message": "Pixel_3xlxlxl"}

@app.get("/campaigns")
async def campaings():
    return {"message": data}


@app.get("/campaigns/{id}")
async def read_campaigns(id:int):
    for camp in data:
        if camp.get("campaign_id") == id:
            return {"message": camp.get("name")}
    raise HTTPException(status_code=404)

@app.post("/campaigns")
async def create_campaigns(body: dict[str,Any]):
        new : Any = {
            "campaign_id" : randint(3, 999),
            "name" : body.get("name"),
            "created_at" : datetime.now(),
            "due_date" : body.get("due_date")

        }
        data.append(new)
        return {"campaign": new}

@app.put("/campaings/{id}")
async def update(id:int, body:dict[str,Any]):
    for index, campaign in enumerate(data):
        if campaign.get("campaign_id") == id:
            new : Any = {
                "campaign_id" : id,
                "name" : body.get("name"),
                "created_at" : datetime.now(),
                "due_date" : body.get("due_date")
            }
            data[index] = new
            return {"campaign": new}
    raise HTTPException(status_code=404)
     


@app.delete("/campaings/{id}")
async def update(id:int):
    for index, campaign in enumerate(data):
        if campaign.get("campaign_id") == id:
            data.pop(index)
            return Response(status_code=204)
    raise HTTPException(status_code=404)






