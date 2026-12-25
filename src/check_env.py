def check_environment():
<<<<<<< HEAD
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
=======
    print("Checking project environment...\n")
    import sys
    print("Python:", sys.version)

    import torch
    import torch_geometric
    import pandas as pd
    import networkx as nx

    print("Torch:", torch.__version__)
    print("PyG:", torch_geometric.__version__)
    print("CUDA available:", torch.cuda.is_available())
    print("Pandas:", pd.__version__)
    print("NetworkX:", nx.__version__)

    from src.config import PROJECT_ROOT
    print("\nProject root:", PROJECT_ROOT)
    print("\nEnvironment is ready!")

if __name__ == "__main__":
    check_environment()
>>>>>>> d91a03bdde74249907e22f28233363691144465a
