from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.models.user import User
from backend.app.models.master_data import Customer, Product
from backend.app.models.data_governance import DataGovernancePolicy, DataQualityIssue, PrivacyRequest
from backend.app.models.security import SecurityEvent
from backend.app.core.security import get_current_user, require_admin

router=APIRouter(prefix="/api/v1/data-governance",tags=["data-governance"])

class PolicyUpdate(BaseModel):
    retention_days:int=Field(ge=30,le=3650)
    quality_threshold:int=Field(ge=50,le=100)
    classify_customer_data:bool=True
    classify_financial_data:bool=True
class PrivacyCreate(BaseModel):
    request_type:str=Field(pattern="^(access|correction|deletion|export)$")
    subject:str=Field(min_length=2,max_length=160)
    reason:str=Field(min_length=5,max_length=1000)

def policy(db):
    p=db.query(DataGovernancePolicy).first()
    if not p:
        p=DataGovernancePolicy(); db.add(p); db.commit(); db.refresh(p)
    return p

def scan(db):
    issues=[]
    for c in db.query(Customer).all():
        if not c.email and not c.phone: issues.append(("Customer",c.code,"missing-contact","medium",f"Customer {c.name} has neither email nor phone."))
        if not c.name.strip(): issues.append(("Customer",c.code,"missing-name","high","Customer name is empty."))
    seen=set()
    for c in db.query(Customer).all():
        key=(c.name.strip().lower(),(c.phone or '').strip())
        if key in seen and key[0]: issues.append(("Customer",c.code,"possible-duplicate","high",f"Possible duplicate customer: {c.name}."))
        seen.add(key)
    for p in db.query(Product).all():
        if not p.sku or not p.name.strip(): issues.append(("Product",str(p.id),"missing-master-data","high","Product SKU or name is missing."))
        if p.price < 0: issues.append(("Product",str(p.id),"negative-price","critical","Product price cannot be negative."))
    return issues

@router.get('/overview')
def overview(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    p=policy(db); issues=db.query(DataQualityIssue).filter(DataQualityIssue.status=='open').all(); requests=db.query(PrivacyRequest).all()
    score=max(0,100-len([x for x in issues if x.severity=='critical'])*20-len([x for x in issues if x.severity=='high'])*8-len([x for x in issues if x.severity=='medium'])*3)
    return {'score':score,'threshold':p.quality_threshold,'open_issues':len(issues),'privacy_requests':len(requests),'pending_requests':sum(r.status=='pending' for r in requests),'retention_days':p.retention_days,'classified_domains':sum([p.classify_customer_data,p.classify_financial_data])}

@router.get('/issues')
def issues(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return [{'id':x.id,'entity':x.entity,'record_ref':x.record_ref,'issue_type':x.issue_type,'severity':x.severity,'detail':x.detail,'status':x.status,'created_at':x.created_at.isoformat()} for x in db.query(DataQualityIssue).order_by(DataQualityIssue.created_at.desc()).limit(200).all()]

@router.post('/scan')
def run_scan(request:Request,db:Session=Depends(get_db),admin:User=Depends(require_admin)):
    raw=scan(db); db.query(DataQualityIssue).filter(DataQualityIssue.status=='open').update({'status':'resolved'})
    for entity,ref,typ,severity,detail in raw: db.add(DataQualityIssue(entity=entity,record_ref=ref,issue_type=typ,severity=severity,detail=detail))
    db.add(SecurityEvent(actor=admin.username,event_type='data_quality_scan',severity='info',detail=f'{len(raw)} issues detected',ip_address=request.client.host if request.client else 'unknown'))
    db.commit(); return {'issues_found':len(raw),'score':max(0,100-sum({'critical':20,'high':8,'medium':3,'low':1}.get(x[3],1) for x in raw))}

@router.post('/policy')
def update_policy(payload:PolicyUpdate,request:Request,db:Session=Depends(get_db),admin:User=Depends(require_admin)):
    p=policy(db); p.retention_days=payload.retention_days; p.quality_threshold=payload.quality_threshold; p.classify_customer_data=payload.classify_customer_data; p.classify_financial_data=payload.classify_financial_data
    db.add(SecurityEvent(actor=admin.username,event_type='data_governance_policy_changed',severity='warning',detail='Data governance policy updated',ip_address=request.client.host if request.client else 'unknown')); db.commit(); return {'message':'Data governance policy updated'}

@router.get('/privacy')
def privacy(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return [{'id':r.id,'requester':r.requester,'request_type':r.request_type,'subject':r.subject,'reason':r.reason,'status':r.status,'approved_by':r.approved_by,'created_at':r.created_at.isoformat(),'completed_at':r.completed_at.isoformat() if r.completed_at else None} for r in db.query(PrivacyRequest).order_by(PrivacyRequest.created_at.desc()).all()]

@router.post('/privacy')
def create_privacy(payload:PrivacyCreate,request:Request,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    r=PrivacyRequest(requester=user.username,request_type=payload.request_type,subject=payload.subject,reason=payload.reason); db.add(r); db.add(SecurityEvent(actor=user.username,event_type='privacy_request_created',severity='warning',detail=f'{payload.request_type} for {payload.subject}',ip_address=request.client.host if request.client else 'unknown')); db.commit(); db.refresh(r); return {'id':r.id,'status':r.status}

@router.post('/privacy/{request_id}/approve')
def approve_privacy(request_id:int,request:Request,db:Session=Depends(get_db),admin:User=Depends(require_admin)):
    r=db.get(PrivacyRequest,request_id)
    if not r: raise HTTPException(404,'Privacy request not found')
    r.status='approved'; r.approved_by=admin.username; db.add(SecurityEvent(actor=admin.username,event_type='privacy_request_approved',severity='warning',detail=f'Request {r.id} approved',ip_address=request.client.host if request.client else 'unknown')); db.commit(); return {'status':r.status}

@router.post('/privacy/{request_id}/complete')
def complete_privacy(request_id:int,request:Request,db:Session=Depends(get_db),admin:User=Depends(require_admin)):
    r=db.get(PrivacyRequest,request_id)
    if not r: raise HTTPException(404,'Privacy request not found')
    if r.status!='approved': raise HTTPException(400,'Request must be approved first')
    r.status='completed'; r.completed_at=datetime.utcnow(); db.add(SecurityEvent(actor=admin.username,event_type='privacy_request_completed',severity='warning',detail=f'Request {r.id} completed',ip_address=request.client.host if request.client else 'unknown')); db.commit(); return {'status':r.status}
