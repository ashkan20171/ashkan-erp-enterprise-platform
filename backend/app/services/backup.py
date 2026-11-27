from __future__ import annotations
from datetime import datetime, timezone, timedelta
from pathlib import Path
import os, shutil, sqlite3, subprocess
from backend.app.core.config import settings
from backend.app.db.session import engine

class BackupService:
    def __init__(self):
        self.dir = Path(settings.backup_dir).resolve()
        self.dir.mkdir(parents=True, exist_ok=True)

    def _db_url(self):
        return str(engine.url)

    def create(self) -> dict:
        stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        url=self._db_url()
        if url.startswith("sqlite"):
            source=Path(url.split("///",1)[-1])
            target=self.dir/f"ashkanerp-{stamp}.sqlite3"
            if source.exists(): shutil.copy2(source,target)
            else:
                target.touch()
            return self._result(target,"sqlite")
        target=self.dir/f"ashkanerp-{stamp}.dump"
        env=os.environ.copy()
        if getattr(engine.url,"password",None): env["PGPASSWORD"]=engine.url.password
        host=engine.url.host or "localhost"; port=str(engine.url.port or 5432); user=engine.url.username or "postgres"; db=engine.url.database or "ashkanerp"
        cmd=["pg_dump","-Fc","-h",host,"-p",port,"-U",user,"-d",db,"-f",str(target)]
        try: subprocess.run(cmd,env=env,check=True,capture_output=True,text=True)
        except FileNotFoundError as e: raise RuntimeError("pg_dump is not installed in the runtime image") from e
        return self._result(target,"postgresql")

    def _result(self,path:Path,kind:str):
        import hashlib
        digest=hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else ""
        return {"file":path.name,"path":str(path),"database":kind,"size_bytes":path.stat().st_size if path.exists() else 0,"sha256":digest,"created_at":datetime.now(timezone.utc).isoformat()}

    def list_backups(self):
        rows=[]
        for p in sorted(self.dir.glob("ashkanerp-*"), reverse=True):
            if p.is_file(): rows.append(self._result(p,"sqlite" if p.suffix==".sqlite3" else "postgresql"))
        return rows[:100]

    def cleanup(self):
        cutoff=datetime.now(timezone.utc)-timedelta(days=max(1,settings.backup_retention_days))
        removed=[]
        for p in self.dir.glob("ashkanerp-*"):
            if p.is_file() and datetime.fromtimestamp(p.stat().st_mtime,tz=timezone.utc)<cutoff:
                p.unlink(); removed.append(p.name)
        return removed
