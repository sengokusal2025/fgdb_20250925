#!/usr/bin/env python3
"""
FGDB (Functional Graph DataBase) Initialization Script

This script creates the root nodes for Management Graph (MG) and Operation Graph (OG),
initializing the FGDB system with the basic structure required for function and data
block management.
"""

import networkx as nx
import pickle
import os
from datetime import datetime
import hashlib


def create_root_node():
    """
    Create a root node with standard attributes

    Returns:
        dict: Root node attributes
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    root_id = f"ROOT_{timestamp}"

    return {
        "category": "root",
        "name": "ROOT",
        "id": root_id,
        "code": hashlib.sha256(root_id.encode()).hexdigest(),
        "path": "",
        "head": hashlib.sha256(root_id.encode()).hexdigest()[:8]
    }


def initialize_fgdb():
    """
    Initialize FGDB by creating Management Graph and Operation Graph with root nodes
    """
    # Create Management Graph (MG) with root node
    mg = nx.DiGraph()
    mg_root_attrs = create_root_node()
    mg.add_node("MG_ROOT", **mg_root_attrs)

    # Create Operation Graph (OG) with root node
    og = nx.DiGraph()
    og_root_attrs = create_root_node()
    og.add_node("OG_ROOT", **og_root_attrs)

    # Create FGDB structure
    fgdb = {
        "management_graph": mg,
        "operation_graph": og,
        "last_registered_node": {
            "mg": "MG_ROOT",
            "og": "OG_ROOT"
        },
        "created_at": datetime.now().isoformat(),
        "version": "1.0"
    }

    # Save to pickle file
    pickle_path = os.path.join(os.getcwd(), "fgdb.pickle")
    with open(pickle_path, "wb") as f:
        pickle.dump(fgdb, f)

    print(f"FGDB initialized successfully!")
    print(f"- Management Graph: 1 root node created")
    print(f"- Operation Graph: 1 root node created")
    print(f"- Database saved to: {pickle_path}")

    return fgdb


if __name__ == "__main__":
    initialize_fgdb()