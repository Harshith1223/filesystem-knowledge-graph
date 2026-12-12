# 🌐 Manipal Knowledge Graph

A visual, interactive map of a local filesystem that transforms a standard directory structure into a semantic knowledge graph.

## 📖 Introduction
The **Manipal Knowledge Graph** is a tool designed to help developers and researchers visualize the relationships between files, folders, and projects within a large codebase. Instead of navigating a tree structure in a file explorer, this tool represents the filesystem as a network of interconnected nodes, revealing hidden relationships based on naming conventions and project structures.

## ✨ Core Features
- **Automated Categorization**: Automatically identifies and colors nodes based on their type (e.g., Python Code, React Component, Project, Folder).
- **Multi-dimensional Relationships**:
    - `CONTAINS`: Standard parent-child directory relationships.
    - `BELONGS_TO`: Links files directly to their parent "Project" root.
    - `RELATED_TO`: Connects files in the same directory that share similar keywords in their filenames.
- **Interactive Exploration**: 
    - Click nodes to view detailed metadata (ID, Label, Type, Path).
    - Zoom and pan across the entire ecosystem.
    - Toggleable physics for high-performance navigation.
- **Large-Scale Optimization**: Built-in filtering for `node_modules`, `.git`, and other "noise" directories to keep the visualization clean and fast.

## 🛠️ How It Was Created

### 1. The Data Engine (`generate_graph.py`)
The backbone of the project is a Python script that performs a semantic scan of the filesystem:
- **Indexing**: Uses `os.walk` to traverse the directory tree.
- **Unique Identification**: Generates deterministic IDs for every file and folder using **MD5 hashing** of their absolute paths, ensuring consistency across regenerations.
- **Keyword Extraction**: Implements a custom tokenizer that strips extensions and common "stop words" from filenames to identify shared themes between files.
- **Data Export**: Outputs the resulting nodes and edges into a JavaScript file (`knowledge_graph.js`), bypassing browser security restrictions (CORS) by embedding the data directly as a JS constant.

### 2. The Visualizer (`index.html` & `visualizer.js`)
The frontend uses a lightweight, high-performance stack:
- **vis-network**: A powerful JavaScript library used to render the graph and handle the physics simulation.
- **Stabilization Logic**: Implements a pre-calculation phase (`stabilizationIterations`) so the graph appears settled immediately upon loading.
- **Custom Color Mapping**: A semantic color palette is applied to differentiate between project types, code languages, and documentation.

## 🚀 How to Use

### Generating the Graph
1. Ensure you have Python installed.
2. Open a terminal in the `Knowledge_graph` folder.
3. Run the generator:
   ```bash
   python generate_graph.py "path/to/folder"
   ```
   *This will scan the folder you pass (or the current folder if you leave it out) and create the `knowledge_graph.js` data file.*

### Viewing the Graph
1. Simply double-click `index.html` to open it in any modern web browser.
2. Use the **Control Panel** in the top-left to:
   - **Toggle Physics**: Turn OFF for maximum performance when navigating large graphs.
   - **Reset Layout**: Center the view if you get lost in the network.

## 🎯 Potential Use Cases
- **Onboarding**: Quickly understand the architecture of a new, complex project.
- **Dependency Discovery**: Find files that are conceptually related (via `RELATED_TO` edges) even if they aren't in the same sub-folder.
- **Audit & Cleanup**: Identify "orphaned" files or overly deep directory nesting that needs refactoring.
- **Knowledge Mapping**: Visualize how different modules of a large system (like the Manipal project) interconnect.

## 📈 Future Improvements
- [ ] **Dynamic Filtering**: Add a UI to filter nodes by type (e.g., "Show only Python files").
- [ ] **Content Analysis**: Integrate LLM-based analysis to create edges based on *actual code content* rather than just filenames.
- [ ] **Search Functionality**: Add a search bar to jump directly to a specific file or folder.
- [ ] **Temporal View**: Track how the graph changes over time using git history.
