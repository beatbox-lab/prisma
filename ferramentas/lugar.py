# onde ficam as leituras. Mude com a variavel de ambiente PRISMA (a mesma pasta do Prisma.ini)
import os,sys
AQUI=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'
PASTA=os.environ.get('PRISMA','C:/Prisma').replace('\\','/').rstrip('/')+'/'
if AQUI not in sys.path:sys.path.insert(0,AQUI)
