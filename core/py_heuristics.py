import ast

def analyze_python_readability(src: str, cfg: dict):
    t = ast.parse(src)
    fb = []
    lines = src.splitlines()

    def node_span(n):
        end = max((getattr(x, "lineno", n.lineno) for x in ast.walk(n)), default=n.lineno)
        return n.lineno, end

    def nesting_depth(n, depth=0):
        depth_incr_nodes = (ast.If, ast.For, ast.While, ast.Try, ast.With)
        maxd = depth
        for child in ast.iter_child_nodes(n):
            add = 1 if isinstance(n, depth_incr_nodes) else 0
            maxd = max(maxd, nesting_depth(child, depth + add))
        return maxd

    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start, end = node_span(n)
            length = end - start + 1
            if length > cfg["longFunctionMaxLines"]:
                fb.append({"rule":"long-function","where":n.name,"line":start,"detail":f"{length} lines"})
            if ast.get_docstring(n) in (None, ""):
                fb.append({"rule":"missing-doc","where":n.name,"line":n.lineno})
            if len(getattr(n.args, "args", [])) > cfg["maxParams"]:
                fb.append({"rule":"too-many-params","where":n.name,"line":n.lineno,"detail":len(n.args.args)})
            if nesting_depth(n) >= cfg["maxNestingDepth"]:
                fb.append({"rule":"deep-nesting","where":n.name,"line":n.lineno})

    for i, line in enumerate(lines, 1):
        if len(line) > cfg["longLine"]:
            fb.append({"rule":"long-line","line":i,"detail":len(line)})
    return fb
