"""Run due DR validation policies. Run as a dedicated worker process."""
import time
from backend.app.db.session import SessionLocal
from backend.app.services.dr_validation import DRValidationService

def main():
    while True:
        db=SessionLocal()
        try:
            results=DRValidationService.run_due(db,'dr-validation-scheduler')
            if results:
                print(f"DR validation scheduler processed {len(results)} item(s)",flush=True)
        except Exception as exc:
            print(f"DR validation scheduler error: {exc}",flush=True)
        finally:
            db.close()
        time.sleep(60)

if __name__=='__main__':
    main()
