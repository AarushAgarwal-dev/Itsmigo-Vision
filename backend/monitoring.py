import phoenix as px
from openinference.instrumentation.openai import OpenAIInstrumentor

def setup_monitoring():
    # wrapper to launch phoenix and instrument openai
    session = px.launch_app()
    print(f"Phoenix UI running at {session.url}")
    
    OpenAIInstrumentor().instrument()
    return session
