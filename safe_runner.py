import sys

def audit_hook(event, args):
    # Block dangerous system operations
    blocked_events = {
        'os.system', 'os.exec', 'os.spawn', 'os.fork',
        'subprocess.Popen', 'sys._getframe'
    }
    if event in blocked_events:
        raise PermissionError(f"Security restriction: '{event}' is blocked.")
    
    # Prevent writing to files
    if event == 'open':
        mode = args[1] if len(args) > 1 else 'r'
        if 'w' in mode or 'a' in mode or '+' in mode:
            raise PermissionError("Security restriction: file writing is blocked.")

# Apply the audit hook
sys.addaudithook(audit_hook)

if len(sys.argv) > 1:
    script_path = sys.argv[1]
    # Read the user code
    with open(script_path, 'r') as f:
        code = f.read()
    
    # Execute the code in an isolated namespace
    # Note: Using an empty dict for globals prevents access to the wrapper's globals
    exec(code, {"__builtins__": __builtins__})
