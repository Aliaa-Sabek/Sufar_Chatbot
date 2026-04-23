import sys
print('Python version:', sys.version)
print('Attempting to import chat module...')
import time
start = time.time()
try:
    from chat import get_response
    elapsed = time.time() - start
    print(f'? Successfully imported get_response in {elapsed:.2f}s')
except KeyboardInterrupt:
    print('? Import interrupted - SSL/network initialization issue')
except Exception as e:
    print(f'? Error: {type(e).__name__}: {e}')
