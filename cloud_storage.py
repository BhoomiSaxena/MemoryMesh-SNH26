"""Server-only REST access; random recovery keys are bearer credentials."""
import hashlib, json, re, secrets
from urllib.request import Request, urlopen
from engine import Mesh
from storage import export, restore

class CloudError(ValueError): pass

def key_id(key):
    if not re.fullmatch(r'[A-Za-z0-9_-]{43}',key): raise CloudError('Invalid workspace key.')
    return hashlib.sha256(key.encode()).hexdigest()

class CloudStore:
    def __init__(self,url,secret):
        if not re.fullmatch(r'https://[a-z0-9]+\.supabase\.co/?',url): raise CloudError('Invalid Supabase URL.')
        self.url=url.rstrip('/')+'/rest/v1/memorymesh_workspaces'; self.secret=secret
    def request(self,method,query='',body=None):
        headers={'apikey':self.secret,'Content-Type':'application/json','Prefer':'return=representation'}
        if self.secret.startswith('eyJ'): headers['Authorization']='Bearer '+self.secret
        try:
            req=Request(self.url+query,data=None if body is None else json.dumps(body).encode(),headers=headers,method=method)
            with urlopen(req,timeout=15) as response: return json.load(response)
        except Exception: raise CloudError('Cloud request failed. Reopen your workspace to check the last saved state before retrying.') from None
    def create(self):
        key=secrets.token_urlsafe(32); mesh=Mesh(':memory:')
        self.request('POST',body={'id':key_id(key),'revision':0,'state':json.loads(export(mesh))})
        return key,mesh,0
    def open_browser(self,key):
        ident=key_id(key)
        rows=self.request('GET','?id=eq.'+ident+'&select=revision,state')
        if not rows:
            mesh=Mesh(':memory:')
            try:
                self.request('POST',body={'id':ident,'revision':0,'state':json.loads(export(mesh))})
            except CloudError:
                # A parallel tab may have created it; never overwrite.
                mesh.db.close()
                return self.load(key)
            return mesh,0
        return self.load(key)
    def load(self,key):
        rows=self.request('GET','?id=eq.'+key_id(key)+'&select=revision,state')
        if len(rows)!=1: raise CloudError('Workspace not found.')
        mesh=Mesh(':memory:'); restore(mesh,json.dumps(rows[0]['state'])); return mesh,rows[0]['revision']
    def save(self,key,mesh,revision):
        raw=export(mesh)
        # Enforce the same limits and validation as reopening a backup.
        check=Mesh(':memory:')
        try: restore(check,raw)
        finally: check.db.close()
        rows=self.request('PATCH',f'?id=eq.{key_id(key)}&revision=eq.{revision}',{'revision':revision+1,'state':json.loads(raw)})
        if len(rows)!=1: raise CloudError('Workspace changed in another session. Reopen it before retrying.')
        return revision+1

def mutate(mesh,operation,save):
    before=mesh.db.serialize()
    try:
        result=operation(); save(); return result
    except Exception:
        mesh.db.rollback(); mesh.db.deserialize(before); raise
