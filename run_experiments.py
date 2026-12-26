import sys
from backend.experiments import campaign

if __name__=='__main__':
    result=campaign('--rapide' in sys.argv)
    print('E02 · différence A − F',result['E02']['delta'])
