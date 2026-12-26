import uvicorn
from setup_accounts import configure

if __name__=='__main__':
    configure()
    print('Vigie — ouvrir http://127.0.0.1:8000')
    uvicorn.run('backend.main:app',host='127.0.0.1',port=8000,access_log=False)
