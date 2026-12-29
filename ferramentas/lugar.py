# onde ficam as leituras. Mude com a variavel de ambiente PERCEPCAO (a mesma pasta do Percepcao.ini)
import os,sys
AQUI=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'
PASTA=os.environ.get('PERCEPCAO','C:/Percepcao').replace('\\','/').rstrip('/')+'/'
if AQUI not in sys.path:sys.path.insert(0,AQUI)
