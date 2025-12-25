class PageNode:
    def __init__(self, id, title):
        self.id = id
        self.title = title
        self.children = []

def build_page_tree(pages):
    nodes = {str(p['id']): PageNode(str(p['id']), p['title']) for p in pages}
    roots = []
    for p in pages:
        pid = str(p['id'])
        ancestors = p.get('ancestors', [])
        parent_id = ancestors[-1]['id'] if ancestors else None
        if parent_id in nodes:
            nodes[parent_id].children.append(nodes[pid])
        else:
            roots.append(nodes[pid])
    return roots

def build_tree_for_select(node):
    return {
        "label": node.title,
        "value": node.id,
        "children": [build_tree_for_select(c) for c in node.children]
    }

def build_id_map(roots):
    id_map = {}
    def walk(node):
        id_map[node.id] = node
        for c in node.children: walk(c)
    for r in roots: walk(r)
    return id_map