def load_tools( *tools_set ):

    llm_tools = []
    workspace_import = []

    for tool_pack_name in tools_set:

        if tool_pack_name == 'CODE':
            from .code_tools import LLM_EXPORT, WS_IMPORT

        if tool_pack_name == 'FILES':
            from .files_tools import LLM_EXPORT, WS_IMPORT

        if tool_pack_name == 'WEB':
            from .web_tools import LLM_EXPORT, WS_IMPORT

        if tool_pack_name == 'TEST':
            from .test_tools import LLM_EXPORT, WS_IMPORT

        llm_tools.extend( LLM_EXPORT )
        workspace_import.append( WS_IMPORT )

    return llm_tools, workspace_import