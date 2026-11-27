from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.process_mining import ProcessMining
from backend.app.models.process_mining import DigitalTwinScenario

router=APIRouter(prefix='/api/v1/process-intelligence',tags=['Process Intelligence'])
@router.get('/analyze')
def analyze(db:Session=Depends(get_db)): return ProcessMining.analyze(db)
@router.post('/digital-twin/simulate')
def simulate(payload:dict,db:Session=Depends(get_db)): return ProcessMining.digital_twin(db,payload)
@router.get('/digital-twin/history')
def history(db:Session=Depends(get_db)):
    return [{'id':x.id,'name':x.name,'input_data':x.input_data,'result':x.result,'created_at':x.created_at} for x in db.query(DigitalTwinScenario).order_by(DigitalTwinScenario.id.desc()).limit(30).all()]
