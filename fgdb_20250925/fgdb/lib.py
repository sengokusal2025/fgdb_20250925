#!/usr/bin/env python3
"""
FGDB (Functional Graph DataBase) Core Library

This library provides core functions for managing the FGDB system including
graph operations, block management, and utility functions.
"""

import networkx as nx
import pickle
import os
import json
import hashlib
import shutil
from datetime import datetime
import re


class FGDBManager:
    """
    Main class for managing FGDB operations
    """

    def __init__(self, pickle_path="fgdb.pickle"):
        """
        Initialize FGDB Manager

        Args:
            pickle_path (str): Path to the FGDB pickle file
        """
        self.pickle_path = pickle_path
        self.fgdb = None
        self._load_fgdb()

    def _load_fgdb(self):
        """Load FGDB from pickle file"""
        if os.path.exists(self.pickle_path):
            with open(self.pickle_path, "rb") as f:
                self.fgdb = pickle.load(f)
        else:
            raise FileNotFoundError(f"FGDB pickle file not found: {self.pickle_path}")

    def save_fgdb(self):
        """Save FGDB to pickle file"""
        with open(self.pickle_path, "wb") as f:
            pickle.dump(self.fgdb, f)

    def get_management_graph(self):
        """Get Management Graph"""
        return self.fgdb["management_graph"]

    def get_operation_graph(self):
        """Get Operation Graph"""
        return self.fgdb["operation_graph"]

    def create_block_metadata(self, category, name, folder_path):
        """
        Create metadata for a block

        Args:
            category (str): "function" or "data"
            name (str): Block name
            folder_path (str): Path to block folder

        Returns:
            dict: Block metadata
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        block_id = f"{name}_{timestamp}"
        code = hashlib.sha256(block_id.encode()).hexdigest()

        return {
            "category": category,
            "name": name,
            "id": block_id,
            "code": code,
            "path": folder_path,
            "head": code[:8]
        }

    def copy_and_rename_block(self, source_folder, category):
        """
        Copy block folder to current directory and rename with hash

        Args:
            source_folder (str): Source folder path
            category (str): Block category

        Returns:
            tuple: (new_folder_path, metadata)
        """
        folder_name = os.path.basename(source_folder)
        metadata = self.create_block_metadata(category, folder_name, source_folder)

        # Create destination folder with hash name
        dest_folder = os.path.join(os.getcwd(), metadata["code"])
        shutil.copytree(source_folder, dest_folder)

        # Create system.json in destination folder
        system_json_path = os.path.join(dest_folder, "system.json")
        metadata["path"] = dest_folder  # Update path to new location
        with open(system_json_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)

        return dest_folder, metadata

    def add_function_block(self, source_folder):
        """
        Add function block to Management Graph

        Args:
            source_folder (str): Source folder path

        Returns:
            str: Node ID
        """
        dest_folder, metadata = self.copy_and_rename_block(source_folder, "function")

        # Add to Management Graph
        mg = self.get_management_graph()
        node_id = metadata["code"]
        mg.add_node(node_id, **metadata)

        # Connect to last registered node
        last_mg_node = self.fgdb["last_registered_node"]["mg"]
        mg.add_edge(last_mg_node, node_id)

        # Update last registered node
        self.fgdb["last_registered_node"]["mg"] = node_id

        return node_id

    def add_data_block(self, source_folder):
        """
        Add data block to both Management Graph and Operation Graph

        Args:
            source_folder (str): Source folder path

        Returns:
            str: Node ID
        """
        dest_folder, metadata = self.copy_and_rename_block(source_folder, "data")

        # Add to Management Graph
        mg = self.get_management_graph()
        node_id = metadata["code"]
        mg.add_node(node_id, **metadata)

        # Connect to last registered node in MG
        last_mg_node = self.fgdb["last_registered_node"]["mg"]
        mg.add_edge(last_mg_node, node_id)

        # Add to Operation Graph (independent variable connects to ROOT)
        og = self.get_operation_graph()
        og.add_node(node_id, **metadata)
        og.add_edge("OG_ROOT", node_id)

        # Update last registered node
        self.fgdb["last_registered_node"]["mg"] = node_id

        return node_id

    def parse_operation(self, operation_text):
        """
        Parse operation text (supports both name and hash code formats)

        Args:
            operation_text (str): Operation text like "y=f(x)" or hash format

        Returns:
            dict: Parsed operation information
        """
        # Hash code pattern: 64 hex characters
        hash_pattern = r"^([a-f0-9]{64})=([a-f0-9]{64})\(([a-f0-9]{64})\)$"
        name_pattern = r"^(\w+)=(\w+)\((\w+)\)$"

        hash_match = re.match(hash_pattern, operation_text.strip())
        name_match = re.match(name_pattern, operation_text.strip())

        if hash_match:
            return {
                "output": hash_match.group(1),
                "function": hash_match.group(2),
                "input": hash_match.group(3),
                "use_codes": True
            }
        elif name_match:
            return {
                "output": name_match.group(1),
                "function": name_match.group(2),
                "input": name_match.group(3),
                "use_codes": False
            }
        else:
            raise ValueError(f"Invalid operation format: {operation_text}")

    def find_node_by_name_or_code(self, identifier, graph):
        """
        Find node in graph by name or code

        Args:
            identifier (str): Name or hash code
            graph (nx.DiGraph): Graph to search

        Returns:
            str or None: Node ID if found
        """
        for node_id, attrs in graph.nodes(data=True):
            if attrs.get("name") == identifier or attrs.get("code") == identifier:
                return node_id
        return None

    def create_output_folder_with_metadata(self, output_name):
        """
        Create output folder with metadata for operation result

        Args:
            output_name (str): Output variable name

        Returns:
            tuple: (folder_path, metadata)
        """
        metadata = self.create_block_metadata("data", output_name, "")
        folder_path = os.path.join(os.getcwd(), metadata["code"])
        os.makedirs(folder_path, exist_ok=True)

        # Create system.json
        metadata["path"] = folder_path
        system_json_path = os.path.join(folder_path, "system.json")
        with open(system_json_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)

        return folder_path, metadata

    def execute_operation(self, operation_info):
        """
        Execute operation and register result in graphs

        Args:
            operation_info (dict): Parsed operation information

        Returns:
            dict: Execution result
        """
        mg = self.get_management_graph()
        og = self.get_operation_graph()

        # Find function and input nodes
        if operation_info["use_codes"]:
            func_node = operation_info["function"]
            input_node = operation_info["input"]
        else:
            func_node = self.find_node_by_name_or_code(operation_info["function"], mg)
            input_node = self.find_node_by_name_or_code(operation_info["input"], og)

        if not func_node or func_node not in mg.nodes:
            raise ValueError(f"Function not found: {operation_info['function']}")
        if not input_node or input_node not in og.nodes:
            raise ValueError(f"Input not found: {operation_info['input']}")

        # Create output folder and metadata
        output_folder, output_metadata = self.create_output_folder_with_metadata(
            operation_info["output"]
        )

        # Generate batch file content
        func_attrs = mg.nodes[func_node]
        batch_content = f'python ./{func_node}/func.py -i {input_node} -o {output_metadata["code"]}'

        # Write batch file
        batch_path = os.path.join(os.getcwd(), "operation.bat")
        with open(batch_path, "w", encoding="utf-8") as f:
            f.write(batch_content)

        # Add output to both graphs
        output_node = output_metadata["code"]

        # Add to Management Graph
        mg.add_node(output_node, **output_metadata)
        last_mg_node = self.fgdb["last_registered_node"]["mg"]
        mg.add_edge(last_mg_node, output_node)

        # Add to Operation Graph with function as edge
        og.add_node(output_node, **output_metadata)
        timestamp = datetime.now().isoformat()
        edge_attrs = {
            "function_code": func_node,
            "function_name": func_attrs.get("name", ""),
            "timestamp": timestamp
        }
        og.add_edge(input_node, output_node, **edge_attrs)

        # Update last registered node
        self.fgdb["last_registered_node"]["mg"] = output_node

        return {
            "batch_file": batch_path,
            "output_folder": output_folder,
            "output_node": output_node,
            "command": batch_content
        }


def load_fgdb(pickle_path="fgdb.pickle"):
    """
    Load FGDB from pickle file

    Args:
        pickle_path (str): Path to pickle file

    Returns:
        dict: FGDB data structure
    """
    with open(pickle_path, "rb") as f:
        return pickle.load(f)


def save_fgdb(fgdb, pickle_path="fgdb.pickle"):
    """
    Save FGDB to pickle file

    Args:
        fgdb (dict): FGDB data structure
        pickle_path (str): Path to pickle file
    """
    with open(pickle_path, "wb") as f:
        pickle.dump(fgdb, f)


def validate_block_structure(folder_path, category):
    """
    Validate block folder structure

    Args:
        folder_path (str): Path to block folder
        category (str): "function" or "data"

    Returns:
        bool: True if valid
    """
    if not os.path.isdir(folder_path):
        return False

    if category == "function":
        required_files = ["func.py", "func.txt"]
    elif category == "data":
        required_files = ["data.csv"]
    else:
        return False

    for file_name in required_files:
        file_path = os.path.join(folder_path, file_name)
        if not os.path.exists(file_path):
            return False

    return True