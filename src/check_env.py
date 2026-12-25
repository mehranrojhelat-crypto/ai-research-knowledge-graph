def check_environment():
    import sys
    print("Python:", sys.version)
    import numpy, pandas, networkx, torch, torch_geometric
    print("NumPy:", numpy.__version__)
    print("Pandas:", pandas.__version__)
    print("NetworkX:", networkx.__version__)
    print("PyTorch:", torch.__version__)
    print("PyG:", torch_geometric.__version__)
    print("CUDA available:", torch.cuda.is_available())
    from src.config import PROJECT_ROOT
    print("Project root:", PROJECT_ROOT)
    print("Environment is ready!")

if __name__ == "__main__":
    check_environment()
