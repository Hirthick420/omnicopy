from fastapi import FastAPI, HTTPException
from datetime import datetime, timezone
from typing import Annotated, Any, Generic, Optional, TypeVar
from random import randint

from fastapi.concurrency import asynccontextmanager
from fastapi.params import Depends
from pydantic import BaseModel
from sqlmodel import Field, SQLModel, Session, create_engine, select


class Campaign(SQLModel, table = True):
    campaign_id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    due_date: Optional[datetime] = Field(default=None, index=True)
    created_at: Optional[datetime] = Field(default_factory=lambda:datetime.now(timezone.utc),nullable=True,index=True)

class CreateCampaign(SQLModel):
    name: str
    due_date: Optional[datetime] = None


sqllite_filename = "databse.db" 
sqlite_url = f"sqlite:///{sqllite_filename}"  
connect_args = {"check_same_thread":False}

engine = create_engine(sqlite_url,connect_args=connect_args) #creating engine + db

def create_db_and_tables():
    SQLModel.metadata.create_all(engine) #creating tables for the db

def get_session():
    with Session(engine) as session: #creating session
        yield session #yielding session like halting

SessionDep = Annotated[Session,Depends(get_session)] #Depending the session so that api can use the resources

@asynccontextmanager
async def lifespan(app:FastAPI):
    create_db_and_tables()
    with Session(engine) as session:
        if not session.exec(select(Campaign)).first():
            session.add_all([
                Campaign(name="Summer Launch", due_date=datetime.now()),
                Campaign(name="Black Launch", due_date=datetime.now())
            ])
            session.commit()
     
    yield


app = FastAPI(lifespan=lifespan)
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
    return {"message": "Xmas Timeeeeee"}

T = TypeVar("T")

class Response(BaseModel,Generic[T]):
    data : T

class CampaignResponse(BaseModel):
    campaigns: list[Campaign]


@app.get("/campaigns", response_model=Response[list[Campaign]])
async def read_campaigns(session: SessionDep):
    data = session.exec(select(Campaign)).all()
    return {"data":data}

@app.get("/campaigns/{id}",response_model=Response[Campaign])
async def read_campaigns(id: int, session: SessionDep):
    data = session.get(Campaign,id)
    if not data:
        raise HTTPException(status_code=404)
    return {"data":data}

@app.post("/campaigns", response_model=Response[Campaign])
async def create_campaigns(campaigns:CreateCampaign, session: SessionDep):
    db_campaign = Campaign.model_validate(campaigns)
    session.add(db_campaign)
    session.commit()
    session.refresh(db_campaign)
    return{"data":db_campaign}

@app.put("/campaigns/{id}",response_model=Response[Campaign])
async def update_campaigns(id:int, campaign: CreateCampaign, session: SessionDep):
    data = session.get(Campaign,id)
    if not data:
        raise HTTPException(status_code = 404)
    data.name = campaign.name
    data.due_date = campaign.due_date
    session.add(data)
    session.commit()
    session.refresh(data)
    return{"data":data}

@app.delete("/campaigns/{id}", status_code=204)
async def delete_campaigns(id:int, session:SessionDep):
    data = session.get(Campaign,id)
    if not data:
        raise HTTPException(status_code = 404)
    session.delete(data)
    session.commit()



# @app.get("/campaigns")
# async def campaings():
#     return {"message": data}


# @app.get("/campaigns/{id}")
# async def read_campaigns(id:int):
#     for camp in data:
#         if camp.get("campaign_id") == id:
#             return {"message": camp.get("name")}
#     raise HTTPException(status_code=404)

# @app.post("/campaigns")
# async def create_campaigns(body: dict[str,Any]):
#         new : Any = {
#             "campaign_id" : randint(3, 999),
#             "name" : body.get("name"),
#             "created_at" : datetime.now(),
#             "due_date" : body.get("due_date")

#         }
#         data.append(new)
#         return {"campaign": new}

# @app.put("/campaings/{id}")
# async def update(id:int, body:dict[str,Any]):
#     for index, campaign in enumerate(data):
#         if campaign.get("campaign_id") == id:
#             new : Any = {
#                 "campaign_id" : id,
#                 "name" : body.get("name"),
#                 "created_at" : datetime.now(),
#                 "due_date" : body.get("due_date")
#             }
#             data[index] = new
#             return {"campaign": new}
#     raise HTTPException(status_code=404)
     


# @app.delete("/campaings/{id}")
# async def update(id:int):
#     for index, campaign in enumerate(data):
#         if campaign.get("campaign_id") == id:
#             data.pop(index)
#             return Response(status_code=204)
#     raise HTTPException(status_code=404)








