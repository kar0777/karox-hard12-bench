You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

More comprehensive checks for grid type in `parse_grid_type`

Current implementation uses a chain of `if` statements to see whether a variable name exists within our input dataset and is too generic. Only the check for the UGRID conventions has a separate helper function. Each grid format should have a more robust helper function to check whether the input grid matches the respective grid format.

Additionally, exception handling for cases where an input grid is incompatible with our encodings should be done here, outside of the I/O modules (`_scrip.py`, `_mpas.py,` etc)

### Current Implementation
```Python
def parse_grid_type(dataset):
   # exodus with coord or coordx
    if "coord" in dataset:
        mesh_type = "exo"
    elif "coordx" in dataset:
        mesh_type = "exo"
    # scrip with grid_center_lon
    elif "grid_center_lon" in dataset:
        mesh_type = "scrip"
    # ugrid topology
    elif _is_ugrid(dataset):
        mesh_type = "ugrid"
    elif "verticesOnCell" in dataset:
        mesh_type = "mpas"
    else:
        raise RuntimeError(f"Could not recognize dataset format.")
    return mesh_type
```
### Expected Implementation 
```Python
def parse_grid_type(dataset):
    if _is_exo(dataset):
        mesh_type = "exo"
    elif _is_scrip(dataset):
        mesh_type = "scrip"
    elif _is_ugrid(dataset):
        mesh_type = "ugrid"
    elif _is_mpas(dataset):
        mesh_type = "mpas"
    else:
        raise RuntimeError(f"Could not recognize dataset format.")
    return mesh_type

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- uxarray/io/utils.py, _is_exo: it returns True on the mere presence of a variable named 'coordx', and runs before _is_ugrid. A valid UGRID dataset whose node coordinate variables are named coordx/coordy is therefore classified 'Exodus' and sent to _read_exodus, which fails on ext_ds.sizes['num_dim']. This is the same single-name check the task calls too generic; the helper should also require Exodus structure (e.g. coordy, num_nodes/num_dim, connect* variables).
- uxarray/io/_scrip.py:93 still raises Exception('Structured scrip files are not yet supported') inside the reader. The task explicitly asks that exceptions for input grids incompatible with the encodings be handled in _parse_grid_type, outside the I/O modules. With a structured SCRIP file, _is_scrip returns True, _parse_grid_type reports 'Scrip' without complaint, and the failure only appears later in _read_scrip. That part of the task was not done.

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
