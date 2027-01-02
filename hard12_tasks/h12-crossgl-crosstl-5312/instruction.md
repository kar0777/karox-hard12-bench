You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

HLSL output: gl_WorkGroupSize in a compute helper function is left undeclared

A compute helper function that reads `gl_WorkGroupSize` is written to HLSL with the name unchanged, so DXC rejects the output. The entry point itself is fine: there `gl_WorkGroupSize` becomes `uint3(<numthreads>)`, and the helper's other built-ins (`gl_WorkGroupID`, `gl_LocalInvocationIndex`) are already passed in as parameters.

Reproducer (`wgsize.cgl`):

```glsl
shader WgSize {
    struct B { uint outp[]; };
    RWStructuredBuffer<B> o @set(0) @binding(0);
    uint flat_id() { return gl_WorkGroupID.x * gl_WorkGroupSize.x + gl_LocalInvocationIndex; }
    compute {
        layout(local_size_x = 64, local_size_y = 1, local_size_z = 1) in;
        void main() {
            o[0].outp[flat_id()] = 1u;
        }
    }
}
```

`crosstl translate wgsize.cgl --backend directx` on main f819b7dc2 writes:

```hlsl
uint flat_id(uint cgl_LocalInvocationIndex_1, uint3 cgl_WorkGroupID_1) {
    return ((cgl_WorkGroupID_1.x * gl_WorkGroupSize.x) + cgl_LocalInvocationIndex_1);
}
```

`dxc -T cs_6_2 -E CSMain -HV 2021` (1.9.0.5512): `error: use of undeclared identifier 'gl_WorkGroupSize'`.

Expected: the helper reads the same compile-time `uint3(64, 1, 1)` the entry uses (or `uint3(CROSSGL_WORKGROUP_SIZE_X, ...)` when the host chooses the size), or the translation is refused with a diagnostic. The same happens when the helper is declared inside the `compute { }` block, and for a CUDA helper that calls `block.size()` on a `cooperative_groups::thread_block` parameter (imported as `gl_WorkGroupSize.x * gl_WorkGroupSize.y * gl_WorkGroupSize.z`).

The other targets: GLSL and SPIR-V compile; WGSL and Slang refuse it with a diagnostic; Metal has the same bug (#5258).

