from jupyter_client import KernelManager
import traceback

class Workspace():

    def __init__(self, working_path, tools_libs, tools_imports):

        self.kernel = KernelManager(kernel_name='python3')
        self.kernel.start_kernel(cwd=working_path)

        self.client = self.kernel.client()
        self.client.start_channels()
        self.client.wait_for_ready()

        import_tools_code = '; '.join( ['import sys', f"sys.path.insert(0, {repr(tools_libs)})"] + tools_imports )
        self.client.execute( import_tools_code )

    def shutdown(self):

        self.client.stop_channels()
        self.kernel.shutdown_kernel()

    def sanitize_response(self, data, max_string_length):

        suffix = ' ... (item is too big)'

        if isinstance(data, dict):
            return {
                key: self.sanitize_response(value, max_string_length) for key, value in data.items()
            }
        
        elif isinstance(data, list):
            return [ self.sanitize_response(item, max_string_length) for item in data ]
        
        elif isinstance(data, str):
            return data[ : max_string_length ] + suffix if len(data) > max_string_length else data
        
        else: # Anything else
            return data
    
    def run_cell(self, code):

        msg_id = self.client.execute(code)

        cell_outputs = []

        while True:
            try:

                msg = self.client.get_iopub_msg(timeout=60) # Max time to run the cell [secs]

                msg_type = msg['msg_type']
                content = msg['content']

                if msg_type == 'stream':
                    # Standard output/error
                    cell_outputs.append( {"stdout": content['text'].strip()} )
                
                if msg_type == 'error':
                    cell_outputs.append( {"error": content['ename'] + ': ' + content['evalue']} )
                
                if msg_type == 'display_data':
                    # Rich output (e.g., images, HTML)
                    cell_outputs.append( {"display_data": content['data']} ) # TODO: Handle minetype
                
                if msg_type == 'execute_result':
                    cell_outputs.append( eval( content['data']['text/plain'] ) )
                
                if msg_type == 'status' and content['execution_state'] == 'idle' and msg['parent_header']['msg_id'] == msg_id:
                    # End of execution for this cell
                    break

            except Exception as e:
                cell_outputs.append( {"workspace_exception": "Runtime Error", "traceback": traceback.format_exc()} )
                break

        if cell_outputs:
            return self.sanitize_response(cell_outputs[-1], max_string_length=5_000)
        else:
            return {"workspace_exception": "No response from Kernel"}

