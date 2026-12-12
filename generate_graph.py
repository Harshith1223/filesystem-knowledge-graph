import argparse
import os
import json
import hashlib
from collections import defaultdict
import re

def get_node_id(path):
    """Generate a unique ID for a node based on its path."""
    return hashlib.md5(path.encode('utf-8')).hexdigest()

def get_node_type(name, is_dir=False):
    """Determine the type of a node based on its name or extension."""
    if is_dir:
        # Check for project markers
        if os.path.exists(os.path.join(name, 'package.json')) or \
           os.path.exists(os.path.join(name, '.git')) or \
           'project' in name.lower():
            return 'Project'
        else:
            return 'Folder'
    else:
        _, ext = os.path.splitext(name)
        type_map = {
            '.py': 'Python Code',
            '.js': 'JavaScript Code',
            '.ts': 'TypeScript Code',
            '.jsx': 'React Component',
            '.tsx': 'React TS Component',
            '.html': 'HTML Document',
            '.css': 'CSS Stylesheet',
            '.json': 'JSON Config',
            '.md': 'Markdown Document',
            '.txt': 'Text Document',
            '.pdf': 'PDF Document',
            '.ipynb': 'Jupyter Notebook',
            '.sh': 'Shell Script',
            '.bat': 'Batch Script',
            '.sql': 'SQL Script',
            '.xml': 'XML Document',
            '.yml': 'YAML Config',
            '.yaml': 'YAML Config',
            '.jpg': 'Image',
            '.jpeg': 'Image',
            '.png': 'Image',
            '.gif': 'Image',
        }
        return type_map.get(ext.lower(), 'File')

def extract_keywords(name):
    """Extract keywords from a filename for 'RELATED_TO' edges."""
    # Remove extension
    name_without_ext = os.path.splitext(name)[0]
    # Split by non-alphanumeric characters
    keywords = re.split(r'[^a-zA-Z0-9]', name_without_ext)
    # Filter out common words and short words
    common_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those'}
    keywords = [kw.lower() for kw in keywords if len(kw) > 2 and kw.lower() not in common_words]
    return keywords

def build_knowledge_graph(root_path):
    """Build a knowledge graph of the directory structure in a single pass."""
    nodes = {}
    edges = []
    dir_keywords = defaultdict(lambda: defaultdict(int))
    ignore_dirs = {'.git', 'node_modules', '.claude', '.venv', '__pycache__', 'venv', 'env'}

    # To handle BELONGS_TO, we need to keep track of project folders
    project_folders = set()

    for dirpath, dirnames, filenames in os.walk(root_path):
        # Filter out ignored directories
        dirnames[:] = [d for d in dirnames if d not in ignore_dirs]

        # Create folder node
        folder_id = get_node_id(dirpath)
        folder_name = os.path.basename(dirpath) if dirpath != root_path else "Root"
        folder_type = get_node_type(dirpath, is_dir=True)

        nodes[folder_id] = {
            "id": folder_id,
            "label": folder_name,
            "path": dirpath,
            "type": folder_type
        }

        if folder_type == 'Project':
            project_folders.add(folder_id)

        # Add edges for subdirectories
        for dirname in dirnames:
            subdir_path = os.path.join(dirpath, dirname)
            subdir_id = get_node_id(subdir_path)
            edges.append({
                "source": folder_id,
                "target": subdir_id,
                "type": "CONTAINS"
            })

        # Add file nodes and edges
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            file_id = get_node_id(filepath)
            file_type = get_node_type(filename, is_dir=False)

            nodes[file_id] = {
                "id": file_id,
                "label": filename,
                "path": filepath,
                "type": file_type
            }
            edges.append({
                "source": folder_id,
                "target": file_id,
                "type": "CONTAINS"
            })

            # BELONGS_TO edge to project
            if folder_id in project_folders:
                edges.append({
                    "source": file_id,
                    "target": folder_id,
                    "type": "BELONGS_TO"
                })

            # Collect keywords for RELATED_TO edges
            keywords = extract_keywords(filename)
            for kw in keywords:
                dir_keywords[dirpath][kw] += 1

    # Final pass for RELATED_TO edges (only for files in the same directory)
    for dirpath, dirnames, filenames in os.walk(root_path):
        dirnames[:] = [d for d in dirnames if d not in ignore_dirs]

        file_ids_in_dir = []
        file_keywords_in_dir = {}

        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            file_id = get_node_id(filepath)
            file_ids_in_dir.append(file_id)
            file_keywords_in_dir[file_id] = set(extract_keywords(filename))

        for i in range(len(file_ids_in_dir)):
            for j in range(i+1, len(file_ids_in_dir)):
                id1, id2 = file_ids_in_dir[i], file_ids_in_dir[j]
                if file_keywords_in_dir[id1] & file_keywords_in_dir[id2]:
                    edges.append({
                        "source": id1,
                        "target": id2,
                        "type": "RELATED_TO"
                    })

    return {
        "nodes": list(nodes.values()),
        "links": edges
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build a knowledge graph of a folder")
    parser.add_argument("root", nargs="?", default=".", help="Folder to scan (default: current folder)")
    root_directory = os.path.abspath(parser.parse_args().root)
    graph_data = build_knowledge_graph(root_directory)

    output_file = os.path.join(os.path.dirname(__file__), "knowledge_graph.js")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"var graphData = {json.dumps(graph_data, indent=2)};")

    print(f"Knowledge graph generated and saved to {output_file}")
    print(f"Nodes: {len(graph_data['nodes'])}, Edges: {len(graph_data['links'])}")
