"""Création ou réinitialisation locale, sans mot de passe en clair dans le dépôt."""
from getpass import getpass
from backend import database as db

def configure(force=False):
    db.init()
    for user in ('admin','technicien'):
        with db.connection() as con:
            exists=con.execute('SELECT 1 FROM utilisateurs WHERE login=?',(user,)).fetchone()
        if exists and not force:
            continue
        while True:
            print(f'Compte {user} — au moins 10 caractères. Saisie masquée.')
            pwd=getpass('Nouveau mot de passe : ')
            if len(pwd)>=10 and pwd==getpass('Confirmer : '):
                db.password(user,pwd)
                break
            print('Saisie trop courte ou confirmation différente.')

if __name__=='__main__':
    configure(True)
