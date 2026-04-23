from chat import get_response
print('✓ Successfully imported get_response from chat module')
try:
    response = get_response('hello')
    print('✓ Successfully called get_response with message: "hello"')
    print(f'Response type: {type(response).__name__}')
    if response:
        response_str = str(response)[:200]
        print(f'Response preview: {response_str}')
    else:
        print('Response: (empty or None)')
except Exception as e:
    print(f'✗ Error calling get_response: {e}')
    import traceback
    traceback.print_exc()
