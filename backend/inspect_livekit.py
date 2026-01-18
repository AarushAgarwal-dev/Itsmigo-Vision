import pkgutil
import livekit.agents
import inspect

def list_classes(module):
    print(f"Scanning {module.__name__}...")
    for name, obj in inspect.getmembers(module):
        if inspect.isclass(obj):
            print(f"  Class: {name} in {obj.__module__}")

list_classes(livekit.agents)

# Scan submodules
path = livekit.agents.__path__
for loader, name, ispkg in pkgutil.walk_packages(path):
    print(f"Submodule: {name}")
    try:
        submod = loader.find_module(name).load_module(name)
        list_classes(submod)
        # Check specifically for VoicePipelineAgent
        if "VoicePipelineAgent" in dir(submod):
            print(f"!!! FOUND VoicePipelineAgent in {name} !!!")
    except Exception as e:
        print(f"  Error loading {name}: {e}")
