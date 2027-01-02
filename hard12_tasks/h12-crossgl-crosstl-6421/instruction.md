You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Real Metal programs: 'rasterization_rate_map_data' is variable rasterization rate map data, a Metal runtime object…

<!-- crosstl-tracker key=corpus/bacc76c25ce3 -->
<!-- crosstl-tracker items=apple-metal%3AMetalSampleCodeLibrary/MultipleTechniques/ModernRenderingWithMetal/Renderer/Shaders/AAPLSimple.metal%7Cglsl,apple-metal%3AMetalSampleCodeLibrary/MultipleTechniques/ModernRenderingWithMetal/Renderer/Shaders/AAPLSimple.metal%7Chlsl,apple-metal%3AMetalSampleCodeLibrary/MultipleTechniques/ModernRenderingWithMetal/Renderer/Shaders/AAPLSimple.metal%7Cspirv -->
Of the third-party programs CrossTL is measured on, CrossTL refuses to translate 1 program for this reason, to GLSL, HLSL and SPIR-V.

```text
'rasterization_rate_map_data' is variable rasterization rate map data, a Metal runtime object that shaders of this target cannot declare: its fragment shading rates expose no mapping between screen and physical coordinates (target opengl) [project.translate.opengl-metal-runtime-type-unsupported]
```

### Programs

- [`MetalSampleCodeLibrary/MultipleTechniques/ModernRenderingWithMetal/Renderer/Shaders/AAPLSimple.metal`](https://github.com/donaldwuid/apple_metal_sample_code/blob/0bc50e5b3670b3169855ab260e8da5ff07b53749/MetalSampleCodeLibrary/MultipleTechniques/ModernRenderingWithMetal/Renderer/Shaders/AAPLSimple.metal) (apple-metal) to GLSL, HLSL and SPIR-V

### Reproduce

```bash
python -m tests.conformance.corpus.run --slices apple-metal --units MetalSampleCodeLibrary/MultipleTechniques/ModernRenderingWithMetal/Renderer/Shaders/AAPLSimple.metal --targets glsl,hlsl,spirv --output corpus-out --no-gate
```

It downloads the pinned program, translates it and writes the result and the full diagnostic to `corpus-out/results.jsonl`.

### Where to look

- Metal importer: `crosstl/backend/Metal`, tests in `tests/test_backend/test_metal`
- GLSL generator: `crosstl/translator/codegen/GLSL_codegen.py`, tests in `tests/test_translator/test_codegen`
- HLSL generator: `crosstl/translator/codegen/directx_codegen.py`, tests in `tests/test_translator/test_codegen`
- SPIR-V generator: `crosstl/translator/codegen/SPIRV_codegen.py`, tests in `tests/test_translator/test_codegen`

### Done when

The programs translate and the target's checker accepts them, with a small test that has the construct and none of the third-party source. Where a target cannot express a program, the diagnostic says so and what to change.

Comment `/take` to have this issue assigned to you, and `/drop` to give it back. [CONTRIBUTING.md](https://github.com/CrossGL/crosstl/blob/main/CONTRIBUTING.md) covers setup and tests; questions are welcome here or in [Discussions](https://github.com/CrossGL/crosstl/discussions).

_This issue is kept up to date by the [Issue tracker workflow](https://github.com/CrossGL/crosstl/actions/workflows/issue-tracker.yml), which closes it once every program listed here translates. Edits to the description are overwritten; comments, assignees, priority and effort are not._

