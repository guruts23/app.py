from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import threading
import time
import uuid

app = FastAPI()

# stockage mémoire simple
jobs = {}

class StartRequest(BaseModel):
    verification_url: str

class SubmitRequest(BaseModel):
    answers: dict


def solver_worker(job_id, index):
    print(f"[Solver {index}] started for job {job_id}")
    
    # simulation attente token
    time.sleep(5)

    while True:
        job = jobs.get(job_id)
        if not job:
            return
        
        if job["answers"] is not None:
            print(f"[Solver {index}] submitting answer: {job['answers']}")
            job["status"] = "submitted"
            return
        
        time.sleep(1)


@app.get("/")
def home():
    return {"status": "solver server running"}


@app.post("/solve/start")
def start_solver(req: StartRequest):
    job_id = str(uuid.uuid4())

    jobs[job_id] = {
        "verification_url": req.verification_url,
        "answers": None,
        "status": "running"
    }

    # lancer 3 threads
    for i in range(3):
        t = threading.Thread(target=solver_worker, args=(job_id, i))
        t.start()

    return {"job_id": job_id}


@app.post("/solve/submit/{job_id}")
def submit_answers(job_id: str, req: SubmitRequest):
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    job["answers"] = req.answers
    return {"status": "answers received"}


@app.get("/solve/status/{job_id}")
def status(job_id: str):
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "status": job["status"],
        "answers": job["answers"]
    }
