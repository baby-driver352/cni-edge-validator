import os   
import re
import socket
from datetime import date

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import RedirectResponse


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


app = FastAPI(title="CNI EDGE VALIDATOR")

CNI_PATTERN = re.compile(r"^\d{9}$")
OFFICE = os.getenv("NODE_NAME", socket.gethostname())



class CNIRequest(BaseModel):
    cni_number: str
    expiry_date: date


def validate_cni(cni_number: str, expiry_date: date, today: date | None = None) -> list[str]:
    today = today or date.today()
    errors = []
    if not CNI_PATTERN.match(cni_number):
        errors.append("CNI number must be exactly 9 digits")
    if expiry_date < today:
        errors.append("CNI is expired")
    return errors


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/validate")
def validate(req: CNIRequest):
    errors = validate_cni(req.cni_number, req.expiry_date)
    return {"valid": not errors, "errors": errors, "validated_by": OFFICE}
