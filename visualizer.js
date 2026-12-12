console.log('Visualizer script starting...');

function initGraph() {
    console.log('Initializing graph...');

    if (typeof graphData === 'undefined') {
        console.error('graphData is not defined!');
        document.getElementById('mynetwork').innerHTML = '<p style="text-align:center; color:red;">Error: graphData not found. Please check if knowledge_graph.js is loaded.</p>';
        return;
    }

    const data = graphData;
    const nodeInfoDiv = document.getElementById('node-info');
    const infoContent = document.getElementById('info-content');

    function showNodeInfo(nodeData) {
        const node = data.nodes.find(n => n.id === nodeData.id);
        if (node) {
            infoContent.innerHTML = `
                <strong>ID:</strong> ${node.id.substring(0, 8)}...<br>
                <strong>Label:</strong> ${node.label}<br>
                <strong>Type:</strong> ${node.type}<br>
                <strong>Path:</strong> ${node.path}<br>
            `;
            nodeInfoDiv.style.display = 'block';
        }
    }

    function hideNodeInfo() {
        nodeInfoDiv.style.display = 'none';
    }

    const container = document.getElementById('mynetwork');
    const edges = data.links.map(link => ({
        from: link.source,
        to: link.target,
        label: link.type
    }));

    const colorMap = {
        'Project': '#FF6384', 'Folder': '#36A2EB', 'Python Code': '#FFCE56',
        'JavaScript Code': '#4BC0C0', 'TypeScript Code': '#9966FF',
        'React Component': '#FF9F40', 'React TS Component': '#FF6384',
        'HTML Document': '#36A2EB', 'CSS Stylesheet': '#FFCE56',
        'JSON Config': '#4BC0C0', 'Markdown Document': '#9966FF',
        'Text Document': '#CCCCCC', 'PDF Document': '#808080',
        'Jupyter Notebook': '#FF9F40', 'Shell Script': '#36A2EB',
        'Batch Script': '#FFCE56', 'SQL Script': '#4BC0C0',
        'XML Document': '#9966FF', 'YAML Config': '#FF6384',
        'Image': '#CCCCCC', 'File': '#808080'
    };

    const nodes = data.nodes.map(node => ({
        id: node.id,
        label: node.label,
        title: `${node.label} (${node.type})`,
        color: colorMap[node.type] || '#808080'
    }));

    const graphDataObj = { nodes: nodes, edges: edges };

    const options = {
        nodes: {
            shape: 'dot',
            size: 12,
            font: { size: 11, face: 'Tahoma' }
        },
        edges: {
            width: 1,
            arrows: { to: { enabled: true, scaleFactor: 0.4 } },
            font: { size: 8 },
            smooth: { type: 'continuous' }
        },
        physics: {
            stabilization: true,
            stabilizationIterations: 150,
            barnesHut: {
                gravitationalConstant: -2000,
                springConstant: 0.04,
                springLength: 95,
                avoidOverlap: 0.1
            },
            damping: 0.25
        },
        interaction: {
            tooltipDelay: 200,
            hover: true,
            hideEdgesOnDrag: true
        }
    };

    try {
        const network = new vis.Network(container, graphDataObj, options);
        console.log('Network created successfully');

        let physicsEnabled = true;
        const physicsBtn = document.getElementById('toggle-physics');

        physicsBtn.addEventListener('click', () => {
            physicsEnabled = !physicsEnabled;
            network.setOptions({ physics: { enabled: physicsEnabled } });
            physicsBtn.innerText = `Toggle Physics: ${physicsEnabled ? 'ON' : 'OFF'}`;
        });

        document.getElementById('reset-layout').addEventListener('click', () => {
            network.fit();
        });

        network.on('click', function (params) {
            if (params.nodes.length > 0) {
                const nodeId = params.nodes[0];
                const nodeData = nodes.find(n => n.id === nodeId);
                if (nodeData) showNodeInfo(nodeData);
            } else {
                hideNodeInfo();
            }
        });

        network.on('dragStart', () => hideNodeInfo());
        hideNodeInfo();

    } catch (e) {
        console.error('Error creating network:', e);
        document.getElementById('mynetwork').innerHTML = `<p style="text-align:center; color:red;">Error: ${e.message}</p>`;
    }
}

window.onload = initGraph;
